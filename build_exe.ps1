$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Project virtual environment not found. Create .venv and install requirements first."
}

& $python -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install the executable build dependencies."
}

& $python -m PyInstaller `
    --clean `
    --noconfirm `
    --onefile `
    --name SmartCarMarketplace `
    --add-data "templates;templates" `
    --add-data "static;static" `
    --collect-all psycopg2 `
    launcher.py
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed to build SmartCarMarketplace.exe."
}

Write-Output "Built: $PSScriptRoot\dist\SmartCarMarketplace.exe"
