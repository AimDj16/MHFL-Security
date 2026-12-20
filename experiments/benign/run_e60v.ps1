$ErrorActionPreference = 'Stop'
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
if (!(Test-Path -LiteralPath $Python -PathType Leaf) -or !(Test-Path -LiteralPath $Results -PathType Container)) {
    throw 'Missing PC02 Python environment or results directory'
}
$OutputDir = Join-Path $Results ("E60V-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$Log = Join-Path $Results ("E60V-Launcher-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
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
            Write-Host "PC02 | E6.0-V | IDS configuration consolidation and readiness audit | $Revision"
            & $Python -E -B -m unittest test_e60v test_e60s -v -b
            if ($LASTEXITCODE) { throw 'E6.0-V tests failed' }
            & $Python -E -B -u .\e60v.py $Results $OutputDir $Revision
            if ($LASTEXITCODE) { throw 'E6.0-V incomplete. Preserve all files and inspect the transcript.' }
            $Hash = (Get-FileHash -LiteralPath "$OutputDir.zip" -Algorithm SHA256).Hash
            $Expected = ((Get-Content -LiteralPath "$OutputDir.zip.sha256" -Raw) -split '\s+')[0]
            if ($Hash -ne $Expected) { throw 'Report checksum mismatch' }
            Import-Csv (Join-Path $OutputDir 'readiness_matrix.csv') |
                Format-Table dataset,representative,planned,configuration_integrity,scientific_completeness,execution_readiness,released -AutoSize | Out-String -Width 180 | Write-Host
            Get-Content -LiteralPath (Join-Path $OutputDir 'outstanding_requirements.json') -Raw
            Write-Host "Report $OutputDir.zip | SHA256 $Hash"
            Write-Host 'E6.0-V complete | Inputs preserved | Integrity PASS | Readiness HOLD | 0 released' -ForegroundColor Green
        } finally { Pop-Location }
    } finally { Stop-Transcript }
} finally { $Lock.Dispose() }
