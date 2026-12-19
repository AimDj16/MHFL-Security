$ErrorActionPreference = 'Stop'
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
if (!(Test-Path -LiteralPath $Python -PathType Leaf) -or !(Test-Path -LiteralPath $Results -PathType Container)) {
    throw 'Missing PC02 Python environment or results directory'
}
$Log = Join-Path $Results ("E60S-Launcher-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
$Lock = [IO.File]::Open((Join-Path $Results 'E60G.lock'),'OpenOrCreate','ReadWrite','None')
try {
    Start-Transcript -Path $Log -NoClobber
    try {
        Push-Location $PSScriptRoot
        try {
            $Revision = git rev-parse HEAD
            if ($LASTEXITCODE) { throw 'Unable to identify checkout' }
            $Dirty = git status --porcelain
            if ($LASTEXITCODE -or $Dirty) { throw 'Require a clean checkout' }
            Write-Host "PC02 | E6.0-S | IDS registry and readiness audit | $Revision"
            & $Python -E -B -m unittest test_e60s -v -b
            if ($LASTEXITCODE) { throw 'E6.0-S tests failed' }
            & $Python -E -B -u .\e60s.py $Results $Revision
            if ($LASTEXITCODE) { throw 'E6.0-S incomplete. Preserve all files and inspect the transcript.' }
            Write-Host 'E6.0-S complete | Prior checksums unchanged | Planning only | 0 released' -ForegroundColor Green
        } finally { Pop-Location }
    } finally { Stop-Transcript }
} finally { $Lock.Dispose() }
