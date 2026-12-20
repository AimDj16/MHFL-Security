[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Revision)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot\..\..").Path
$machine = $env:COMPUTERNAME
$map = @{
 'STU-CZC623738D'='PC02'
 'STU-CZC623738T'='PC04'
 'STU-CZC623737Z'='PC05'
 'STU-CZC623738R'='PC07'
}
$pc = $map[$machine]
if (!$pc) { throw "Unregistered workstation $machine" }
$actual = git -C $code rev-parse HEAD
if ($LASTEXITCODE -or $Revision -notmatch '^[a-f0-9]{40}$' -or $actual -ne $Revision) { throw 'Wrong image revision' }
$dirty = git -C $code status --porcelain
if ($LASTEXITCODE -or $dirty) { throw 'Use a fresh checkout' }
$transferPy = 'D:\Research\DataHub\.venv\Scripts\python.exe'
if ($pc -eq 'PC02') { $transferPy = Join-Path $HOME 'MHFL-Images192-venv\Scripts\python.exe' }
$transfer = Join-Path $PSScriptRoot 'rolex_transfer.py'
if ($pc -in @('PC02','PC04')) {
    & $transferPy -I -B $transfer export
    if ($LASTEXITCODE) { throw 'Archive export failed' }
    Write-Host 'Local export verified. Allow OneDrive to sync. No GPU work started.'
    exit 0
}
$origin = if ($pc -eq 'PC05') { 'PC04' } else { 'PC02' }
Write-Host "Auditing $origin on $pc"
& $transferPy -I -B $transfer import
if ($LASTEXITCODE) { throw 'Import failed. Check OneDrive sync.' }
$base = Join-Path $HOME 'MHFL-results'
New-Item -ItemType Directory -Path $base -Force | Out-Null
$out = Join-Path $base "RolexBN-v1-${origin}-on-${pc}"
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = "$out-$stamp.log"
$hub = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fed = '6e49f2cc529520fed37ecca4af634550af3148ca'
$root = 'D:\ResearchData\DataHub'
$py = 'D:\Research\DataHub\.venv\Scripts\python.exe'
if (!(Test-Path $py)) { throw 'Original image environment missing' }
$lock = $null
while (!$lock) {
    try {
        $lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'),'OpenOrCreate','ReadWrite','None')
    } catch {
        if (($_.Exception.GetBaseException().HResult -band 65535) -ne 32) { throw }
        Write-Host 'Waiting for the current image study to release the workstation.'
        Start-Sleep -Seconds 60
    }
}
$awake = $false
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "RolexBN $pc $machine $Revision" -ForegroundColor Cyan
    $workers = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'")
    $active = $workers | Where-Object {
        $_.CommandLine -match 'kd192|frozen_rolex|night192|image_e60|pc03_images|resnet_pilot|clean_matrix|e60[a-z]|experiments[\\/]benign'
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
    $deps = Join-Path $env:TEMP ("Images192-"+[guid]::NewGuid().ToString('N'))
    & $py -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE) { throw 'FedAggHub installation failed' }
    $env:PYTHONPATH=$deps
    & $py -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE) { throw 'Wrong library path' }
    & $py -B -m unittest -v test_rolex_transfer test_frozen_rolex test_night_gpu test_night192
    if ($LASTEXITCODE) { throw 'Audit tests failed' }
    & $py -B -u .\frozen_rolex.py --repo $repo --root $root --results $base
    if ($LASTEXITCODE) { throw 'Audit stopped. Preserve evidence and inspect the log.' }
    $hash = (Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath "$out.zip.sha256" -Raw).Trim()) { throw 'ZIP mismatch' }
    Import-Csv "$out\summary.csv" | Where-Object scope -eq 'primary' |
        Select-Object dataset,seed,mode,width,arm,mean_pct,sd_pp,mean_abs_bn_pp | Format-Table -AutoSize
    & $py -I -B $transfer return
    if ($LASTEXITCODE) { throw 'Local result verified. OneDrive return pending.' }
    Write-Host "PASS $pc $out.zip $hash" -ForegroundColor Green
} finally {
    if ($awake) { [void][ImageAwake]::SetThreadExecutionState(2147483648) }
    $lock.Dispose()
    Pop-Location
    if ($started) { Stop-Transcript }
    Write-Host "Log $log"
}
