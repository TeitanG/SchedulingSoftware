# Starts the whole development environment in one terminal:
#   PostgreSQL (Docker) + API (uvicorn) + frontend (Vite)
# Usage, from the repo root:  .\dev.ps1
# Ctrl+C stops the API and the frontend. The database keeps running
# (stop it with: docker compose stop).

$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'
$python = Join-Path $backend 'venv\Scripts\python.exe'
$vite = Join-Path $frontend 'node_modules\vite\bin\vite.js'
$composeFile = Join-Path $root 'docker-compose.yml'

# --- Checks: fail early with a clear message ---
if (-not (Test-Path $python)) { throw "Missing backend\venv. Create it and install requirements.txt." }
if (-not (Test-Path $vite)) { throw "Missing frontend\node_modules. Run 'npm install' in frontend\." }

foreach ($port in 8000, 5173) {
    if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {
        throw "Port $port is already in use. Is the API or the frontend running in another terminal?"
    }
}

# --- 1. Database ---
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Starting Docker Desktop (this can take a minute)...' -ForegroundColor Cyan
    docker desktop start
    if ($LASTEXITCODE -ne 0) { throw 'Docker Desktop did not start. Open it by hand and try again.' }
}

docker compose -f $composeFile up -d
if ($LASTEXITCODE -ne 0) { throw 'docker compose up failed.' }

Write-Host 'Waiting for PostgreSQL...' -ForegroundColor Cyan
$ready = $false
for ($i = 0; $i -lt 30 -and -not $ready; $i++) {
    docker compose -f $composeFile exec -T db pg_isready -h localhost -U app -d scheduling *> $null
    $ready = $LASTEXITCODE -eq 0
    if (-not $ready) { Start-Sleep -Seconds 1 }
}
if (-not $ready) { throw "PostgreSQL is not ready. Check 'docker compose logs db'." }

# --- 2. API and frontend, sharing this terminal ---
$processes = @()
try {
    $processes += Start-Process $python -ArgumentList '-m', 'uvicorn', 'main:app', '--reload' `
        -WorkingDirectory $backend -NoNewWindow -PassThru
    # Vite runs through node, not npm: npm.cmd asks "Terminate batch job (Y/N)?" on Ctrl+C
    $processes += Start-Process node -ArgumentList 'node_modules/vite/bin/vite.js' `
        -WorkingDirectory $frontend -NoNewWindow -PassThru

    Write-Host ''
    Write-Host 'Frontend: http://localhost:5173' -ForegroundColor Green
    Write-Host 'API docs: http://localhost:8000/scalar' -ForegroundColor Green
    Write-Host 'Ctrl+C to stop both' -ForegroundColor Green
    Write-Host ''

    # If one of them dies, stop the other too
    while (-not ($processes | Where-Object HasExited)) { Start-Sleep -Milliseconds 500 }
    Write-Host 'The API or the frontend stopped: closing the other one.' -ForegroundColor Yellow
}
finally {
    # Runs on Ctrl+C too. /T also stops the children (uvicorn --reload creates one)
    foreach ($process in $processes) {
        if (-not $process.HasExited) { taskkill /PID $process.Id /T /F *> $null }
    }
}
