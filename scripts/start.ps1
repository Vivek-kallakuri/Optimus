# Personal Finance Journal - Start Script
# This script sets up and runs both backend and frontend development servers

Write-Host "=== Personal Finance Journal Startup ===" -ForegroundColor Cyan
Write-Host ""

# Get the project root directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
Set-Location $projectRoot

Write-Host "Project root: $projectRoot" -ForegroundColor Gray
Write-Host ""

# ============================================================================
# Backend Setup
# ============================================================================

Write-Host "Setting up backend..." -ForegroundColor Yellow

$backendDir = Join-Path $projectRoot "backend"
$venvDir = Join-Path $backendDir "venv"
$requirementsFile = Join-Path $backendDir "requirements.txt"

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python not found. Please install Python 3.12+" -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-Not (Test-Path $venvDir)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    Set-Location $backendDir
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
    Write-Host "Virtual environment created successfully" -ForegroundColor Green
}

# Activate virtual environment and install requirements
Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
Set-Location $backendDir

$activateScript = Join-Path $venvDir "Scripts\Activate.ps1"
& $activateScript

# Install requirements
pip install -r requirements.txt --quiet
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Some packages may have failed to install" -ForegroundColor Yellow
} else {
    Write-Host "Backend dependencies installed" -ForegroundColor Green
}

Write-Host ""

# ============================================================================
# Frontend Setup
# ============================================================================

Write-Host "Setting up frontend..." -ForegroundColor Yellow

$frontendDir = Join-Path $projectRoot "frontend"
$nodeModules = Join-Path $frontendDir "node_modules"

Set-Location $frontendDir

# Check if Node is installed
try {
    $nodeVersion = node --version 2>&1
    Write-Host "Found Node: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Node.js not found. Please install Node.js LTS" -ForegroundColor Red
    exit 1
}

# Install npm dependencies if needed
if (-Not (Test-Path $nodeModules)) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to install frontend dependencies" -ForegroundColor Red
        exit 1
    }
    Write-Host "Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "Frontend dependencies already installed" -ForegroundColor Green
}

Write-Host ""

# ============================================================================
# Check for .env file and OpenAI API key
# ============================================================================

$envFile = Join-Path $projectRoot ".env"
if (-Not (Test-Path $envFile)) {
    Write-Host "WARNING: No .env file found" -ForegroundColor Yellow
    Write-Host "Creating .env template..." -ForegroundColor Yellow
    
    $envTemplate = @"
# OpenAI API Configuration
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=your-api-key-here

# Optional: Change the model (default: gpt-4o-mini)
# OPENAI_MODEL=gpt-4o-mini

# Optional: Database location (default: ./data/journal.db)
# DATABASE_URL=sqlite:///./data/journal.db
"@
    
    $envTemplate | Out-File -FilePath $envFile -Encoding UTF8
    Write-Host "Created .env file. Please add your OPENAI_API_KEY" -ForegroundColor Yellow
    Write-Host "The app will work with fallback parsing if no key is provided" -ForegroundColor Gray
}

Write-Host ""

# ============================================================================
# Start Servers
# ============================================================================

Write-Host "=== Starting Servers ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend will run at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Frontend will run at: http://localhost:5173" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C in either window to stop the servers" -ForegroundColor Yellow
Write-Host ""

Start-Sleep -Seconds 2

# Start backend in new window
Write-Host "Starting backend server..." -ForegroundColor Yellow
$backendCommand = "Set-Location '$backendDir'; & '$activateScript'; python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCommand

Start-Sleep -Seconds 3

# Start frontend in new window
Write-Host "Starting frontend server..." -ForegroundColor Yellow
$frontendCommand = "Set-Location '$frontendDir'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCommand

Start-Sleep -Seconds 3

# Open browser
Write-Host ""
Write-Host "Opening browser..." -ForegroundColor Green
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "=== Startup Complete ===" -ForegroundColor Cyan
Write-Host "Both servers are running in separate windows" -ForegroundColor Green
Write-Host "You can close this window now" -ForegroundColor Gray