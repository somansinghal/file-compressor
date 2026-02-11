from io import BytesIO
import os
import subprocess
import tempfile
from pathlib import Path
import zipfile

from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image


app = Flask(__name__)


def _compress_image(data: bytes, ext: str) -> bytes:
    """Re-encode and optionally downscale an image to reduce size."""
    img = Image.open(BytesIO(data))

    # Convert to RGB for consistent JPEG output when appropriate
    if ext.lower() in {".jpg", ".jpeg"} or img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    # Downscale large images
    max_dim = 1920
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim))

    out = BytesIO()
    ext_lower = ext.lower()

    if ext_lower in {".jpg", ".jpeg"}:
        img.save(out, format="JPEG", quality=70, optimize=True)
    elif ext_lower == ".png":
        # PNG: keep format but try optimization
        img.save(out, format="PNG", optimize=True)
    else:
        # Fallback: JPEG-like compression
        img.save(out, format="JPEG", quality=70, optimize=True)

    return out.getvalue()


def _shrink_pdf(data: bytes) -> bytes:
    """
    Try to shrink a PDF using Ghostscript if available.
    Falls back to original data if shrinking fails.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        in_path = Path(tmpdir) / "input.pdf"
        out_path = Path(tmpdir) / "output.pdf"
        in_path.write_bytes(data)

        cmd = [
            "gs",
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            "-dPDFSETTINGS=/ebook",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={out_path}",
            str(in_path),
        ]

        try:
            subprocess.run(cmd, check=True)
            if out_path.exists() and out_path.stat().st_size > 0:
                return out_path.read_bytes()
        except Exception:
            # If Ghostscript isn't installed or fails, return original
            return data

        return data


def _shrink_docx(data: bytes) -> bytes:
    """
    For .docx files, recompress embedded images inside the document.
    Structure: it's a ZIP; images live under word/media/.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)

        # Unzip DOCX contents
        with zipfile.ZipFile(BytesIO(data)) as zin:
            zin.extractall(tmpdir_path)

        media_dir = tmpdir_path / "word" / "media"
        if media_dir.exists() and media_dir.is_dir():
            for img_path in media_dir.iterdir():
                if img_path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                    try:
                        original = img_path.read_bytes()
                        compressed = _compress_image(original, img_path.suffix)
                        # Only replace if we actually made it smaller
                        if len(compressed) < len(original):
                            img_path.write_bytes(compressed)
                    except Exception:
                        # If anything fails, keep the original image
                        continue

        # Zip everything back into a DOCX file
        out_mem = BytesIO()
        with zipfile.ZipFile(out_mem, "w", zipfile.ZIP_DEFLATED) as zout:
            for root, _, files in os.walk(tmpdir_path):
                for name in files:
                    full_path = Path(root) / name
                    rel_path = full_path.relative_to(tmpdir_path)
                    zout.write(full_path, rel_path.as_posix())

        out_mem.seek(0)
        return out_mem.read()


def shrink_file(file_storage):
    """
    Shrink a single uploaded file depending on its type.
    - Images: recompress & downscale.
    - PDF: try Ghostscript optimization.
    - DOCX: recompress embedded images.
    """
    filename = file_storage.filename or "file"
    ext = Path(filename).suffix.lower()
    raw_data = file_storage.read()

    try:
        if ext in {".jpg", ".jpeg", ".png", ".webp"}:
            shrunk = _compress_image(raw_data, ext)
            return filename, shrunk
        if ext == ".pdf":
            shrunk = _shrink_pdf(raw_data)
            return filename, shrunk
        if ext == ".docx":
            shrunk = _shrink_docx(raw_data)
            return filename, shrunk
    except Exception:
        # If shrinking fails for any reason, fall back to original data
        return filename, raw_data

    # Unsupported types: return original bytes
    return filename, raw_data


@app.route("/", methods=["GET"])
def index():
    """Serve the main upload page."""
    return render_template("index.html")


@app.route("/compress", methods=["POST"])
def compress_files():
    """Accept uploaded files, shrink them, and return a ZIP archive."""
    if "files" not in request.files:
        return jsonify({"error": "No files part in the request."}), 400

    files = request.files.getlist("files")
    if not files or all(f.filename == "" for f in files):
        return jsonify({"error": "No files selected."}), 400

    memory_file = BytesIO()

    with zipfile.ZipFile(memory_file, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for idx, file_storage in enumerate(files, start=1):
            filename, data = shrink_file(file_storage)
            if not filename:
                filename = f"file_{idx}"
            zf.writestr(filename, data)

    memory_file.seek(0)

    return send_file(
        memory_file,
        mimetype="application/zip",
        as_attachment=True,
        download_name="compressed_files.zip",
    )


if __name__ == "__main__":
    # For local development on macOS or other platforms.
    # Visit http://127.0.0.1:5000/ after running: python app.py
    app.run(debug=True)

