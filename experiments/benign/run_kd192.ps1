[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Revision)
throw "RC-03B.1 is review only. Resume existing jobs only from their original revisions."
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot\..\..").Path
$machine = $env:COMPUTERNAME
$map = @{
 'STU-CZC623738S'='PC03'
 'STU-CZC623738T'='PC04'
}
$pc = $map[$machine]
if (!$pc) { throw "Unregistered workstation $machine" }
$actual = git -C $code rev-parse HEAD
if ($LASTEXITCODE -or $Revision -notmatch '^[a-f0-9]{40}$' -or $actual -ne $Revision) { throw 'Wrong image revision' }
$dirty = git -C $code status --porcelain
if ($LASTEXITCODE -or $dirty) { throw 'Use a fresh checkout' }
$base = Join-Path $HOME 'MHFL-results'
New-Item -ItemType Directory -Path $base -Force | Out-Null
$out = Join-Path $base "ImagesKD192-v1-$pc"
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = "$out-$stamp.log"
$hub = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fed = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$root = 'D:\ResearchData\DataHub'
$py = 'D:\Research\DataHub\.venv\Scripts\python.exe'
$lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'),'OpenOrCreate','ReadWrite','None')
$awake = $false
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "ImagesKD192 $pc $machine $Revision" -ForegroundColor Cyan
    $workers = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'")
    $active = $workers | Where-Object {
        $_.CommandLine -match 'kd192|night192|image_e60|pc03_images|resnet_pilot|clean_matrix|e60[a-z]|experiments[\\/]benign'
    }
    if ($active) {
        $active | Select-Object ProcessId,Name,CreationDate | Format-Table -AutoSize
        throw 'Another study process is active. Retry after completion.'
    }
    $workerIds = @($workers | ForEach-Object { [string]$_.ProcessId })
    & $py -B .\night_gpu.py @workerIds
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
    if (!(Test-Path $py)) { throw 'Missing qualified Python' }
    $deps = Join-Path $env:TEMP ("Images192-"+[guid]::NewGuid().ToString('N'))
    & $py -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE) { throw 'FedAggHub installation failed' }
    $env:PYTHONPATH=$deps
    & $py -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE) { throw 'Wrong library path' }
    & $py -B -m unittest -v test_kd192 test_night_gpu test_night192 test_image_e60b test_pc03 test_image_e60a test_resnet_pilot
    if ($LASTEXITCODE) { throw 'Regression failure' }
    Write-Host "Evidence $out. Repeat the same launcher to resume."
    & $py -B -u .\kd192.py --repo $repo --root $root --out $out
    if ($LASTEXITCODE) { throw 'Worker stopped. Preserve evidence and inspect the transcript.' }
    $hash = (Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath "$out.zip.sha256" -Raw).Trim()) { throw 'Final ZIP mismatch' }
    $copyRoot = 'D:\ResearchData\MHFL-Image-Backups'
    try {
        New-Item -Path $copyRoot -ItemType Directory -Force | Out-Null
        $dest = Join-Path $copyRoot ("ImagesKD192-v1-$pc-$hash.zip")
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
    Import-Csv "$out\summary.csv" | Where-Object scope -eq 'primary' | Format-Table -AutoSize
    Write-Host "PASS $pc $out.zip $hash" -ForegroundColor Green
} finally {
    if ($awake) { [void][ImageAwake]::SetThreadExecutionState(2147483648) }
    $lock.Dispose()
    Pop-Location
    if ($started) { Stop-Transcript }
    Write-Host "Log $log"
}
