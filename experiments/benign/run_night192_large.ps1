[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Revision)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot\..\..").Path
$machine = $env:COMPUTERNAME
$map = @{
 'STU-CZC6237384'='PC01'
 'STU-CZC623738D'='PC02'
 'STU-CZC623738S'='PC03'
 'STU-CZC623738T'='PC04'
 'STU-CZC623737Z'='PC05'
 'STU-CZC6237388'='PC06'
 'STU-CZC623738R'='PC07'
 'STU-CZC623738L'='PC08'
}
$pc = $map[$machine]
if (!$pc) { throw "Unregistered workstation $machine" }
if ($pc -notin @('PC05','PC06')) { throw 'The Large reference job is registered for PC05 (HOMO) and PC06 (HS) only.' }
$actual = git -C $code rev-parse HEAD
if ($LASTEXITCODE -or $Revision -notmatch '^[a-f0-9]{40}$' -or $actual -ne $Revision) { throw 'Wrong image revision' }
$dirty = git -C $code status --porcelain
if ($LASTEXITCODE -or $dirty) { throw 'Use a fresh checkout' }
$base = Join-Path $HOME 'MHFL-results'
New-Item -ItemType Directory -Path $base -Force | Out-Null
$outRoot = Join-Path $base 'Images192-LargeRMS-v1'
New-Item -ItemType Directory -Path $outRoot -Force | Out-Null
$out = Join-Path $outRoot "Images192-v1-$pc"
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = "$out-$stamp.log"
$hub = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fed = '6e49f2cc529520fed37ecca4af634550af3148ca'
$root = 'D:\ResearchData\DataHub'
$py = 'D:\Research\DataHub\.venv\Scripts\python.exe'
$lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'),'OpenOrCreate','ReadWrite','None')
$awake = $false
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "Images192 LARGE reference with per-client update records | $pc $machine $Revision" -ForegroundColor Cyan
    $workers = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'")
    $active = $workers | Where-Object {
        $_.CommandLine -match 'night192|image_e60|pc03_images|resnet_pilot|clean_matrix|e60[a-z]|experiments[\\/]benign'
    }
    if ($active) {
        $active | Select-Object ProcessId,Name,CreationDate | Format-Table -AutoSize
        throw 'Another study process is active. Retry after completion.'
    }
    $workerIds = @($workers | ForEach-Object { [string]$_.ProcessId })
    if ($pc -eq 'PC02') {
        & py -3.14 -B .\night_gpu.py @workerIds
    } else {
        & $py -B .\night_gpu.py @workerIds
    }
    $gpuExit = $LASTEXITCODE
    if ($gpuExit -eq 3) { throw 'GPU process listed above requires review. Nothing was stopped.' }
    if ($gpuExit -ne 0) { throw "GPU status check failed (exit $gpuExit). See diagnostic output above." }
    nvidia-smi --query-gpu=name,driver_version,utilization.gpu,memory.used,temperature.gpu --format=csv
    if ($LASTEXITCODE) { throw 'GPU missing' }
    try {
        Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
public static class ImageAwake {
    [DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);
}
'@
        $awake = [ImageAwake]::SetThreadExecutionState(2147483649) -ne 0
    } catch { Write-Warning $_.Exception.Message }
    if (!$awake) { Write-Warning 'Unable to request awake mode. Check local power settings.' }
    $env:PYTHONPATH=''
    $env:PYTHONDONTWRITEBYTECODE='1'
    $env:CUDA_VISIBLE_DEVICES='0'
    $env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
    $env:OMP_NUM_THREADS='1'
    $env:MKL_NUM_THREADS='1'
    $env:OPENBLAS_NUM_THREADS='1'
    $env:PYTHONHASHSEED='0'
    $env:PIP_DISABLE_PIP_VERSION_CHECK='1'
    $env:PC01_E58=''
    $repo = Join-Path $HOME 'MHFL-Images192-Hub-b21a091'
    if (!(Test-Path $repo)) {
        $tmpRepo = "$repo-$stamp"
        git clone --no-checkout https://github.com/AimDj16/AI-Security-DataHub.git $tmpRepo
        if ($LASTEXITCODE) { throw 'DataHub clone failed' }
        git -C $tmpRepo checkout --detach $hub
        if ($LASTEXITCODE) { throw 'DataHub revision unavailable' }
        Move-Item -LiteralPath $tmpRepo -Destination $repo
    }
    $rev = git -C $repo rev-parse HEAD
    if ($LASTEXITCODE -or $rev -ne $hub) { throw 'DataHub mismatch' }
    $changes = git -C $repo status --porcelain
    if ($LASTEXITCODE -or $changes) { throw 'Dirty image adapter checkout' }
    $env:E58_HUB=$repo
    if ($pc -eq 'PC02') {
        $venv = Join-Path $HOME 'MHFL-Images192-venv'
        $py = Join-Path $venv 'Scripts\python.exe'
        if (!(Test-Path $py)) {
            py -3.14 -m venv $venv
            if ($LASTEXITCODE) { throw 'PC02 image environment failed' }
        }
        & $py -B -m pip install numpy==2.4.6
        if ($LASTEXITCODE) { throw 'PC02 NumPy installation failed' }
        & $py -B -m pip install --timeout 120 torch==2.11.0+cu128 --index-url https://download.pytorch.org/whl/cu128
        if ($LASTEXITCODE) { throw 'PC02 Torch installation failed' }
        $root = Join-Path $HOME 'MHFL-Images192-Data'
        New-Item -Path $root -ItemType Directory -Force | Out-Null
        $bundle = Join-Path $HOME 'OneDrive - UWE Bristol\MHFL-Transfer\MHFL-Images-b21a091-v1.zip'
        $transfer = '28ea058f63b38eeec4f23b6da2e375a66ea7e252'
        git -C $code fetch origin $transfer
        if ($LASTEXITCODE) { throw 'Pinned development transfer unavailable' }
        $stage = Join-Path $HOME "MHFL-Images192-Transfer-$stamp"
        git -C $code worktree add --detach $stage $transfer
        if ($LASTEXITCODE) { throw 'Transfer checkout failed' }
        $importer = Join-Path $stage 'experiments\benign'
        & $py -B -c 'import sys,pathlib; sys.path.insert(0,sys.argv[1]); import pc03_transfer as t; t.install(pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))' $importer $root $bundle
        if ($LASTEXITCODE) { throw 'PC02 image import failed' }
        Write-Host 'PC02 import completed using the original PC03 transfer helper'
    }
    if (!(Test-Path $py)) { throw 'Missing qualified Python' }
    $deps = Join-Path $env:TEMP ("Images192-"+[guid]::NewGuid().ToString('N'))
    & $py -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE) { throw 'FedAggHub installation failed' }
    $env:PYTHONPATH=$deps
    & $py -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE) { throw 'Wrong library path' }
    & $py -B -m unittest -v test_night_gpu test_night192 test_night192_large test_image_e60b test_pc03 test_image_e60a test_resnet_pilot
    if ($LASTEXITCODE) { throw 'Regression failure' }
    Write-Host "Evidence $out. Repeat the same launcher to resume."
    & $py -B -u .\night192_large.py --repo $repo --root $root --out $out
    if ($LASTEXITCODE) { throw 'Worker stopped. Preserve evidence and inspect the transcript.' }
    $hash = (Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath "$out.zip.sha256" -Raw).Trim()) { throw 'Final ZIP mismatch' }
    $copyRoot = 'D:\ResearchData\MHFL-Image-Backups'
    try {
        New-Item -Path $copyRoot -ItemType Directory -Force | Out-Null
        $dest = Join-Path $copyRoot ("Images192-LargeRMS-v1-$pc-$hash.zip")
        if (!(Test-Path -LiteralPath $dest)) {
            $pending = "$dest-$stamp.partial"
            [IO.File]::Copy("$out.zip",$pending,$false)
            if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne $hash) { throw 'Backup mismatch' }
            [IO.File]::Move($pending,$dest)
        }
        if ((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash -ne $hash) { throw 'Existing backup differs' }
        Write-Host "Verified local backup $dest"
    } catch {
        throw "Primary verified. Backup pending. Preserve both locations and rerun after resolving: $($_.Exception.Message)"
    }
    # Cloud copy for analysis. Never overwrites. OneDrive upload is separate: confirm the sync tick.
    $cloudRoot = Join-Path $HOME 'OneDrive - UWE Bristol\PhD\MHFL-Security\E6-Images\Clean-Large-RMS-192'
    $cloud = Join-Path $cloudRoot $pc
    if (!(Test-Path -LiteralPath (Join-Path $HOME 'OneDrive - UWE Bristol'))) {
        throw "Primary and local backup verified. OneDrive folder missing. Copy $out.zip and $out.zip.sha256 to the cloud by hand."
    }
    New-Item -Path $cloud -ItemType Directory -Force | Out-Null
    foreach ($item in @("$out.zip","$out.zip.sha256")) {
        $target = Join-Path $cloud (Split-Path $item -Leaf)
        if (Test-Path -LiteralPath $target) {
            if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $item -Algorithm SHA256).Hash) {
                throw "A different file already exists in the cloud folder: $target"
            }
        } else {
            $pending = "$target-$stamp.partial"
            [IO.File]::Copy($item,$pending,$false)
            if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $item -Algorithm SHA256).Hash) {
                throw "Cloud copy mismatch: $item"
            }
            [IO.File]::Move($pending,$target)
        }
    }
    Write-Host "Verified cloud copy $cloud. Check that OneDrive shows the green tick before relying on it." -ForegroundColor Green
    Import-Csv "$out\summary.csv" | Where-Object scope -eq 'primary' | Format-Table -AutoSize
    Write-Host "PASS $pc $out.zip $hash" -ForegroundColor Green
} finally {
    if ($awake) { [void][ImageAwake]::SetThreadExecutionState(2147483648) }
    $lock.Dispose()
    Pop-Location
    if ($started) { Stop-Transcript }
    Write-Host "Log $log"
}
