param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC6237384') { throw 'PC01 only' }
$env:PYTHONPATH=''
while (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match '(image_two|resnet_pilot|unified_resnet)\.py' }) {
    Write-Host 'Waiting for PC01 training to finish'
    Start-Sleep -Seconds 60
}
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
$source=Join-Path $results 'E56-Images-20261217-092858-497.zip'
$pin='0c7cfe63120ea80a20d1f526456669f4f41a8b6ea18fcb6f33e252f551eeb568'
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
if ((Get-FileHash -LiteralPath $source).Hash -ne $pin) {throw 'E5.6 SHA256 mismatch'}
$prior=Join-Path $results 'E58-ResNet20-20261218-092529-725.zip'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E510-Unified-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E510-Unified-\d{8}-\d{6}-\d{3}$') {throw 'Invalid run name'}
    $name=$Resume
}
$out=Join-Path $results $name
if (!$Resume -and ((Test-Path $out) -or (Test-Path "$out.zip"))) {throw 'Output exists'}
if ($Resume -and !(Test-Path "$out\run.json")) {throw 'Missing run.json'}
Push-Location $PSScriptRoot
try {
    nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv
    if ($LASTEXITCODE) {throw 'GPU unavailable'}
    # Same isolated dependencies as the successful PC01 E5.8 launch.
    $fedCommit='6e49f2cc529520fed37ecca4af634550af3148ca'
    $deps=Join-Path $env:TEMP ("MHFL-E510-deps-"+[guid]::NewGuid().ToString('N'))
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
import unified_resnet
'@
    $probe | & $py -B - $deps
    if ($LASTEXITCODE) {throw 'E5.10 dependency check failed before training'}
    $env:E510_ARCHIVE=$prior
    & $py -B -m unittest test_e510 test_resnet_pilot -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    $opts=@('--source',$source,'--prior',$prior,'--out',$out,'--repo',$repo,'--root',$root)
    if ($Resume) { $opts+='--resume' }
    Write-Host "E5.10 | PC01 | $out"
    Write-Host "Resume if interrupted: powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Resume $name"
    & $py -B -u .\unified_resnet.py @opts | Tee-Object -FilePath "$out-$stamp.log"
    if ($LASTEXITCODE -or !(Test-Path "$out.zip.sha256")) {throw 'Incomplete. Keep output for resume.'}
    Import-Csv "$out\origins.csv" | Format-Table -AutoSize
    Import-Csv "$out\comparison.csv" | Format-Table -AutoSize
    Get-FileHash -LiteralPath "$out.zip" | Format-List
} finally { Pop-Location }
