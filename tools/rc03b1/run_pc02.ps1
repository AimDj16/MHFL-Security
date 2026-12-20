$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'Expected PC02' }
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$py = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$env:CUDA_VISIBLE_DEVICES = '-1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONNOUSERSITE = '1'
$env:PYTHONPATH = $null
& $py -B "$PSScriptRoot\check.py"
if ($LASTEXITCODE) { throw 'Source verification failed' }
$work = Join-Path $root ('qualification-' + [guid]::NewGuid().ToString('N'))
# Keep the disposable environment outside the Git checkout.
$work = Join-Path $env:TEMP (Split-Path $work -Leaf)
New-Item -ItemType Directory -Path $work | Out-Null
$hub = Join-Path $work 'hub'
$pin = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
git clone --no-checkout https://github.com/AimDj16/AI-Security-DataHub.git $hub
if ($LASTEXITCODE) { throw 'DataHub clone failed' }
git -C $hub checkout --detach $pin
if ($LASTEXITCODE) { throw 'DataHub pin unavailable' }
$env:E58_HUB = $hub
$deps = Join-Path $work 'deps'
& $py -B -m pip install --no-deps --target $deps 'git+https://github.com/AimDj16/FedAggHub.git@2a8bec72d33fe835b2f3c56e4e175a8232dd6927' 'threadpoolctl==3.6.0'
if ($LASTEXITCODE) { throw 'Isolated dependencies failed' }
$env:PYTHONPATH = $deps
Push-Location "$root\experiments\benign"
try {
    & $py -B -c 'import fedagghub as f,sys,pathlib; sys.exit(int(not pathlib.Path(f.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) or f.__version__ != sys.argv[2]))' $deps '0.1.0.dev9'
    if ($LASTEXITCODE) { throw 'Unexpected FedAggHub' }
    & $py -B -m unittest -v test_kd192 test_rolex_cycle
    if ($LASTEXITCODE) { throw 'CPU tests failed' }
    & $py -B smoke_kd192.py
    if ($LASTEXITCODE) { throw 'Synthetic restart failed' }
} finally { Pop-Location }
& $py -B "$PSScriptRoot\check.py"
if ($LASTEXITCODE) { throw 'Final check failed' }
Write-Host 'PASS RC-03B.1 | synthetic CPU only | no production release'
