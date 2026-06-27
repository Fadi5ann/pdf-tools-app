let selectedTool = null;

const fileInput = document.getElementById("fileInput");
const uploadBox = document.getElementById("uploadBox");
const fileName = document.getElementById("fileName");
const statusText = document.getElementById("status");
const downloadLink = document.getElementById("downloadLink");
const resultBox = document.getElementById("resultBox");

const toolDescriptions = {
    image: "Upload an image and reduce its file size.",
    pdf: "Upload a PDF document and compress it.",
    merge: "Upload two or more PDF files and merge them into one.",
    split: "Upload one PDF and split its pages into separate files."
};

function selectTool(tool) {
    selectedTool = tool;

    document.querySelectorAll(".tool-card").forEach(card => {
        card.classList.remove("active");
    });

    document.getElementById("card-" + tool).classList.add("active");

    const title = document.getElementById("selected-tool-title");
    const description = document.getElementById("tool-description");

    fileInput.value = "";
    fileName.textContent = "No file selected";
    resultBox.style.display = "none";
    downloadLink.style.display = "none";
    statusText.textContent = "";

    if (tool === "image") {
        title.textContent = "Compress Image";
        description.textContent = toolDescriptions.image;
        fileInput.accept = "image/*";
        fileInput.multiple = false;
    }

    else if (tool === "pdf") {
        title.textContent = "Compress PDF";
        description.textContent = toolDescriptions.pdf;
        fileInput.accept = "application/pdf";
        fileInput.multiple = false;
    }

    else if (tool === "merge") {
        title.textContent = "Merge PDF";
        description.textContent = toolDescriptions.merge;
        fileInput.accept = "application/pdf";
        fileInput.multiple = true;
    }

    else if (tool === "split") {
        title.textContent = "Split PDF";
        description.textContent = toolDescriptions.split;
        fileInput.accept = "application/pdf";
        fileInput.multiple = false;
    }
}

uploadBox.addEventListener("click", () => {
    fileInput.click();
});

fileInput.addEventListener("change", () => {
    updateFileName();
});

uploadBox.addEventListener("dragover", (event) => {
    event.preventDefault();
    uploadBox.classList.add("dragover");
});

uploadBox.addEventListener("dragleave", () => {
    uploadBox.classList.remove("dragover");
});

uploadBox.addEventListener("drop", (event) => {
    event.preventDefault();
    uploadBox.classList.remove("dragover");

    if (!selectedTool) {
        showMessage("Please choose a tool first.", false);
        return;
    }

    fileInput.files = event.dataTransfer.files;
    updateFileName();
});

function updateFileName() {
    if (!fileInput.files.length) {
        fileName.textContent = "No file selected";
        return;
    }

    if (fileInput.files.length === 1) {
        fileName.textContent = fileInput.files[0].name;
    } else {
        fileName.textContent = fileInput.files.length + " files selected";
    }
}

async function processFile() {
    if (!selectedTool) {
        showMessage("Please choose a tool first.", false);
        return;
    }

    if (!fileInput.files.length) {
        showMessage("Please choose a file.", false);
        return;
    }

    const formData = new FormData();
    let endpoint = "";
    let downloadName = "";

    if (selectedTool === "image") {
        formData.append("file", fileInput.files[0]);
        endpoint = "http://127.0.0.1:8001/compress-image";
        downloadName = "compressed_" + fileInput.files[0].name;
    }

    else if (selectedTool === "pdf") {
        formData.append("file", fileInput.files[0]);
        endpoint = "http://127.0.0.1:8001/compress-pdf";
        downloadName = "compressed_" + fileInput.files[0].name;
    }

    else if (selectedTool === "merge") {
        if (fileInput.files.length < 2) {
            showMessage("Please choose at least 2 PDF files to merge.", false);
            return;
        }

        for (let i = 0; i < fileInput.files.length; i++) {
            formData.append("files", fileInput.files[i]);
        }

        endpoint = "http://127.0.0.1:8001/merge-pdf";
        downloadName = "merged.pdf";
    }

    else if (selectedTool === "split") {
        formData.append("file", fileInput.files[0]);
        endpoint = "http://127.0.0.1:8001/split-pdf";
        downloadName = "split_pdf.zip";
    }

    try {
        showMessage("Processing your file...", false);

        const response = await fetch(endpoint, {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error("Operation failed. Please try again.");
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);

        downloadLink.href = downloadUrl;
        downloadLink.download = downloadName;
        downloadLink.style.display = "inline-block";

        if (selectedTool === "image" || selectedTool === "pdf") {
            const file = fileInput.files[0];
            const originalSize = file.size / 1024 / 1024;
            const newSize = blob.size / 1024 / 1024;
            const reduction = ((file.size - blob.size) / file.size) * 100;

            showMessage(
                `Done! Original: ${originalSize.toFixed(2)} MB | New: ${newSize.toFixed(2)} MB | Reduction: ${reduction.toFixed(2)}%`,
                true
            );
        } else {
            showMessage("Done! Your file is ready to download.", true);
        }

    } catch (error) {
        showMessage("Error: " + error.message, false);
    }
}

function showMessage(message, success) {
    resultBox.style.display = "block";
    statusText.textContent = message;

    if (success) {
        statusText.style.color = "#16803c";
    } else {
        statusText.style.color = "#e5322d";
    }
}