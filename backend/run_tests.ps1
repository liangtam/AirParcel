python -m venv .venv

.venv\Scripts\Activate.ps1

Write-Host "--- Installing Dependencies ---" -ForegroundColor Cyan
pip install -r requirements.txt

Write-Host "--- Running smoke tests ---" -ForegroundColor Green
python -m pytest

