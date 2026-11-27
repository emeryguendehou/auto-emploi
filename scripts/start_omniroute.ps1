param()
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$runtimeDir = Join-Path $projectRoot '.runtime/omniroute'
$envFile = Join-Path $runtimeDir 'server.env'
$cliPath = Join-Path $runtimeDir 'node_modules/omniroute/bin/omniroute.mjs'
New-Item -ItemType Directory -Force -Path $runtimeDir | Out-Null
if (-not (Test-Path -LiteralPath $cliPath)) {
    & npm.cmd install --prefix $runtimeDir --save-exact omniroute@3.8.50 --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'Installation OmniRoute échouée.' }
}
if (-not (Test-Path -LiteralPath $envFile)) {
    function New-LocalSecret {
        $bytes = New-Object byte[] 32
        $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
        try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
        return [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
    }
    $settings = @(
        "DATA_DIR=$(Join-Path $runtimeDir 'data')"
        'OMNIROUTE_SERVER_HOST=127.0.0.1'
        'HOSTNAME=127.0.0.1'
        'PORT=20128'
        'REQUIRE_API_KEY=true'
        'NEXT_TELEMETRY_DISABLED=1'
        "INITIAL_PASSWORD=$(New-LocalSecret)"
        "JWT_SECRET=$(New-LocalSecret)"
        "API_KEY_SECRET=$(New-LocalSecret)"
        "STORAGE_ENCRYPTION_KEY=$(New-LocalSecret)"
    )
    [System.IO.File]::WriteAllLines($envFile, $settings, (New-Object System.Text.UTF8Encoding($false)))
}
$listener = Get-NetTCPConnection -LocalPort 20128 -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    Write-Output 'Le port 20128 est déjà utilisé. Aucun second service lancé.'
    return
}
$nodePath = (Get-Command node.exe).Source
$child = Start-Process -WindowStyle Hidden -FilePath $nodePath -ArgumentList @("--env-file=`"$envFile`"", "`"$cliPath`"", 'serve', '--no-open', '--no-tray', '--port', '20128') -WorkingDirectory $runtimeDir -RedirectStandardOutput (Join-Path $runtimeDir 'server.log') -RedirectStandardError (Join-Path $runtimeDir 'server.err') -PassThru
$child.Id | Set-Content -LiteralPath (Join-Path $runtimeDir 'launcher.pid')
Write-Output "OmniRoute démarre sur http://127.0.0.1:20128 (PID $($child.Id))."
