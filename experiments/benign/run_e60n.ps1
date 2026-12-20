$ErrorActionPreference = 'Stop'
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
if (!(Test-Path -LiteralPath $Python)) { throw "Missing Python environment: $Python" }
if (!(Test-Path -LiteralPath $Results)) { throw "Missing results folder: $Results" }
$Log = Join-Path $Results ("E60N-Launcher-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
Start-Transcript -Path $Log -NoClobber
try {
    Push-Location $PSScriptRoot
    try {
        Write-Host 'PC02 | E6.0-N | Clean dimensionality and local update audit' -ForegroundColor Cyan
        & $Python -B -m unittest test_e60m test_e60n -v
        if ($LASTEXITCODE -ne 0) { throw 'E6.0-N tests failed' }
        & $Python -B -u .\e60n.py $Results
        if ($LASTEXITCODE -ne 0) { throw 'E6.0-N incomplete. Preserve the transcript.' }
    } finally {
        Pop-Location
    }
} finally {
    Stop-Transcript
}
