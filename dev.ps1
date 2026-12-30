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
# This script restarts the API when a file changes, instead of uvicorn --reload: on
# Windows, uvicorn reloads by sending Ctrl+C to the whole terminal, which would also
# stop Vite and this script.
function Start-Api {
    Start-Process $python -ArgumentList '-m', 'uvicorn', 'main:app' `
        -WorkingDirectory $backend -NoNewWindow -PassThru
}

function Stop-Tree($process) {
    # /T also stops the children: the venv's python.exe starts the real one
    if ($process -and -not $process.HasExited) { taskkill /PID $process.Id /T /F *> $null }
}

# Changes when a backend file is saved, created, renamed or deleted
function Get-BackendState {
    $files = @(Get-ChildItem (Join-Path $backend 'App') -Recurse -Filter *.py -ErrorAction SilentlyContinue)
    $files += @(Get-Item (Join-Path $backend 'main.py'), (Join-Path $backend '.env') -ErrorAction SilentlyContinue)
    ($files | ForEach-Object { "$($_.FullName)|$($_.LastWriteTimeUtc.Ticks)" }) -join "`n"
}

$api = $null
$web = $null
try {
    $state = Get-BackendState
    $api = Start-Api
    # Vite runs through node, not npm: npm.cmd asks "Terminate batch job (Y/N)?" on Ctrl+C
    $web = Start-Process node -ArgumentList 'node_modules/vite/bin/vite.js' `
        -WorkingDirectory $frontend -NoNewWindow -PassThru

    Write-Host ''
    Write-Host 'Frontend: http://localhost:5173' -ForegroundColor Green
    Write-Host 'API docs: http://localhost:8000/scalar' -ForegroundColor Green
    Write-Host 'Ctrl+C to stop both' -ForegroundColor Green
    Write-Host ''

    $warned = $false
    while (-not $web.HasExited) {
        Start-Sleep -Milliseconds 500

        $newState = Get-BackendState
        if ($newState -ne $state) {
            $state = $newState
            Write-Host 'Backend changed: restarting the API...' -ForegroundColor Cyan
            Stop-Tree $api
            $api = Start-Api
            $warned = $false
        }
        elseif ($api.HasExited -and -not $warned) {
            # Usually an error in the code (see above): wait for the next save
            Write-Host 'The API stopped. Fix the error and save: it will start again.' -ForegroundColor Yellow
            $warned = $true
        }
    }
    Write-Host 'The frontend stopped: closing the API.' -ForegroundColor Yellow
}
finally {
    # Runs on Ctrl+C too
    Stop-Tree $api
    Stop-Tree $web
}
