$ErrorActionPreference = 'Stop'
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
if (!(Test-Path -LiteralPath $Python -PathType Leaf) -or !(Test-Path -LiteralPath $Results -PathType Container)) {
    throw 'Missing PC02 Python environment or results directory'
}
$Log = Join-Path $Results ("E60R-Launcher-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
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
            Write-Host "PC02 | E6.0-R | clean IDS audit | $Revision"
            & $Python -E -B -m unittest test_e60r -v
            if ($LASTEXITCODE) { throw 'E6.0-R tests failed' }
            & $Python -E -B -u .\e60r.py $Results $Revision
            if ($LASTEXITCODE) { throw 'E6.0-R incomplete. Preserve all files and inspect the transcript.' }
            Write-Host 'E6.0-R complete | Prior checksums unchanged | Stage 7C.2b open' -ForegroundColor Green
        } finally { Pop-Location }
    } finally { Stop-Transcript }
} finally { $Lock.Dispose() }
