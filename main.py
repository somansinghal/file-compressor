import os
import zipfile
import py7zr
import rarfile
from tqdm import tqdm
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD

# ---------------- PATH VALIDATION ----------------
def is_valid_path(path):
    if not path:
        return False
    if path.endswith(".py"):
        return False
    if "python" in os.path.basename(path).lower():
        return False
    return os.path.exists(path)

# ---------------- SIZE ----------------
def get_size(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for r, _, f in os.walk(path):
        for file in f:
            total += os.path.getsize(os.path.join(r, file))
    return total

# ---------------- ZIP ----------------
def compress_zip(path, level):
    out = path.rstrip("/\\") + ".zip"
    files = []

    base = path if os.path.isdir(path) else os.path.dirname(path)

    if os.path.isfile(path):
        files.append(path)
    else:
        for r, _, fs in os.walk(path):
            for f in fs:
                files.append(os.path.join(r, f))

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as z:
        for f in tqdm(files, desc="Compressing ZIP"):
            z.write(f, os.path.relpath(f, base))

    return out

# ---------------- 7Z ----------------
def compress_7z(path):
    out = path.rstrip("/\\") + ".7z"
    with py7zr.SevenZipFile(out, "w") as z:
        z.writeall(path)
    return out

# ---------------- RAR ----------------
def compress_rar(path):
    out = path.rstrip("/\\") + ".rar"
    os.system(f'rar a "{out}" "{path}"')
    return out

# ---------------- DECOMPRESS ----------------
def decompress(path):
    out = path + "_extracted"
    if path.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            z.extractall(out)
    elif path.endswith(".7z"):
        with py7zr.SevenZipFile(path, 'r') as z:
            z.extractall(out)
    elif path.endswith(".rar"):
        with rarfile.RarFile(path) as r:
            r.extractall(out)
    return out

# ---------------- GUI + DRAG DROP ----------------
class App(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Compressor")
        self.geometry("520x300")

        self.path = None

        self.label = tk.Label(
            self,
            text="Drag & Drop File / Folder Here\nOR Click Browse",
            relief="ridge",
            height=5
        )
        self.label.pack(fill="both", padx=20, pady=20)
        self.label.drop_target_register(DND_FILES)
        self.label.dnd_bind("<<Drop>>", self.drop)

        tk.Button(self, text="Browse File", command=self.browse_file).pack()
        tk.Button(self, text="Browse Folder", command=self.browse_folder).pack()

        self.format = tk.StringVar(value="zip")
        tk.OptionMenu(self, self.format, "zip", "7z", "rar").pack(pady=5)

        tk.Label(self, text="Compression Level (ZIP only 0–9)").pack()
        self.level = tk.Scale(self, from_=0, to=9, orient="horizontal")
        self.level.set(6)
        self.level.pack()

        tk.Button(self, text="Compress", command=self.compress).pack(pady=10)

    def drop(self, event):
        path = event.data.strip("{}")
        if is_valid_path(path):
            self.path = path
            self.label.config(text=path)
        else:
            messagebox.showerror("Invalid", "Invalid file or folder dropped")

    def browse_file(self):
        path = filedialog.askopenfilename()
        if is_valid_path(path):
            self.path = path
            self.label.config(text=path)

    def browse_folder(self):
        path = filedialog.askdirectory()
        if is_valid_path(path):
            self.path = path
            self.label.config(text=path)

    def compress(self):
        if not self.path:
            messagebox.showerror("Error", "No file or folder selected")
            return

        fmt = self.format.get()
        original = get_size(self.path)

        if fmt == "zip":
            out = compress_zip(self.path, self.level.get())
        elif fmt == "7z":
            out = compress_7z(self.path)
        else:
            out = compress_rar(self.path)

        compressed = os.path.getsize(out)
        ratio = compressed / original

        messagebox.showinfo(
            "Success",
            f"Compressed Successfully!\n\n"
            f"Output: {out}\n"
            f"Compression Ratio: {ratio:.2f}"
        )

# ---------------- RUN ----------------
if __name__ == "__main__":
    App().mainloop()
