param([Parameter(Mandatory=$true)][ValidatePattern('^\d{8}-\d{6}-\d{3}$')][string]$LaunchStamp, [switch]$Resume)
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC6237384') { throw 'PC01 only' }
$env:PYTHONPATH=''
$env:PYTHONDONTWRITEBYTECODE='1'
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONHASHSEED='0'
$py='D:\Research\DataHub\.venv\Scripts\python.exe'
$root='D:\ResearchData\DataHub'
$results=Join-Path $HOME 'MHFL-results'
$hub='b21a0917906e8bc97ca92642addfe00afa2fab49'
$repo=$null
foreach ($d in @('D:\Research\DataHub-Images','D:\Research\DataHub')) {
    if (Test-Path "$d\scripts\image_adapter_v1.py") {
        $rev=git -C $d rev-parse HEAD
        if ($LASTEXITCODE -eq 0 -and $rev -eq $hub) {
            $dirty=git -C $d status --porcelain --untracked-files=no
            if ($LASTEXITCODE -eq 0 -and !$dirty) { $repo=$d; break }
        }
    }
}
if (!$repo) { throw 'Qualified DataHub checkout unavailable' }
$env:E58_HUB=$repo
$guard=[IO.File]::Open((Join-Path $results 'E60A-Images.queue.lock'),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
Push-Location $PSScriptRoot
try {
    nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv
    if ($LASTEXITCODE) {throw 'GPU unavailable'}
    # Same isolated dependencies as the successful PC01 E5.8 launch.
    $fedCommit='6e49f2cc529520fed37ecca4af634550af3148ca'
    $deps=Join-Path $env:TEMP ("MHFL-E60A-deps-"+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $deps -ErrorAction Stop | Out-Null
    Write-Host "Installing isolated dependencies in $deps"
    & $py -B -m pip install --no-deps --target $deps "git+https://github.com/AimDj16/FedAggHub.git@$fedCommit" "threadpoolctl==3.6.0"
    if ($LASTEXITCODE) {throw 'Isolated dependency installation failed before training'}
    $env:PYTHONPATH=$deps
    $probe=@'
from pathlib import Path
import sys
import fedagghub, threadpoolctl
root = Path(sys.argv[1]).resolve()
for module, expected in ((fedagghub, "0.1.0.dev8"), (threadpoolctl, "3.6.0")):
    if module.__version__ != expected or not Path(module.__file__).resolve().is_relative_to(root):
        raise RuntimeError(f"Unexpected dependency: {module.__file__}")
    print("PASS", module.__name__, expected, module.__file__)
import image_e60a
'@
    $probe | & $py -B - $deps
    if ($LASTEXITCODE) {throw 'E6.0-A dependency check failed before training'}
    & $py -B -m unittest test_image_e60a test_resnet_pilot -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    # E5.11 chooses its output timestamp only after E5.10 releases the GPU.
    $anchor=Join-Path $results "E511-Launcher-$LaunchStamp.log"
    if (!(Test-Path -LiteralPath $anchor)) {throw "Missing original transcript $anchor"}
    $origin=Join-Path $HOME "MHFL-E511-$LaunchStamp"
    $parent=git -C $origin rev-parse HEAD
    if ($LASTEXITCODE -or $parent -ne '8058d873f6563e366870d69d7358204512a1382e') {throw 'Wrong E5.11 checkout'}
    $runningScript=Join-Path $origin 'experiments\benign\run_e511_pc01.ps1'
    $stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $name="E60A-Images-$LaunchStamp"
    $out=Join-Path $results $name
    if (!$Resume -and ((Test-Path $out) -or (Test-Path "$out.zip"))) {throw 'E6 output exists. Use -Resume for this launch.'}
    if ($Resume -and !(Test-Path "$out\run.json")) {throw 'Missing run.json'}
    $source=$null
    if ($Resume) {
        $info=Get-Content -Raw -LiteralPath "$out\run.json" | ConvertFrom-Json
        $source=Join-Path $results $info.source_name
    }
    Write-Host "QUEUED E6.0-A | awaiting verified E5.11 from $LaunchStamp"
    $misses=0
    while ($true) {
        $launcher=Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
            Where-Object { $_.CommandLine -and $_.CommandLine.IndexOf($runningScript,[StringComparison]::OrdinalIgnoreCase) -ge 0 }
        $workers=Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
            Where-Object { $_.CommandLine -match 'image_capacity\.py' }
        if (!$source) {
            $runs=@(Get-ChildItem -LiteralPath $results -Directory -Filter 'E511-Capacity-*' |
                Where-Object { $_.Name -match '^E511-Capacity-\d{8}-\d{6}-\d{3}$' -and $_.Name -ge "E511-Capacity-$LaunchStamp" })
            if ($runs.Count -gt 1) {throw 'Ambiguous E5.11 run. No training started.'}
            if ($runs.Count -eq 1) {
                $source=$runs[0].FullName+'.zip'
                Write-Host "Bound to $source"
            }
        }
        if (!$workers -and !$launcher) {
            if ($source -and (Test-Path -LiteralPath $source) -and (Test-Path -LiteralPath "$source.sha256")) {
                $hash=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
                if ($hash -ne (Get-Content -LiteralPath "$source.sha256" -Raw).Trim()) {throw 'E5.11 digest conflict'}
                $prefix=[IO.Path]::GetFileNameWithoutExtension($source)
                $proof=Get-ChildItem -LiteralPath $results -File -Filter "$prefix-*.log" |
                    Select-String -SimpleMatch -Pattern "PASS $source " |
                    Where-Object { $_.Line.Trim().EndsWith($hash,[StringComparison]::OrdinalIgnoreCase) }
                if (!$proof) {throw 'Missing E5.11 PASS log for the verified ZIP'}
                break
            }
            $misses++
            if ($misses -ge 3) {throw 'E5.11 stopped without complete evidence. No E6 training started.'}
        } else { $misses=0 }
        Start-Sleep -Seconds 30
    }
    Write-Host "PASS E5.11 completion and sidecar $hash"
    $opts=@('--source',$source,'--out',$out,'--repo',$repo,'--root',$root)
    if ($Resume) { $opts+='--resume' }
    Write-Host "E6.0-A | PC01 | $out"
    Write-Host "Resume if interrupted: powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -LaunchStamp $LaunchStamp -Resume"
    & $py -B -u .\image_e60a.py @opts | Tee-Object -FilePath "$out-$stamp.log"
    if ($LASTEXITCODE -or !(Test-Path "$out.zip.sha256")) {throw 'Incomplete. Keep output for resume.'}
    Import-Csv "$out\baseline.csv" | Format-Table -AutoSize
    Import-Csv "$out\summary.csv" | Format-Table -AutoSize
    Get-FileHash -LiteralPath "$out.zip" | Format-List
} finally { $guard.Dispose(); Pop-Location }
