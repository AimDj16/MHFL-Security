param(
    # Folder on THIS machine that holds the clean runs (ZIPs and/or extracted run folders).
    # It is searched recursively and only read, never changed.
    [Parameter(Mandatory = $true)]
    [string]$Source
)

$ErrorActionPreference = "Stop"

$Branch = "feature/unified-attacks"
$Base = "9317a05d582a4e28338b7b062195458d5f0462fe"
$Commit = "74ba98ef6a89b789ffbe16f006b87a0769c3cb22"

# Clean rounds read from every history. Round 0 is excluded. 1..96 matches the poisoning window.
$WindowStart = 1
$WindowStop = 96

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"

$Repo = Join-Path $HOME "MHFL-SIGMA-$Stamp"
$Audit = Join-Path $HOME "MHFL-audits"
$Name = "SIGMA-EXTRACT-$env:COMPUTERNAME-$Stamp"
$Out = Join-Path $Audit $Name
$Zip = Join-Path $Audit "$Name.zip"
$Log = Join-Path $Audit "$Name.log"

$Python = Join-Path $HOME `
    ".mhfl-envs\fa08c-cu130\Scripts\python.exe"

if (!(Test-Path -LiteralPath $Python)) {
    throw "Python environment unavailable."
}

if (!(Test-Path -LiteralPath $Source -PathType Container)) {
    throw "Source folder not found: $Source"
}

New-Item -ItemType Directory -Path $Audit -Force |
    Out-Null

if ((Test-Path $Repo) -or (Test-Path $Out) -or (Test-Path $Zip)) {
    throw "Output collision. Preserve existing directories."
}

# Cheap fingerprint of every source file (path, size, write time). Not a content hash.
function Get-Fingerprint($Folder) {
    $Lines = Get-ChildItem -LiteralPath $Folder -Recurse -File |
        Sort-Object FullName |
        ForEach-Object {
            "{0}|{1}|{2}" -f $_.FullName, $_.Length, $_.LastWriteTimeUtc.Ticks
        }
    $Bytes = [Text.Encoding]::UTF8.GetBytes(($Lines -join "`n"))
    $Sha = [Security.Cryptography.SHA256]::Create()
    [BitConverter]::ToString($Sha.ComputeHash($Bytes)).Replace("-", "")
}

Start-Transcript -Path $Log -NoClobber

try {
    Write-Host "`n============================================" -ForegroundColor Cyan
    Write-Host " SIGMA EXTRACT | $env:COMPUTERNAME"
    Write-Host " CLEAN CLIENT-UPDATE RMS | ONE MACHINE"
    Write-Host " READ-ONLY | NO TRAINING | NO RULE CHOSEN"
    Write-Host "============================================" -ForegroundColor Cyan

    Get-Date

    Write-Host "`n=== 1. ENVIRONMENT ===" -ForegroundColor Cyan

    Write-Host "Computer: $env:COMPUTERNAME"

    & $Python -E -s -B -c "import sys, numpy; print(sys.version); print('numpy', numpy.__version__)"

    if ($LASTEXITCODE) {
        throw "Python or NumPy verification failed."
    }

    git --version

    Write-Host "`n=== 2. SOURCE FINGERPRINT ===" -ForegroundColor Cyan

    $Before = Get-Fingerprint $Source
    $Count = @(Get-ChildItem -LiteralPath $Source -Recurse -File).Count

    Write-Host "Files under source: $Count"
    Write-Host "Fingerprint: $Before"

    Write-Host "`n=== 3. PINNED CHECKOUT ===" -ForegroundColor Cyan

    git -c core.autocrlf=false clone `
        --branch $Branch `
        --single-branch `
        https://github.com/AimDj16/MHFL-Security.git `
        $Repo

    if ($LASTEXITCODE) {
        throw "GitHub checkout failed."
    }

    git -C $Repo -c advice.detachedHead=false checkout --quiet $Commit

    if ($LASTEXITCODE) {
        throw "Pinned commit unavailable."
    }

    $Actual = git -C $Repo rev-parse HEAD

    if ($LASTEXITCODE -or $Actual -ne $Commit) {
        throw "Calibration commit mismatch."
    }

    git -C $Repo merge-base --is-ancestor $Base $Commit

    if ($LASTEXITCODE) {
        throw "RC-05A base is not an ancestor of the calibration commit."
    }

    Write-Host "[PASS] Calibration commit verified" -ForegroundColor Green
    Write-Host "[PASS] RC-05A base is an ancestor" -ForegroundColor Green

    git -C $Repo log --oneline "$Base..HEAD"

    $Changed = git -C $Repo diff --name-status --diff-filter=DMRTUXB $Base HEAD

    if ($LASTEXITCODE -or $Changed) {
        throw "Calibration commits modified or removed an existing file."
    }

    Write-Host "[PASS] Additions only" -ForegroundColor Green

    Write-Host "`n=== 4. SYNTHETIC TESTS ===" -ForegroundColor Cyan

    $Bench = Join-Path $Repo "experiments\benign"

    foreach ($Test in @("test_client_rms_reference.py", "test_unified_attacks.py")) {
        & $Python -E -s -B (Join-Path $Bench $Test)

        if ($LASTEXITCODE) {
            throw "Test failed: $Test"
        }
    }

    Write-Host "`n=== 5. EXTRACTION ===" -ForegroundColor Cyan

    & $Python -E -s -B -u (Join-Path $Bench "client_rms_reference.py") `
        extract $Out `
        --source $Source `
        --window "$WindowStart" "$WindowStop" `
        --revision $Commit

    if ($LASTEXITCODE) {
        throw "Extraction failed. Preserve transcript."
    }

    Write-Host "`n=== 6. BUNDLE CHECKSUM VERIFICATION ===" -ForegroundColor Cyan

    foreach ($Entry in (Get-Content (Join-Path $Out "SHA256SUMS.txt"))) {

        if ($Entry -notmatch '^([a-fA-F0-9]{64})  (.+)$') {
            throw "Invalid checksum entry."
        }

        $Expected = $Matches[1]
        $File = $Matches[2]
        $ActualHash = (
            Get-FileHash -LiteralPath (Join-Path $Out $File) -Algorithm SHA256
        ).Hash

        if ($ActualHash -ne $Expected) {
            throw "Checksum mismatch: $File"
        }
    }

    Write-Host "[PASS] Bundle checksums" -ForegroundColor Green

    $Manifest = Get-Content -LiteralPath (Join-Path $Out "extract-manifest.json") -Raw |
        ConvertFrom-Json

    if ($Manifest.revision -ne $Commit) {
        throw "Bundle revision does not match the pinned commit."
    }

    Write-Host "[PASS] Bundle revision matches the pin" -ForegroundColor Green

    @($Manifest.histories) |
        Select-Object label, rounds_used |
        Format-Table -AutoSize

    if (@($Manifest.skipped).Count) {
        Write-Host "Skipped (not usable as clean runs):" -ForegroundColor Yellow
        @($Manifest.skipped) | Format-Table label, reason -AutoSize -Wrap
    }

    Write-Host "`n=== 7. PACKAGE FOR TRANSFER ===" -ForegroundColor Cyan

    Compress-Archive -Path (Join-Path $Out "*") -DestinationPath $Zip

    $ZipHash = (Get-FileHash -LiteralPath $Zip -Algorithm SHA256).Hash.ToLower()

    Set-Content -LiteralPath "$Zip.sha256" -Value "$ZipHash  $Name.zip" -Encoding ascii

    Write-Host "SHA-256: $ZipHash"

    Write-Host "`n=== 8. FINAL PRESERVATION CHECK ===" -ForegroundColor Cyan

    if ((Get-Fingerprint $Source) -ne $Before) {
        throw "Source folder changed during the run."
    }

    $Changes = git -C $Repo status --porcelain

    if ($LASTEXITCODE -or $Changes) {
        throw "Unexpected repository changes."
    }

    Write-Host "[PASS] Source folder unchanged" -ForegroundColor Green
    Write-Host "[PASS] Repository unchanged" -ForegroundColor Green

    Write-Host "`n============================================" -ForegroundColor Green
    Write-Host " SIGMA EXTRACT COMPLETED | $env:COMPUTERNAME"
    Write-Host " COPY THE ZIP AND ITS .sha256 TO THE COMBINING MACHINE"
    Write-Host "============================================" -ForegroundColor Green

    Write-Host "Bundle: $Zip"
    Write-Host "Checksum: $Zip.sha256"
    Write-Host "Transcript: $Log"
}
finally {
    Stop-Transcript
}
