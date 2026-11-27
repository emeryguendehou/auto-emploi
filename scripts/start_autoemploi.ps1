param()
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
& (Join-Path $PSScriptRoot 'start_omniroute.ps1')
Push-Location $projectRoot
try {
    $venvPath = (& poetry env info --path).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Environnement Poetry absent : exécuter poetry install.' }
    $pythonPath = Join-Path $venvPath 'Scripts/python.exe'
    if (-not (Test-Path -LiteralPath (Join-Path $projectRoot 'dashboard/static/index.html'))) {
        & npm.cmd --prefix dashboard/frontend run build
        if ($LASTEXITCODE -ne 0) { throw 'Compilation du dashboard échouée.' }
    }
    if (Get-NetTCPConnection -LocalPort 9090 -State Listen -ErrorAction SilentlyContinue) {
        Write-Output 'Le dashboard est déjà sur le port 9090 ; aucun second processus lancé.'
        return
    }
    New-Item -ItemType Directory -Force -Path (Join-Path $projectRoot 'logs') | Out-Null
    $child = Start-Process -WindowStyle Hidden -FilePath $pythonPath -ArgumentList '-m','uvicorn','dashboard.app:app','--host','127.0.0.1','--port','9090' -WorkingDirectory $projectRoot -RedirectStandardOutput (Join-Path $projectRoot 'logs/dashboard.log') -RedirectStandardError (Join-Path $projectRoot 'logs/dashboard_err.log') -PassThru
    Write-Output "Auto-emploi : http://127.0.0.1:9090 (PID $($child.Id))."
} finally { Pop-Location }
