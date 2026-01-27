# Remiro AI - Start Both Servers Script
# This script starts both backend and frontend servers in separate windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  REMIRO AI - SERVER STARTUP" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $ScriptDir "backend"
$FrontendDir = Join-Path $ScriptDir "frontend"

Write-Host "Step 1: Starting Backend Server..." -ForegroundColor Yellow
Write-Host "Location: $BackendDir" -ForegroundColor Gray
Write-Host ""

# Start backend in a new window
Start-Process powershell -ArgumentList `
    "-NoExit", `
    "-Command", `
    "cd '$BackendDir'; Write-Host 'BACKEND SERVER' -ForegroundColor Green; Write-Host '==================' -ForegroundColor Green; .\start.ps1"

Write-Host "✅ Backend server window opened" -ForegroundColor Green
Write-Host "   Waiting 5 seconds for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "Step 2: Starting Frontend Server..." -ForegroundColor Yellow
Write-Host "Location: $FrontendDir" -ForegroundColor Gray
Write-Host ""

# Start frontend in a new window
Start-Process powershell -ArgumentList `
    "-NoExit", `
    "-Command", `
    "cd '$FrontendDir'; Write-Host 'FRONTEND SERVER' -ForegroundColor Green; Write-Host '==================' -ForegroundColor Green; Write-Host ''; npm run dev"

Write-Host "✅ Frontend server window opened" -ForegroundColor Green
Write-Host ""

Write-Host "Waiting 8 seconds for servers to fully start..." -ForegroundColor Gray
Start-Sleep -Seconds 8

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CHECKING SERVER STATUS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check backend
Write-Host "Checking Backend (Port 8000)..." -ForegroundColor Yellow
try {
    $backend = Invoke-WebRequest -Uri "http://localhost:8000/api/tools" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✅ Backend is UP and responding (Status: $($backend.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Backend may still be starting up..." -ForegroundColor Yellow
    Write-Host "   Check the backend window for any errors" -ForegroundColor Gray
}

Write-Host ""

# Check frontend
Write-Host "Checking Frontend (Port 3000)..." -ForegroundColor Yellow
try {
    $frontend = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✅ Frontend is UP and responding (Status: $($frontend.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Frontend may still be starting up..." -ForegroundColor Yellow
    Write-Host "   Check the frontend window for any errors" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  SERVERS STARTED!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "🌐 Frontend URL:  " -NoNewline -ForegroundColor White
Write-Host "http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔧 Backend API:   " -NoNewline -ForegroundColor White
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "📚 API Docs:      " -NoNewline -ForegroundColor White
Write-Host "http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "⚠️  IMPORTANT:" -ForegroundColor Yellow
Write-Host "   - Keep both PowerShell windows open!" -ForegroundColor White
Write-Host "   - Don't close them or press Ctrl+C" -ForegroundColor White
Write-Host "   - To stop servers: Press Ctrl+C in each window" -ForegroundColor White
Write-Host ""
Write-Host "Opening browser to http://localhost:3000 ..." -ForegroundColor Gray
Start-Sleep -Seconds 2
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
