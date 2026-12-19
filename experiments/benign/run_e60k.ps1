param([string]$Resume='')
$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$py = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$res = Join-Path $HOME 'MHFL-results'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name = "E60K-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E60K-\d{8}-\d{6}-\d{3}$') {throw 'Expected E60K run name'}
    $name = $Resume
}
$out = Join-Path $res $name
$env:CUDA_VISIBLE_DEVICES = '0'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONPATH = ''
$lock = [IO.File]::Open((Join-Path $res 'E60G.lock'),'OpenOrCreate','ReadWrite','None')
Push-Location $PSScriptRoot
try {
    $dirty = git status --porcelain
    if ($LASTEXITCODE -or $dirty) {throw 'Use a clean checkout'}
    if ((Test-Path "$out.zip") -or (Test-Path "$out.zip.sha256")) {throw 'Sealed run exists'}
    if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
        $_.CommandLine -match '(e60k|e60j|e60hi|e60g|client_matrix|tier_matrix|evidence)\.py'
    }) {throw 'Active PC02 training or replay'}
    if ($Resume -and !(Test-Path "$out\run.json")) {throw 'Missing resume manifest'}
    Write-Host "PC02 | E6.0-K | 16 FedAvg trajectories | 256 rounds" -ForegroundColor Cyan
    & $py -B -c "import torch,fedagghub as f; assert torch.cuda.is_available() and f.__version__=='0.1.0.dev8'; print(torch.cuda.get_device_name(0),torch.__version__,f.__version__)"
    if ($LASTEXITCODE) {throw 'Check PC02 CUDA and FedAggHub dev8'}
    & $py -B -m unittest test_e60k -v
    if ($LASTEXITCODE) {throw 'E6.0-K tests failed'}
    if (!$Resume) {New-Item -ItemType Directory -Path $out | Out-Null}
    Write-Host "Run directory $out"
    Write-Host "Resume after interruption using -Resume $name"
    & $py -B -u .\e60k.py $out
    if ($LASTEXITCODE) {throw "Incomplete run. Check $out"}
    $hash = Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256
    if ($hash.Hash -ne ((Get-Content -LiteralPath "$out.zip.sha256" -Raw) -split '\s+')[0]) {
        throw 'Result checksum mismatch'
    }
    Import-Csv "$out\means.csv" | Format-Table -AutoSize
    $hash | Format-List
    Write-Host 'E6.0-K verified. Previous input hashes unchanged.' -ForegroundColor Green
} finally {
    Pop-Location
    $lock.Dispose()
}
