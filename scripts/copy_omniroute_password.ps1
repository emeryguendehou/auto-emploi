param()
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$envFile = Join-Path $projectRoot '.runtime/omniroute/server.env'
$entry = Get-Content -LiteralPath $envFile | Where-Object { $_ -match '^INITIAL_PASSWORD=' } | Select-Object -First 1
if (-not $entry) { throw 'INITIAL_PASSWORD introuvable dans server.env.' }
$password = $entry.Substring('INITIAL_PASSWORD='.Length).Trim()
if (-not $password) { throw 'INITIAL_PASSWORD est vide.' }
Set-Clipboard -Value $password
Write-Output 'Mot de passe initial copie. Collez-le dans http://127.0.0.1:20128/dashboard.'
Write-Output 'Si vous avez change le mot de passe depuis, utilisez votre nouveau mot de passe.'
