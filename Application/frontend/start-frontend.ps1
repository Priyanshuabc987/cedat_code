# Quick script to start frontend locally

Write-Host "=== Starting Frontend Development Server ===" -ForegroundColor Cyan
Write-Host ""

$frontendDir = "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
Set-Location $frontendDir

# Check if node_modules exists
if (!(Test-Path "node_modules")) {
    Write-Host "[1/2] Installing dependencies..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✅ Dependencies already installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "[2/2] Starting development server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Frontend will be available at: http://localhost:3000" -ForegroundColor White
Write-Host "Backend should be running at: http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Gray
Write-Host ""

# Start dev server
npm run dev
