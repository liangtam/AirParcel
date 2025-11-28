const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadBtn = document.getElementById('upload-btn');
const uploadStatus = document.getElementById('upload-status');
const fileNameDisplay = document.getElementById('file-name-display');
const resultArea = document.getElementById('result-area');
const generatedCodeDisplay = document.getElementById('generated-code');

const codeInput = document.getElementById('code-input');
const downloadBtn = document.getElementById('download-btn');

let selectedFile = null;


// Click to Browse
dropZone.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelection(e.target.files[0]);
    }
});

// Drag & Drop Visuals
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    
    if (e.dataTransfer.files.length > 0) {
        handleFileSelection(e.dataTransfer.files[0]);
    }
});

function handleFileSelection(file) {
    selectedFile = file;
    fileNameDisplay.textContent = `Selected: ${file.name} (${formatBytes(file.size)})`;
    uploadStatus.style.display = 'block';
    resultArea.style.display = 'none';
}

uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    uploadBtn.textContent = "Encrypting & Uploading...";
    uploadBtn.disabled = true;

    await new Promise(r => setTimeout(r, 1500));

    const mockResponse = {
        code: "RIVER-PLANT-9", 
        expiresIn: 1800
    };

    uploadBtn.textContent = "Get Secure Code";
    uploadBtn.disabled = false;
    generatedCodeDisplay.textContent = mockResponse.code;
    resultArea.style.display = 'block';
});



downloadBtn.addEventListener('click', async () => {
    const code = codeInput.value.toUpperCase().trim();
    if (!code) {
        alert("Please enter a code.");
        return;
    }

    downloadBtn.textContent = "Searching...";
    downloadBtn.disabled = true;

    await new Promise(r => setTimeout(r, 1500));

    if (code === "RIVER-PLANT-9") {
        alert("Success! Downloading file stub...");
    } else {
        alert("Error: Code not found or expired.");
    }

    downloadBtn.textContent = "Download";
    downloadBtn.disabled = false;
});

function formatBytes(bytes, decimals = 2) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}