param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$workspaceRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$defenseRoot = 'C:\Users\Asus\AGAPAY-Defense\station1-20261115'
if (-not $CheckOnly) {
    $apiListeners = @(Get-NetTCPConnection -LocalPort 8126 -State Listen -ErrorAction SilentlyContinue)
    if ($apiListeners.Count -eq 0) {
        & (Join-Path $workspaceRoot 'agapay-backend\.venv-auth\Scripts\python.exe') (Join-Path $PSScriptRoot 'defense_runtime.py') start
        if ($LASTEXITCODE -ne 0) { throw 'Existing guarded defense API startup failed.' }
    }
    $gatewayListeners = @(Get-NetTCPConnection -LocalPort 8127 -State Listen -ErrorAction SilentlyContinue)
    if ($gatewayListeners.Count -eq 0) {
        & (Join-Path $workspaceRoot 'agapay-backend\.venv-auth\Scripts\python.exe') (Join-Path $PSScriptRoot 'start_forecast_gateway.py') --resume
        if ($LASTEXITCODE -ne 0) { throw 'Pinned forecast gateway did not resume; existing services untouched.' }
    }
    $launcher = Join-Path $defenseRoot 'start-defense-forecast-web.cjs'
    if (-not (Test-Path -LiteralPath $launcher)) { throw 'Forecast web preparation missing.' }
    $webListeners = @(Get-NetTCPConnection -LocalPort 3036 -State Listen -ErrorAction SilentlyContinue)
    if ($webListeners.Count -eq 0) {
        Start-Process -FilePath 'C:\Program Files\nodejs\node.exe' -ArgumentList @($launcher) -WorkingDirectory (Join-Path $defenseRoot 'web') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $defenseRoot 'logs\forecast-web.stdout.log') -RedirectStandardError (Join-Path $defenseRoot 'logs\forecast-web.stderr.log') | Out-Null
    }
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        try {
            $status = Invoke-RestMethod -Uri 'http://127.0.0.1:8127/ready' -TimeoutSec 1
            if ($status.status -eq 'ready' -and @(Get-NetTCPConnection -State Listen -LocalPort 3036 -ErrorAction SilentlyContinue).Count -eq 1) { $ready = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) { throw 'Forecast services did not become ready; inspect their logs.' }
}
& (Join-Path $PSScriptRoot 'start-defense.ps1') -CheckOnly
if ($LASTEXITCODE -ne 0) { throw 'Defense preflight failed; inspect runtime identities.' }
if (-not $CheckOnly -and (Get-Command adb -ErrorAction SilentlyContinue)) {
    $deviceLines = & adb devices
    if ($LASTEXITCODE -ne 0) { throw 'USB tunnel check failed; API and web remain running.' }
    foreach ($approvedPhone in @('CAAYMZMJSSB6PR4S', '148027057Y003050')) {
        if ($deviceLines -match "^$approvedPhone\s+device$") {
            & adb -s $approvedPhone reverse tcp:8127 tcp:8127
            if ($LASTEXITCODE -ne 0) { throw 'An approved phone tunnel could not be restored.' }
        }
    }
}
