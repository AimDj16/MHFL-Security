param([switch]$Full,[switch]$Ablation,[string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$py=Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$results=Join-Path $HOME 'MHFL-results'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$kind=if ($Full) {'Full'} else {'Pilot'}
if ($Ablation) {$kind+='F1'}
$name="E60D3B-$kind-$stamp"
if ($Resume) {
    if ($Resume -notmatch "^E60D3B-$kind-\d{8}-\d{6}-\d{3}$") {throw 'Wrong mode or directory name'}
    $name=$Resume
}
$out=Join-Path $results $name
$opts=@($out)
if ($Full) {$opts+='--full'}
if ($Resume) {$opts+='--resume'}
if ($Ablation) {$opts+='--ablation'}
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH=''
$pin='2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$pkg=Join-Path $HOME ".mhfl-envs\e603b-$stamp"
Push-Location $PSScriptRoot
try {
    $dirty=git status --porcelain
    if ($LASTEXITCODE -or $dirty) {throw 'Use clean checkout'}
    while (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match '(client_matrix|tier_matrix)\.py' }) {
        Write-Host 'Waiting for the ongoing matrix to finish'
        Start-Sleep -Seconds 60
    }
    if (Test-Path $pkg) {throw 'Dependency directory exists'}
    & $py -m pip install --no-deps --target $pkg "git+https://github.com/AimDj16/FedAggHub.git@$pin"
    if ($LASTEXITCODE) {throw 'Isolated dev9 installation failed'}
    $env:PYTHONPATH=$pkg
    & $py -B -c "import fedagghub as f,sys,pathlib;print(f.__file__,f.__version__);assert f.__version__=='0.1.0.dev9' and pathlib.Path(f.__file__).is_relative_to(sys.argv[1])" $pkg
    if ($LASTEXITCODE) {throw 'Wrong library'}
    & $py -B -m unittest test_tier_matrix test_ids_matrix test_client_homo test_gpu_clients -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    Write-Host "Run directory $out"
    & $py -B -u .\tier_matrix.py @opts | Tee-Object -FilePath "$out-$stamp.log"
    if ($LASTEXITCODE) {throw "Stopped. Retain $out"}
    $hash=Get-FileHash "$out.zip"
    if ($hash.Hash -ne ((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]) {throw 'Archive mismatch'}
    Import-Csv "$out\summary.csv" | Format-Table experiment,window,macro_f1,accuracy,small,medium,large
    $hash | Format-List
} finally {Pop-Location}
