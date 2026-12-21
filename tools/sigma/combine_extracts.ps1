param(
    # Bundles from the machines: extract folders or the .zip files that extract_local.ps1 produced.
    # A .zip must sit next to its .sha256 file, which is checked before anything is opened.
    [Parameter(Mandatory = $true)]
    [string[]]$Extracts,

    [Parameter(Mandatory = $true)]
    [ValidateSet("cifar10", "fashion-mnist")]
    [string]$Dataset,

    # Regular expression a history label must match, for example "cifar10". There is no default.
    # Use -List first to see the labels.
    [string]$Include,

    # Print the available histories and stop.
    [switch]$List,

    [int]$ExpectedRuns = 12
)

$ErrorActionPreference = "Stop"

$Branch = "feature/unified-attacks"
$Base = "9317a05d582a4e28338b7b062195458d5f0462fe"
$Commit = "74ba98ef6a89b789ffbe16f006b87a0769c3cb22"

$WindowStart = 1
$WindowStop = 96
$Multipliers = @("0.25", "0.5", "1.0")

$Stamp = Get-Date -Format "yyyyMMdd-HHmmss-fff"

$Repo = Join-Path $HOME "MHFL-SIGMA-$Stamp"
$Audit = Join-Path $HOME "MHFL-audits"
$Work = Join-Path $Audit "SIGMA-INPUT-$Stamp"
$Out = Join-Path $Audit "SIGMA-$Dataset-$Stamp"
$Log = Join-Path $Audit "SIGMA-COMBINE-$Dataset-$Stamp.log"

$Python = Join-Path $HOME `
    ".mhfl-envs\fa08c-cu130\Scripts\python.exe"

if (!(Test-Path -LiteralPath $Python)) {
    throw "Python environment unavailable."
}

if (!$List -and !$Include) {
    throw "Give -Include (a regular expression), or use -List to see the labels."
}

foreach ($Item in $Extracts) {
    if (!(Test-Path -LiteralPath $Item)) {
        throw "Missing input: $Item"
    }
}

New-Item -ItemType Directory -Path $Audit -Force |
    Out-Null

if ((Test-Path $Repo) -or (Test-Path $Work) -or (Test-Path $Out)) {
    throw "Output collision. Preserve existing directories."
}

function Test-ChecksumFile($Path, $Expected) {
    $ActualHash = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash

    if ($ActualHash -ne $Expected) {
        throw "Checksum mismatch: $Path"
    }
}

Start-Transcript -Path $Log -NoClobber

try {
    Write-Host "`n============================================" -ForegroundColor Cyan
    Write-Host " SIGMA COMBINE | $Dataset"
    Write-Host " MERGE MACHINE BUNDLES | READ-ONLY"
    Write-Host " NO TRAINING | NO RULE CHOSEN"
    Write-Host "============================================" -ForegroundColor Cyan

    Get-Date

    Write-Host "`n=== 1. ENVIRONMENT ===" -ForegroundColor Cyan

    Write-Host "Computer: $env:COMPUTERNAME"

    & $Python -E -s -B -c "import sys, numpy; print(sys.version); print('numpy', numpy.__version__)"

    if ($LASTEXITCODE) {
        throw "Python or NumPy verification failed."
    }

    git --version

    Write-Host "`n=== 2. INPUT BUNDLES ===" -ForegroundColor Cyan

    $Bundles = @()

    foreach ($Item in $Extracts) {
        $Full = (Resolve-Path -LiteralPath $Item).Path

        if (Test-Path -LiteralPath $Full -PathType Container) {
            $Bundles += $Full
            Write-Host "[FOLDER] $Full"
            continue
        }

        if ($Full -notlike "*.zip") {
            throw "Not a folder or a .zip: $Full"
        }

        $Sidecar = "$Full.sha256"

        if (!(Test-Path -LiteralPath $Sidecar)) {
            throw "Missing .sha256 sidecar: $Full"
        }

        if ((Get-Content -LiteralPath $Sidecar -Raw) -notmatch '(?i)\b([a-f0-9]{64})\b') {
            throw "No SHA-256 in sidecar: $Sidecar"
        }

        Test-ChecksumFile $Full $Matches[1]

        $Target = Join-Path $Work ([IO.Path]::GetFileNameWithoutExtension($Full))

        if (Test-Path $Target) {
            throw "Two bundles share the name $([IO.Path]::GetFileName($Full))."
        }

        Expand-Archive -LiteralPath $Full -DestinationPath $Target

        $Bundles += $Target
        Write-Host "[PASS] $([IO.Path]::GetFileName($Full))" -ForegroundColor Green
    }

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

    $Changed = git -C $Repo diff --name-status --diff-filter=DMRTUXB $Base HEAD

    if ($LASTEXITCODE -or $Changed) {
        throw "Calibration commits modified or removed an existing file."
    }

    Write-Host "[PASS] Calibration commit verified" -ForegroundColor Green
    Write-Host "[PASS] Additions only" -ForegroundColor Green

    $Bench = Join-Path $Repo "experiments\benign"
    $Tool = Join-Path $Bench "client_rms_reference.py"

    if ($List) {
        Write-Host "`n=== AVAILABLE HISTORIES (host | label | rounds) ===" -ForegroundColor Cyan

        & $Python -E -s -B -u $Tool combine --extracts @Bundles --list

        if ($LASTEXITCODE) {
            throw "Listing failed."
        }

        Write-Host "`nNothing was calculated. Run again with -Include to choose the histories." -ForegroundColor Yellow
        return
    }

    Write-Host "`n=== 4. SYNTHETIC TESTS ===" -ForegroundColor Cyan

    foreach ($Test in @("test_client_rms_reference.py", "test_unified_attacks.py")) {
        & $Python -E -s -B (Join-Path $Bench $Test)

        if ($LASTEXITCODE) {
            throw "Test failed: $Test"
        }
    }

    Write-Host "`n=== 5. CALIBRATION ===" -ForegroundColor Cyan

    $Arguments = @(
        "-E", "-s", "-B", "-u",
        $Tool,
        "combine", $Out,
        "--dataset", $Dataset,
        "--include", $Include,
        "--expect-histories", "$ExpectedRuns",
        "--revision", $Commit,
        "--extracts"
    )

    $Arguments += $Bundles
    $Arguments += "--multipliers"
    $Arguments += $Multipliers

    & $Python @Arguments | Out-Null

    if ($LASTEXITCODE) {
        throw "Calibration failed. Preserve transcript."
    }

    Write-Host "`n=== 6. CANDIDATE REFERENCES AND SIGMA ===" -ForegroundColor Cyan

    $Cal = Get-Content -LiteralPath (Join-Path $Out "calibration.json") -Raw |
        ConvertFrom-Json

    if ($null -ne $Cal.rule_chosen -or $null -ne $Cal.multiplier_chosen) {
        throw "Unexpected rule or multiplier selection."
    }

    if ($Cal.revision -ne $Commit) {
        throw "Report revision does not match the pinned commit."
    }

    if (($Cal.window[0] -ne $WindowStart) -or ($Cal.window[1] -ne $WindowStop)) {
        throw "Bundles were extracted with a different window."
    }

    foreach ($Bundle in $Cal.selection.bundles) {
        if ($Bundle.revision -ne $Commit) {
            throw "A bundle from $($Bundle.host) was extracted with a different code revision."
        }
    }

    Write-Host "[PASS] Revision and window match the pin" -ForegroundColor Green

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

    Write-Host "`n=== 7. PER-RUN SUMMARY ===" -ForegroundColor Cyan

    Import-Csv (Join-Path $Out "histories.csv") |
        Select-Object label, rounds_used, missing_rounds, zero_rms_count,
            temporal_median_of_round_means, pooled_median |
        Format-Table -AutoSize

    Write-Host "`n=== 8. REPORT CHECKSUM VERIFICATION ===" -ForegroundColor Cyan

    foreach ($Entry in (Get-Content (Join-Path $Out "SHA256SUMS.txt"))) {

        if ($Entry -notmatch '^([a-fA-F0-9]{64})  (.+)$') {
            throw "Invalid checksum entry."
        }

        $Expected = $Matches[1]
        $File = $Matches[2]

        Test-ChecksumFile (Join-Path $Out $File) $Expected

        Write-Host "[PASS] $File" -ForegroundColor Green
    }

    $Changes = git -C $Repo status --porcelain

    if ($LASTEXITCODE -or $Changes) {
        throw "Unexpected repository changes."
    }

    Write-Host "[PASS] Repository unchanged" -ForegroundColor Green

    Write-Host "`n============================================" -ForegroundColor Green
    Write-Host " SIGMA COMBINE COMPLETED | $Dataset"
    Write-Host " NO RULE OR MULTIPLIER CHOSEN"
    Write-Host " REGISTER ONE BEFORE ANY ATTACKED RUN"
    Write-Host "============================================" -ForegroundColor Green

    Write-Host "Reports: $Out"
    Write-Host "Transcript: $Log"
}
finally {
    Stop-Transcript
}
