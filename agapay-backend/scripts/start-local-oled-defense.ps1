param([switch]$CheckOnly, [switch]$Stop)
$ErrorActionPreference = 'Stop'
if ($CheckOnly -and $Stop) { throw 'Choose CheckOnly or Stop, not both.' }
$oledProject = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$oledPython = Join-Path $oledProject 'agapay-backend/.venv-auth/Scripts/python.exe'
$oledControl = Join-Path $oledProject 'data/station1-oled-forecast-20261116/control_oled_feed.py'
$oledMode = if ($Stop) { '--stop' } elseif ($CheckOnly) { '--check' } else { '--start' }
& $oledPython $oledControl $oledMode
exit $LASTEXITCODE
