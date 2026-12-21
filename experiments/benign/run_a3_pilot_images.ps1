[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Revision,
    [Parameter(Mandatory=$true)][ValidateSet('cifar10','fashion-mnist')][string]$Dataset,
    [Parameter(Mandatory=$true)][ValidateSet(17,29)][int]$Seed,
    [Parameter(Mandatory=$true)][ValidateSet('clean','m0.25','m0.5','m1.0')][string]$Cell,
    [switch]$Preflight,
    [string]$Python,
    [string]$HubRoot,
    [string]$DataRoot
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
if (!$HubRoot) { $HubRoot = Join-Path $HOME 'MHFL-Images192-Hub-b21a091' }
if (!$Python) {
    $Python = if ($pc -eq 'PC02') { Join-Path $HOME 'MHFL-Images192-venv/Scripts/python.exe' }
              else { 'D:/Research/DataHub/.venv/Scripts/python.exe' }
}
if (!$DataRoot) {
    $DataRoot = if ($pc -eq 'PC02') { Join-Path $HOME 'MHFL-Images192-Data' }
                else { 'D:/ResearchData/DataHub' }
}
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python not found: $Python" }
if (!(Test-Path -LiteralPath $HubRoot -PathType Container)) { throw "DataHub checkout not found: $HubRoot" }
if (!(Test-Path -LiteralPath (Join-Path $DataRoot 'processed/cifar10') -PathType Container) -or
    !(Test-Path -LiteralPath (Join-Path $DataRoot 'processed/fashion-mnist') -PathType Container)) {
    throw "Qualified image data not found under: $DataRoot"
}
$hub = (& git -C $HubRoot rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $hub -ne 'b21a0917906e8bc97ca92642addfe00afa2fab49') {
    throw 'Wrong DataHub revision'
}
$base = Join-Path $HOME 'MHFL-results'
New-Item -Path $base -ItemType Directory -Force | Out-Null
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol'
if (!(Test-Path -LiteralPath $cloud -PathType Container) -or
    !(Get-Process OneDrive -ErrorAction SilentlyContinue)) {
    throw 'UWE OneDrive must be available and running before this wave starts'
}
$caseCell = if ($Cell -eq 'clean') { 'clean' } else { "A3-30-$Cell" }
$name = "$Dataset-$Seed-HOMO-FedAvg-w8-$caseCell"
$run = "A3-PILOT-IMG-$name"
$out = Join-Path $base $run
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = Join-Path $base "$run-$stamp.log"
$lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "A3 pilot (images) $name $pc $env:COMPUTERNAME $Revision" -ForegroundColor Cyan
    Write-Host "Data: $DataRoot; DataHub: $HubRoot; output: $out"
    $workers = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'")
    $active = $workers | Where-Object {
        $_.CommandLine -match 'a1_homo192|a3_pilot_images|night192|image_e60|pc03_images|resnet_pilot|clean_matrix'
    }
    if ($active) {
        $active | Select-Object ProcessId,Name,CreationDate | Format-Table -AutoSize
        throw 'Another image study is active on this computer'
    }
    $env:E58_HUB = $HubRoot
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONHASHSEED = '0'
    $fed = '6e49f2cc529520fed37ecca4af634550af3148ca'
    $deps = Join-Path $env:TEMP ("A1-Images-"+[guid]::NewGuid().ToString('N'))
    & $Python -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'Pinned FedAggHub installation failed' }
    $env:PYTHONPATH = $deps
    $env:A1_FED_PIN = $fed
    & $Python -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE -ne 0) { throw 'Wrong FedAggHub library path' }
    & $Python -B -c 'import torch,fedagghub; assert torch.cuda.device_count()==1; print(torch.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA or FedAggHub dependency check failed' }
    & $Python -B -m unittest -v test_image_attacks test_night192 test_a3_pilot_images
    if ($LASTEXITCODE -ne 0) { throw 'Pilot tests failed' }
    if ($Preflight) {
        & $Python -B -u a3_pilot_images.py --repo $HubRoot --root $DataRoot --out $out --dataset $Dataset --seed $Seed --cell $Cell --preflight
        if ($LASTEXITCODE -ne 0) { throw 'Preflight failed' }
        Write-Host 'Preflight passed. Nothing was trained or written.' -ForegroundColor Green
        return
    }
    & $Python -B -u a3_pilot_images.py --repo $HubRoot --root $DataRoot --out $out --dataset $Dataset --seed $Seed --cell $Cell
    if ($LASTEXITCODE -ne 0) { throw 'Pilot worker stopped; preserve the output and rerun to resume' }
    $zip = "$out.zip"
    $side = "$zip.sha256"
    $hash = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath $side -Raw).Trim()) { throw 'Pilot archive checksum mismatch' }
    $backupRoot = 'D:/ResearchData/MHFL-Image-Backups'
    New-Item -Path $backupRoot -ItemType Directory -Force | Out-Null
    $backup = Join-Path $backupRoot ("$run-$hash.zip")
    if (!(Test-Path -LiteralPath $backup)) {
        $partial = "$backup-$stamp.partial"
        [IO.File]::Copy($zip,$partial,$false)
        if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash -ne $hash) { throw 'Backup copy mismatch' }
        [IO.File]::Move($partial,$backup)
    }
    if ((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash -ne $hash) { throw 'Existing backup mismatch' }
    $cloudRoot = Join-Path $cloud "PhD/MHFL-Security/E6-Images/A3-Pilot-Images/$name"
    New-Item -Path $cloudRoot -ItemType Directory -Force | Out-Null
    $destination = Join-Path $cloudRoot ("$run.zip")
    if ((Test-Path -LiteralPath $destination) -and ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash)) {
        $destination = Join-Path $cloudRoot ("$run-$hash.zip")
    }
    if (!(Test-Path -LiteralPath $destination)) {
        $pending = Join-Path $cloudRoot ("$run-$stamp.partial")
        [IO.File]::Copy($zip,$pending,$false)
        if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive temporary copy mismatch' }
        [IO.File]::Move($pending,$destination)
    }
    if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive destination differs' }
    $cloudSide = "$destination.sha256"
    if (!(Test-Path -LiteralPath $cloudSide)) {
        [IO.File]::WriteAllText($cloudSide, "$hash`r`n")
    }
    if ((Get-Content -LiteralPath $cloudSide -Raw).Trim() -ne $hash) { throw 'OneDrive checksum differs' }
    Write-Host "PASS pilot archive, local backup, and OneDrive copy $name $hash" -ForegroundColor Green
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
