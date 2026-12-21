param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("cifar10", "fashion-mnist")]
    [string]$Dataset,

    # CSV with columns: label,folder  (12 rows; folders already extracted from VERIFIED archives)
    [Parameter(Mandatory = $true)]
    [string]$RunsCsv,

    # Optional: folder of clean ZIP archives whose .sha256 sidecars are checked before anything else
    [string]$ArchiveRoot
)

$ErrorActionPreference = "Stop"

$Branch = "feature/unified-attacks"
$Base = "9317a05d582a4e28338b7b062195458d5f0462fe"
$Commit = "f3ddd8df4bfb688b8be8b48cc694f3f7ad428679"

# Clean rounds used for the reference. Round 0 is excluded. 1..96 matches the poisoning window.
$WindowStart = 1
$WindowStop = 96
$Multipliers = @("0.25", "0.5", "1.0")
$ExpectedRuns = 12

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"

$Repo = Join-Path $HOME "MHFL-SIGMA-$Stamp"
$Audit = Join-Path $HOME "MHFL-audits"
$Out = Join-Path $Audit "SIGMA-$Dataset-$Stamp"
$Log = Join-Path $Audit "SIGMA-$Dataset-$Stamp.log"

$Python = Join-Path $HOME `
    ".mhfl-envs\fa08c-cu130\Scripts\python.exe"

if (!(Test-Path -LiteralPath $Python)) {
    throw "Python environment unavailable."
}

if (!(Test-Path -LiteralPath $RunsCsv)) {
    throw "Missing input: $RunsCsv"
}

New-Item -ItemType Directory -Path $Audit -Force |
    Out-Null

if ((Test-Path $Repo) -or (Test-Path $Out)) {
    throw "Output collision. Preserve existing directories."
}

# Cheap fingerprint of every input file (path, size, write time). Not a content hash.
function Get-Fingerprint($Folders) {
    $Lines = foreach ($Folder in $Folders) {
        Get-ChildItem -LiteralPath $Folder -Recurse -File |
            Sort-Object FullName |
            ForEach-Object {
                "{0}|{1}|{2}" -f $_.FullName, $_.Length, $_.LastWriteTimeUtc.Ticks
            }
    }
    $Bytes = [Text.Encoding]::UTF8.GetBytes(($Lines -join "`n"))
    $Sha = [Security.Cryptography.SHA256]::Create()
    [BitConverter]::ToString($Sha.ComputeHash($Bytes)).Replace("-", "")
}

Start-Transcript -Path $Log -NoClobber

try {
    Write-Host "`n============================================" -ForegroundColor Cyan
    Write-Host " SIGMA CALIBRATION | $Dataset"
    Write-Host " CLEAN CLIENT-UPDATE RMS REFERENCE"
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

    Write-Host "`n=== 2. INPUT ARCHIVE CHECKSUMS ===" -ForegroundColor Cyan

    if ($ArchiveRoot) {
        $Zips = Get-ChildItem -LiteralPath $ArchiveRoot -Recurse -Filter *.zip

        if (!$Zips) {
            throw "No ZIP archives under ArchiveRoot."
        }

        foreach ($Zip in $Zips) {
            $Sidecar = @("$($Zip.FullName).sha256",
                         [IO.Path]::ChangeExtension($Zip.FullName, ".sha256")) |
                Where-Object { Test-Path -LiteralPath $_ } |
                Select-Object -First 1

            if (!$Sidecar) {
                throw "Missing .sha256 sidecar: $($Zip.Name)"
            }

            if ((Get-Content -LiteralPath $Sidecar -Raw) -notmatch '(?i)\b([a-f0-9]{64})\b') {
                throw "No SHA-256 in sidecar: $Sidecar"
            }

            $Expected = $Matches[1]
            $ActualHash = (Get-FileHash -LiteralPath $Zip.FullName -Algorithm SHA256).Hash

            if ($ActualHash -ne $Expected) {
                throw "Archive checksum mismatch: $($Zip.Name)"
            }

            Write-Host "[PASS] $($Zip.Name)" -ForegroundColor Green
        }
    }
    else {
        Write-Host "[SKIP] No ArchiveRoot supplied. Verify archives yourself before trusting this report." -ForegroundColor Yellow
    }

    Write-Host "`n=== 3. CLEAN RUN LIST ===" -ForegroundColor Cyan

    $Runs = @(Import-Csv -LiteralPath $RunsCsv)

    if ($Runs.Count -ne $ExpectedRuns) {
        throw "Expected $ExpectedRuns runs, found $($Runs.Count)."
    }

    if (($Runs.label | Select-Object -Unique).Count -ne $Runs.Count) {
        throw "Duplicate run labels."
    }

    foreach ($Run in $Runs) {
        if (!$Run.label -or $Run.label.Contains("=")) {
            throw "Invalid label: '$($Run.label)'"
        }

        if (!(Test-Path -LiteralPath (Join-Path $Run.folder "round-000.npz"))) {
            throw "No round-000.npz in $($Run.folder)"
        }

        if (!(Test-Path -LiteralPath (Join-Path $Run.folder ("round-{0:000}.npz" -f $WindowStop)))) {
            throw "Run '$($Run.label)' stops before round $WindowStop."
        }
    }

    $Runs | Format-Table label, folder -AutoSize

    $Folders = $Runs.folder
    $Before = Get-Fingerprint $Folders

    Write-Host "`n=== 4. PINNED CHECKOUT ===" -ForegroundColor Cyan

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

    $ActualBase = git -C $Repo rev-parse "HEAD~4"

    if ($LASTEXITCODE -or $ActualBase -ne $Base) {
        throw "RC-05A base mismatch."
    }

    Write-Host "[PASS] Calibration commit verified" -ForegroundColor Green
    Write-Host "[PASS] RC-05A base verified" -ForegroundColor Green

    git -C $Repo log --oneline "$Base..HEAD"

    $Changed = git -C $Repo diff --name-status --diff-filter=DMRTUXB $Base HEAD

    if ($LASTEXITCODE -or $Changed) {
        throw "Calibration commits modified or removed an existing file."
    }

    Write-Host "[PASS] Additions only" -ForegroundColor Green

    Write-Host "`n=== 5. SYNTHETIC TESTS ===" -ForegroundColor Cyan

    $Bench = Join-Path $Repo "experiments\benign"

    foreach ($Test in @("test_client_rms_reference.py", "test_unified_attacks.py")) {
        & $Python -E -s -B (Join-Path $Bench $Test)

        if ($LASTEXITCODE) {
            throw "Test failed: $Test"
        }
    }

    Write-Host "`n=== 6. CALIBRATION ===" -ForegroundColor Cyan

    $Arguments = @(
        "-E", "-s", "-B", "-u",
        (Join-Path $Bench "client_rms_reference.py"),
        $Out,
        "--dataset", $Dataset,
        "--window", "$WindowStart", "$WindowStop",
        "--expect-histories", "$ExpectedRuns"
    )

    foreach ($Run in $Runs) {
        $Arguments += "--history"
        $Arguments += "$($Run.label)=$($Run.folder)"
    }

    $Arguments += "--multipliers"
    $Arguments += $Multipliers

    & $Python @Arguments | Out-Null

    if ($LASTEXITCODE) {
        throw "Calibration failed. Preserve transcript."
    }

    Write-Host "`n=== 7. CANDIDATE REFERENCES AND SIGMA ===" -ForegroundColor Cyan

    $Cal = Get-Content -LiteralPath (Join-Path $Out "calibration.json") -Raw |
        ConvertFrom-Json

    if ($null -ne $Cal.rule_chosen -or $null -ne $Cal.multiplier_chosen) {
        throw "Unexpected rule or multiplier selection."
    }

    $Cal.references | Format-List

    Write-Host ("pooled / round-mean ratio: {0}" -f $Cal.ratio_pooled_over_round_mean)

    $Rows = foreach ($Rule in $Cal.sigma_candidates.PSObject.Properties) {
        foreach ($Mult in $Rule.Value.PSObject.Properties) {
            [pscustomobject]@{
                Rule       = $Rule.Name
                Multiplier = $Mult.Name
                Sigma      = $Mult.Value
            }
        }
    }

    $Rows | Format-Table -AutoSize

    Write-Host "`n=== 8. PER-RUN SUMMARY ===" -ForegroundColor Cyan

    Import-Csv (Join-Path $Out "histories.csv") |
        Select-Object label, rounds_used, missing_rounds, zero_rms_count,
            temporal_median_of_round_means, pooled_median |
        Format-Table -AutoSize

    Write-Host "`n=== 9. REPORT CHECKSUM VERIFICATION ===" -ForegroundColor Cyan

    foreach ($Entry in (Get-Content (Join-Path $Out "SHA256SUMS.txt"))) {

        if ($Entry -notmatch '^([a-fA-F0-9]{64})  (.+)$') {
            throw "Invalid checksum entry."
        }

        $Expected = $Matches[1]
        $Name = $Matches[2]
        $ActualHash = (
            Get-FileHash -LiteralPath (Join-Path $Out $Name) -Algorithm SHA256
        ).Hash

        if ($ActualHash -ne $Expected) {
            throw "Checksum mismatch: $Name"
        }

        Write-Host "[PASS] $Name" -ForegroundColor Green
    }

    Write-Host "`n=== 10. FINAL PRESERVATION CHECK ===" -ForegroundColor Cyan

    if ((Get-Fingerprint $Folders) -ne $Before) {
        throw "Input folders changed during the run."
    }

    $Changes = git -C $Repo status --porcelain

    if ($LASTEXITCODE -or $Changes) {
        throw "Unexpected repository changes."
    }

    Write-Host "[PASS] Input folders unchanged" -ForegroundColor Green
    Write-Host "[PASS] Repository unchanged" -ForegroundColor Green

    Write-Host "`n============================================" -ForegroundColor Green
    Write-Host " SIGMA CALIBRATION COMPLETED | $Dataset"
    Write-Host " NO RULE OR MULTIPLIER CHOSEN"
    Write-Host " REGISTER ONE BEFORE ANY ATTACKED RUN"
    Write-Host "============================================" -ForegroundColor Green

    Write-Host "Reports: $Out"
    Write-Host "Transcript: $Log"
}
finally {
    Stop-Transcript
}
