const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadBtn = document.getElementById('upload-btn');
const uploadStatus = document.getElementById('upload-status');
const fileNameDisplay = document.getElementById('file-name-display');
const resultArea = document.getElementById('result-area');
const generatedCodeDisplay = document.getElementById('generated-code');

const codeInput = document.getElementById('code-input');
const downloadBtn = document.getElementById('download-btn');

const LOCAL_API_URL = "http://127.0.0.1:8001/api";
const DEPLOYED_DEV_API_URL = "https://cbve0dgmh8.execute-api.ca-central-1.amazonaws.com/dev/api";

const API_URL = DEPLOYED_DEV_API_URL

let selectedFile = null;

let VERBOSE = true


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

async function getPermissionToUpload() {
    const fileHash = await calculateFileHash(selectedFile);
    if (VERBOSE) console.log("File Hash:", fileHash);
    const response = await fetch(`${API_URL}/initiate-upload`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            filename: selectedFile.name,
            filesize: selectedFile.size,
            content_type: selectedFile.type || 'application/octet-stream',
            file_hash: fileHash 
        })
    });

    if (!response.ok) throw new Error("Backend Error");
    
    return await response.json();
}

async function uploadToS3(presigned_url) {
    uploadBtn.textContent = "Uploading to S3...";
    if (VERBOSE) console.log(`Uploading to: ${presigned_url}`);

    const response = await fetch(presigned_url, { method: 'PUT', body: selectedFile });
    await new Promise(r => setTimeout(r, 1000));
    if (!response.ok) {
        if (VERBOSE) console.log(`Error: ${response.statusText}`)
        throw new Error("Could not upload to S3.")
    } else {
        console.log("Successfully uploaded to S3.")
    }
}

uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    uploadBtn.textContent = "Requesting Access...";
    uploadBtn.disabled = true;
    if (VERBOSE) console.log("Upload button clicked.")

    try {
        const { transfer_code, presigned_url, _, status } = await getPermissionToUpload();
        if (status == "already_exists") {
            alert("This file is already uploaded.")
        } else {
            await uploadToS3(presigned_url);
        }

        generatedCodeDisplay.textContent = transfer_code;
    } catch (err) {
        alert("Upload Failed: " + err.message);
    } finally {
        uploadBtn.textContent = "Upload";
        resultArea.style.display = 'block';
        uploadBtn.disabled = false;
    }
});



downloadBtn.addEventListener('click', async () => {
    const code = codeInput.value.toUpperCase().trim();
    if (!code) {
        alert("Please enter a code.");
        return;
    }

    downloadBtn.textContent = "Verifying...";
    downloadBtn.disabled = true;

    try {
        const response = await fetch(`${API_URL}/get-download-url`,
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ transfer_code: code })
            });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || "Code invalid");
        }

        const data = await response.json();
        presignedUrl = data.download_url
        
        console.log(`Downloading from: ${presignedUrl}`);
        alert(`Success! File '${data.filename}' found. Downloading...`);
        window.location.href = presignedUrl;

    } catch (err) {
        alert(err.message);
    } finally {
        downloadBtn.textContent = "Download";
        downloadBtn.disabled = false;
    }
});

function formatBytes(bytes, decimals = 2) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const dm = decimals < 0 ? 0 : decimals;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

// --- Hashing Utility ---
async function calculateFileHash(file) {
    const arrayBuffer = await file.arrayBuffer();
    const hashBuffer = await crypto.subtle.digest('SHA-256', arrayBuffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    // Convert bytes to hex string
    const hashHex = hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    return hashHex;
}