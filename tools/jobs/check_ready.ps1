[CmdletBinding()]
param(
    [string]$Python,
    [switch]$Fix
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
$reg = Get-Content -LiteralPath (Join-Path $code 'configs/studies/ids/IDS-ATTACKS-v1.json') -Raw | ConvertFrom-Json
$problems = New-Object System.Collections.Generic.List[string]
Write-Host "Computer: $env:COMPUTERNAME"
$candidates = @($Python, 'D:/Research/DataHub/.venv/Scripts/python.exe', (Join-Path $HOME 'MHFL-venv/Scripts/python.exe')) | Where-Object { $_ }
$found = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (!$found) {
    $onPath = Get-Command python -ErrorAction SilentlyContinue
    if ($onPath) { $found = $onPath.Source }
}
if (!$found) {
    $problems.Add('No Python found. Pass -Python with the path of the interpreter that has torch and CUDA.')
} else {
    Write-Host "Python: $found"
    & $found -B -E -s -c "import sys; print('python', sys.version.split()[0])"
    $probe = "import numpy, torch; print('numpy', numpy.__version__, 'torch', torch.__version__, 'cuda devices', torch.cuda.device_count(), torch.cuda.get_device_name(0) if torch.cuda.device_count() else 'none')"
    & $found -B -E -s -c $probe
    if ($LASTEXITCODE -ne 0) { $problems.Add("This Python cannot import numpy and torch: $found") }
}
$base = Join-Path $HOME 'MHFL-results'
if (!(Test-Path -LiteralPath $base -PathType Container)) {
    if ($Fix) { New-Item -Path $base -ItemType Directory -Force | Out-Null } else { $problems.Add("Folder missing: $base (use -Fix)") }
}
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol/PhD/MHFL-Security'
$oneDrive = [bool](Get-Process OneDrive -ErrorAction SilentlyContinue)
if (!(Test-Path -LiteralPath $cloud -PathType Container) -or !$oneDrive) { $problems.Add('UWE OneDrive is not available and running') }
if (!(Test-Path -LiteralPath 'D:/' -PathType Container)) { $problems.Add('No D: drive for the local backup') }
$wanted = @{}
foreach ($p in $reg.inputs.PSObject.Properties) { $wanted[$p.Name] = $p.Value }
foreach ($name in $wanted.Keys) {
    $here = Join-Path $base $name
    if (!(Test-Path -LiteralPath $here -PathType Leaf)) {
        $source = $null
        if (Test-Path -LiteralPath $cloud -PathType Container) {
            $source = Get-ChildItem -LiteralPath $cloud -Recurse -File -Filter $name -ErrorAction SilentlyContinue | Select-Object -First 1
        }
        if ($source -and $Fix) {
            $partial = "$here.partial"
            Copy-Item -LiteralPath $source.FullName -Destination $partial -Force
            if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $wanted[$name].ToUpper()) {
                Remove-Item -LiteralPath $partial -Force
                $problems.Add("Copied $name from OneDrive but its checksum is wrong")
                continue
            }
            Move-Item -LiteralPath $partial -Destination $here
            Write-Host "COPIED $name from $($source.FullName)"
        } elseif ($source) {
            $problems.Add("Missing $name here; it is in OneDrive at $($source.FullName). Run again with -Fix to copy it")
            continue
        } else {
            $problems.Add("Missing $name and not found in OneDrive. Copy it into $base")
            continue
        }
    }
    if ((Get-FileHash -LiteralPath $here -Algorithm SHA256).Hash -ne $wanted[$name].ToUpper()) {
        $problems.Add("Checksum differs for $name")
    } else {
        Write-Host "OK input $name"
    }
}
$archive = 'E60HI-20261218-160613-747.zip'
$archiveHere = Join-Path $base $archive
if (!(Test-Path -LiteralPath $archiveHere -PathType Leaf)) {
    $source = $null
    if (Test-Path -LiteralPath $cloud -PathType Container) {
        $source = Get-ChildItem -LiteralPath $cloud -Recurse -File -Filter $archive -ErrorAction SilentlyContinue | Select-Object -First 1
    }
    if ($source -and $Fix) {
        $partial = "$archiveHere.partial"
        Copy-Item -LiteralPath $source.FullName -Destination $partial -Force
        Move-Item -LiteralPath $partial -Destination $archiveHere
        Write-Host "COPIED $archive from $($source.FullName)"
    } elseif ($source) {
        Write-Host "NOTE $archive is in OneDrive; use -Fix to copy it (needed only to compare clean runs with the archive)"
    } else {
        Write-Host "NOTE $archive not found; archive comparison will be skipped here"
    }
} else {
    Write-Host "OK archive $archive"
}
if ($problems.Count) {
    Write-Host ''
    Write-Host "NOT READY: $env:COMPUTERNAME" -ForegroundColor Red
    foreach ($p in $problems) { Write-Host "  - $p" -ForegroundColor Red }
    exit 1
}
Write-Host ''
Write-Host "READY: $env:COMPUTERNAME" -ForegroundColor Green
