[CmdletBinding()]
param([switch]$MetadataOnly)
$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'This launcher is for PC02 only.' }
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'PC02 Python unavailable' }
if (-not (Test-Path -LiteralPath $Results -PathType Container)) { throw 'Local results unavailable' }
$Id = 'RC02-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$OutputDir = Join-Path (Join-Path $HOME 'MHFL-audits') $Id
$Rev = git -C $PSScriptRoot rev-parse HEAD
if ($LASTEXITCODE) { throw 'Cannot identify checkout' }
$Dirty = git -C $PSScriptRoot status --porcelain
if ($LASTEXITCODE -or $Dirty) { throw 'Use a fresh checkout' }
Write-Host "RC-02 | PC02 | $Rev | Output $OutputDir"
$Options = @()
if (-not $MetadataOnly) {
    foreach ($Name in @('E60A-Images.queue.lock','E60G.lock')) {
        $LockPath = Join-Path $Results $Name
        if (Test-Path -LiteralPath $LockPath -PathType Leaf) {
            try {
                $Probe = [IO.File]::Open($LockPath,'Open','Read','ReadWrite')
                $Probe.Dispose()
            } catch {
                Write-Warning "Busy or inaccessible $Name. Using metadata only."
                $MetadataOnly = $true
            }
        }
    }
    if (-not $MetadataOnly) { $Options += '--full' }
}
Push-Location $PSScriptRoot
try {
    & $Python -E -s -B -m unittest discover -s . -p 'test_*.py' -v -b
    if ($LASTEXITCODE) { throw 'RC-02 tests failed' }
    & $Python -E -s -B .\audit.py --results $Results --output $OutputDir @Options
    $Code = $LASTEXITCODE
    if ($Code -notin @(0,2) -or !(Test-Path -LiteralPath (Join-Path $OutputDir 'RC02.zip.sha256'))) {
        throw 'RC-02 incomplete. Retain all files for review.'
    }
    $Archive = Join-Path $OutputDir 'RC02.zip'
    $Expected = ((Get-Content -LiteralPath "$Archive.sha256" -Raw) -split '\s+')[0]
    if ((Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash -ne $Expected) {
        throw 'RC-02 report checksum mismatch'
    }
    $Report = Get-Content -LiteralPath (Join-Path $OutputDir 'summary.json') -Raw | ConvertFrom-Json
    if ($Report.revision -ne $Rev -or $Report.release_authorised -ne $false) { throw 'Wrong report identity' }
    $Report | ConvertTo-Json -Depth 8
    Write-Host "Verified report $Archive"
    if ($Code -ne 0) { throw 'Integrity or parsing failure. Inspect summary.json and evidence.json.' }
} finally {
    Pop-Location
}
