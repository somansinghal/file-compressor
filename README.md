# File Compressor (Python + HTML/CSS/JS)

A small local web app that lets you select one or more files and download them as a single ZIP archive.  
Backend is written in Python (Flask) and the frontend uses HTML, CSS, and JavaScript. Tested on macOS.

## 1. Requirements

- Python 3.9+ installed on your Mac (`python3 --version`)
- `pip` available (`python3 -m pip --version`)

Everything else (Flask) is installed via `requirements.txt`.

## 2. Setup (macOS)

Open Terminal and run:

```bash
cd "/Users/somansinghal/Downloads/file compressor"

# (Optional but recommended) create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Run the app

From the same directory (and inside the virtual environment if you created one), run:

```bash
python app.py
```

You should see Flask start up and listen on `http://127.0.0.1:5000`.

Open a browser on your Mac (Safari/Chrome/etc.) and go to:

```text
http://127.0.0.1:5000
```

## 4. Usage

1. Click **“Choose files”** and select one or more files from your Mac.
2. Click **“Compress & Download”**.
3. The browser will POST the files to the Python backend, which compresses them into a ZIP in memory.
4. Your browser will prompt you to save **`compressed_files.zip`**.

No data leaves your machine; everything runs locally on macOS.

## 5. Notes

- The app uses a standard HTML form POST with `enctype="multipart/form-data"`, so it works in any modern browser.
- Compression is done using Python’s built-in `zipfile` module (no external compressors required).
- To stop the app, press `Ctrl+C` in the Terminal window where it is running.

