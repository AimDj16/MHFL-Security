param([switch]$Resume)
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738S') { throw 'PC03 only' }
$busy=Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match '(pc03_images|image_e60a|image_e60b)\.py' }
if ($busy) {throw 'PC03 image training is active. Stop only the duplicate E6.0-A in its original window before launching HS.'}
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
New-Item -Path $results -ItemType Directory -Force | Out-Null
$handoff=Join-Path $root "reports\image-classification\research_qualification\idqp-05ab-v1\$hub\handoff.json"
if (!(Test-Path -LiteralPath $handoff)) {throw "PC03 needs the qualified image handoff at $handoff"}
if ((Get-FileHash -LiteralPath $handoff).Hash -ne '663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90') {throw 'Image handoff mismatch'}
$repo=$null
$candidates=@('D:\Research\DataHub-Images','D:\Research\DataHub')
$candidates+=@(Get-ChildItem -LiteralPath $HOME -Directory -Filter 'MHFL-PC03-Hub-*' | ForEach-Object { $_.FullName })
foreach ($d in $candidates) {
    if (Test-Path "$d\scripts\image_adapter_v1.py") {
        $rev=git -C $d rev-parse HEAD
        if ($LASTEXITCODE -eq 0 -and $rev -eq $hub) {
            $dirty=git -C $d status --porcelain --untracked-files=no
            if ($LASTEXITCODE -eq 0 -and !$dirty) { $repo=$d; break }
        }
    }
}
if (!$repo) {
    $repo=Join-Path $HOME ("MHFL-PC03-Hub-"+[guid]::NewGuid().ToString('N'))
    git clone --no-checkout https://github.com/AimDj16/AI-Security-DataHub.git $repo
    if ($LASTEXITCODE) {throw 'Isolated DataHub checkout failed'}
    git -C $repo checkout --detach $hub
    if ($LASTEXITCODE) {throw 'Pinned DataHub commit unavailable'}
}
$env:E58_HUB=$repo
$guard=[IO.File]::Open((Join-Path $results 'E60A-Images.queue.lock'),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
Push-Location $PSScriptRoot
try {
    nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv
    if ($LASTEXITCODE) {throw 'GPU unavailable'}
    # Same isolated dependencies as the successful PC01 E5.8 launch.
    $fedCommit='6e49f2cc529520fed37ecca4af634550af3148ca'
    $deps=Join-Path $env:TEMP ("MHFL-E60B-deps-"+[guid]::NewGuid().ToString('N'))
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
import image_e60b
'@
    $probe | & $py -B - $deps
    if ($LASTEXITCODE) {throw 'E6.0-B dependency check failed before training'}
    & $py -B -m unittest test_image_e60b test_pc03 test_image_e60a test_resnet_pilot -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    $out=Join-Path $results 'E60B-Images-HS-PC03-6001'
    if (!$Resume -and ((Test-Path $out) -or (Test-Path "$out.zip"))) {throw 'Existing E6.0-B output. Use -Resume for an interrupted run.'}
    if ($Resume -and !(Test-Path "$out\run.json")) {throw 'No E6.0-B run.json to resume'}
    $opts=@('--out',$out,'--repo',$repo,'--root',$root)
    if ($Resume) { $opts+='--resume' }
    Write-Host "Output $out"
    Write-Host "Resume after interruption: powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Resume"
    $stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    & $py -B -u .\image_e60b.py @opts | Tee-Object -FilePath "$out-$stamp.log"
    $code=$LASTEXITCODE
    if ($code -or !(Test-Path -LiteralPath "$out.zip.sha256")) {throw 'PC03 stopped. Keep all evidence.'}
    if (Test-Path "$out.zip.sha256") {
        $hash=(Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256).Hash
        if ($hash -ne (Get-Content -LiteralPath "$out.zip.sha256" -Raw).Trim()) {throw 'ZIP mismatch'}
        Import-Csv "$out\severity.csv" | Format-Table -AutoSize
        Import-Csv "$out\baseline.csv" | Format-Table -AutoSize
        Get-FileHash -LiteralPath "$out.zip" | Format-List
    }
} finally { $guard.Dispose(); Pop-Location }
