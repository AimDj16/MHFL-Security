[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Revision,
    [Parameter(Mandatory=$true)][ValidateSet('5g-nidd','ton-iot')][string]$Dataset,
    [Parameter(Mandatory=$true)][int]$Seed,
    [Parameter(Mandatory=$true)][ValidateSet('HOMO','HS','HM','HSM')][string]$Condition,
    [Parameter(Mandatory=$true)][ValidateSet('FedAvg','FedAvg-Medium','FedAvg-Small','HeteroFL','FedRolex','ClusterFedAvg','FedDF','DCFL-S4')][string]$Method,
    [Parameter(Mandatory=$true)][string]$Cell,
    [switch]$Preflight,
    [string]$Python,
    [string]$Root
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
$pc = $map[$env:COMPUTERNAME]
if (!$pc) { throw "Unregistered workstation: $env:COMPUTERNAME" }
$actual = (& git -C $code rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $Revision -notmatch '^[a-f0-9]{40}$' -or $actual -ne $Revision) {
    throw 'Wrong or unpinned MHFL-Security revision'
}
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Use a clean MHFL-Security checkout' }
if (!$Python) { $Python = 'D:/Research/DataHub/.venv/Scripts/python.exe' }
if (!$Root) { $Root = Join-Path $HOME 'MHFL-results' }
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python not found: $Python" }
if (!(Test-Path -LiteralPath $Root -PathType Container)) { throw "Input folder not found: $Root" }
$base = $Root
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol'
if (!$Preflight -and (!(Test-Path -LiteralPath $cloud -PathType Container) -or
    !(Get-Process OneDrive -ErrorAction SilentlyContinue))) {
    throw 'UWE OneDrive must be available and running before a run starts'
}
$name = "IDS-ATK-$Dataset-$Seed-$Condition-$Method-$Cell"
$out = Join-Path $base $name
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = Join-Path $base "$name-$stamp.log"
$archive = Join-Path $base 'E60HI-20261218-160613-747.zip'
$lock = [IO.File]::Open((Join-Path $base 'IDS-attacks.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "IDS attacked run $name $pc $env:COMPUTERNAME $Revision" -ForegroundColor Cyan
    Write-Host "Inputs: $Root; output: $out"
    $workers = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'")
    $active = $workers | Where-Object {
        $_.CommandLine -match 'ids_grid|a1_homo192|a3_pilot_images|night192|image_e60|ids_attacked|e60hi|clean_matrix|ids_matrix|tier_matrix'
    }
    if ($active) {
        $active | Select-Object ProcessId,Name,CreationDate | Format-Table -AutoSize
        throw 'Another study job is active on this computer'
    }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONHASHSEED = '0'
    $fed = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
    $deps = Join-Path $env:TEMP ("IDS-ATK-"+[guid]::NewGuid().ToString('N'))
    & $Python -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'Pinned FedAggHub installation failed' }
    $env:PYTHONPATH = $deps
    & $Python -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE -ne 0) { throw 'Wrong FedAggHub library path' }
    & $Python -B -c 'import torch,numpy,fedagghub,sys; assert torch.cuda.device_count()==1; print(sys.version.split()[0],numpy.__version__,torch.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA or FedAggHub dependency check failed' }
    & $Python -B -m unittest -v test_unified_attacks test_ids_attacked test_ids_tier_attacked
    if ($LASTEXITCODE -ne 0) { throw 'Worker tests failed' }
    $common = @('--root',$Root,'--out',$out,'--dataset',$Dataset,'--seed',$Seed,'--condition',$Condition,'--method',$Method,'--cell',$Cell)
    if (Test-Path -LiteralPath $archive -PathType Leaf) { $common += @('--archive',$archive) }
    if ($Preflight) {
        & $Python -B -u ids_attacked.py @common --preflight
        if ($LASTEXITCODE -ne 0) { throw 'Preflight failed' }
        Write-Host 'Preflight passed. Nothing was trained or written.' -ForegroundColor Green
        return
    }
    & $Python -B -u ids_attacked.py @common
    if ($LASTEXITCODE -ne 0) { throw 'Worker stopped; preserve the output and rerun to resume' }
    $zip = "$out.zip"
    $side = "$zip.sha256"
    $hash = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath $side -Raw).Trim()) { throw 'Archive checksum mismatch' }
    $backupRoot = 'D:/ResearchData/MHFL-IDS-Backups'
    New-Item -Path $backupRoot -ItemType Directory -Force | Out-Null
    $backup = Join-Path $backupRoot ("$name-$hash.zip")
    if (!(Test-Path -LiteralPath $backup)) {
        $partial = "$backup-$stamp.partial"
        [IO.File]::Copy($zip,$partial,$false)
        if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $hash) { throw 'Backup copy mismatch' }
        [IO.File]::Move($partial,$backup)
    }
    if ((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash -ne $hash) { throw 'Existing backup mismatch' }
    $cloudRoot = Join-Path $cloud "PhD/MHFL-Security/E6-IDS/Attacked-v1/$Dataset-$Seed"
    New-Item -Path $cloudRoot -ItemType Directory -Force | Out-Null
    $destination = Join-Path $cloudRoot "$name.zip"
    if ((Test-Path -LiteralPath $destination) -and ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash)) {
        $destination = Join-Path $cloudRoot "$name-$hash.zip"
    }
    if (!(Test-Path -LiteralPath $destination)) {
        $pending = Join-Path $cloudRoot "$name-$stamp.partial"
        [IO.File]::Copy($zip,$pending,$false)
        if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive temporary copy mismatch' }
        [IO.File]::Move($pending,$destination)
    }
    if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive destination differs' }
    $cloudSide = "$destination.sha256"
    if (!(Test-Path -LiteralPath $cloudSide)) { [IO.File]::WriteAllText($cloudSide, "$hash`r`n") }
    if ((Get-Content -LiteralPath $cloudSide -Raw).Trim() -ne $hash) { throw 'OneDrive checksum differs' }
    Write-Host "PASS archive, local backup and OneDrive copy $name $hash" -ForegroundColor Green
    Write-Host "Archive: $zip"
    Write-Host "Backup: $backup"
    Write-Host "OneDrive: $destination"
    Write-Host 'Wait for OneDrive synchronisation to complete.'
} finally {
    Pop-Location
    $lock.Dispose()
    if ($started) { Stop-Transcript }
    Write-Host "Transcript: $log"
}
