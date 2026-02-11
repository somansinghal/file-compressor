const fileInput = document.getElementById("file-input");
const fileListEl = document.getElementById("file-list");
const form = document.getElementById("compress-form");
const statusText = document.getElementById("status-text");
const submitButton = form.querySelector("button[type='submit']");

function formatBytes(bytes) {
  if (bytes === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  const value = bytes / Math.pow(k, i);
  return `${value.toFixed(value >= 100 ? 0 : 1)} ${sizes[i]}`;
}

function renderFileList(files) {
  fileListEl.innerHTML = "";

  if (!files || files.length === 0) {
    fileListEl.classList.add("empty");
    fileListEl.textContent = "No files selected yet.";
    return;
  }

  fileListEl.classList.remove("empty");

  Array.from(files).forEach((file) => {
    const item = document.createElement("div");
    item.className = "file-list-item";

    const name = document.createElement("span");
    name.className = "file-name";
    name.textContent = file.name || "Untitled file";

    const size = document.createElement("span");
    size.className = "file-size";
    size.textContent = formatBytes(file.size);

    item.appendChild(name);
    item.appendChild(size);
    fileListEl.appendChild(item);
  });
}

fileInput.addEventListener("change", () => {
  renderFileList(fileInput.files);
  statusText.textContent = "";
  statusText.className = "status-text";
});

async function handleSubmit(event) {
  event.preventDefault();

  if (!fileInput.files || fileInput.files.length === 0) {
    statusText.textContent = "Please choose at least one file.";
    statusText.className = "status-text error";
    return;
  }

  submitButton.disabled = true;
  statusText.textContent = "Compressing files…";
  statusText.className = "status-text";

  try {
    const formData = new FormData(form);
    const response = await fetch("/compress", {
      method: "POST",
      body: formData,
    });

    const contentType = response.headers.get("Content-Type") || "";

    if (!response.ok) {
      if (contentType.includes("application/json")) {
        const data = await response.json().catch(() => null);
        const msg = data && data.error ? data.error : "Compression failed.";
        statusText.textContent = msg;
      } else {
        statusText.textContent = "Compression failed (server error).";
      }
      statusText.className = "status-text error";
      return;
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "compressed_files.zip";
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);

    statusText.textContent = "Done! Your ZIP has been downloaded.";
    statusText.className = "status-text success";
  } catch (err) {
    console.error(err);
    statusText.textContent = "Something went wrong. Please try again.";
    statusText.className = "status-text error";
  } finally {
    submitButton.disabled = false;
  }
}

form.addEventListener("submit", handleSubmit);

// Initial state
renderFileList([]);


