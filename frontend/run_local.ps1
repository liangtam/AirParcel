# AirParcel Local Development Server
# Usage: Right-click > Run with PowerShell

Write-Host "--- AirParcel Frontend Setup ---" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Detected: $pythonVersion" -ForegroundColor Green
    
    Write-Host "Starting local server at http://localhost:8000" -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to stop."

    Start-Process "http://localhost:8000/home.html"
    python -m http.server 8000
}
catch {
    Write-Host "Python not found. Attempting to use Node..." -ForegroundColor Yellow
    try {
        npx http-server -p 8000 -o /home.html
    }
    catch {
        Write-Host "Error: Neither Python nor Node.js found." -ForegroundColor Red
        Write-Host "Please install Python or simply open home.html in your browser (some features may be limited)."
        Pause
    }
}