python -m venv .venv

.venv\Scripts\Activate.ps1

Write-Host "--- Installing Dependencies ---" -ForegroundColor Cyan
pip install -r requirements.txt

Write-Host "--- Starting Backend on Port 8001 ---" -ForegroundColor Green
python main.py