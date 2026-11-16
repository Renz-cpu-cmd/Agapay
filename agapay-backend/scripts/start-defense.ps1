param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$workspaceRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$defenseRoot = 'C:\Users\Asus\AGAPAY-Defense\station1-20261115'
$apiPython = Join-Path $workspaceRoot 'agapay-backend\.venv-auth\Scripts\python.exe'
$inspectionPython = Join-Path $workspaceRoot 'agapay-backend\.venv-ml\Scripts\python.exe'
if (-not (Test-Path -LiteralPath (Join-Path $defenseRoot 'private\preparation.json'))) { throw 'Prepare the named defense root first; this command never restores or overwrites a database.' }
if (-not $CheckOnly) {
    $apiListeners = @(Get-NetTCPConnection -State Listen -LocalPort 8126 -ErrorAction SilentlyContinue)
    if ($apiListeners.Count -eq 0) {
        & $apiPython (Join-Path $workspaceRoot 'agapay-backend\scripts\defense_runtime.py') start
        if ($LASTEXITCODE -ne 0) { throw 'Defense API startup failed.' }
    }
    $webListeners = @(Get-NetTCPConnection -State Listen -LocalPort 3036 -ErrorAction SilentlyContinue)
    if ($webListeners.Count -eq 0) {
        Start-Process -FilePath 'C:\Program Files\nodejs\node.exe' -ArgumentList @((Join-Path $defenseRoot 'start-defense-web.cjs')) -WorkingDirectory (Join-Path $defenseRoot 'web') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $defenseRoot 'logs\web.stdout.log') -RedirectStandardError (Join-Path $defenseRoot 'logs\web.stderr.log') | Out-Null
    }
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        try {
            $status = Invoke-RestMethod -Uri 'http://127.0.0.1:8126/ready' -TimeoutSec 1
            if ($status.status -eq 'ready' -and @(Get-NetTCPConnection -State Listen -LocalPort 3036 -ErrorAction SilentlyContinue).Count -eq 1) { $ready = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) { throw 'Defense services did not become ready; inspect only their new runtime logs.' }
}
& $inspectionPython (Join-Path $workspaceRoot 'agapay-backend\scripts\defense_preflight.py')
if ($LASTEXITCODE -ne 0) { throw 'Defense preflight failed. Existing bench services were not changed.' }
