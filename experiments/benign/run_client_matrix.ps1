param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$py=Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$res=Join-Path $HOME 'MHFL-results'
$name='E60D3A-IDS-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')
if ($Resume) {
    if ($Resume -notmatch '^E60D3A-IDS-\d{8}-\d{6}-\d{3}$') {throw 'Invalid run directory name'}
    $name=$Resume
}
$out=Join-Path $res $name
$opts=@($out)
if ($Resume) {$opts+='--resume'}
$prior=@(Get-ChildItem $res -File -Filter '*.zip' | Select-Object FullName,Length,LastWriteTimeUtc)
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:PYTHONPATH=''
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
Push-Location $PSScriptRoot
try {
    $dirty=git status --porcelain
    if ($LASTEXITCODE -or $dirty) {throw 'Use clean checkout'}
    Write-Host "Run directory $out"
    & $py -B -m unittest test_client_matrix test_ids_matrix test_client_homo test_gpu_clients test_optimise test_clean_matrix -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    $log="$out-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff').log"
    & $py -B -u .\client_matrix.py @opts | Tee-Object -FilePath $log
    if ($LASTEXITCODE) {throw "Run stopped. Preserve $out"}
    $hash=Get-FileHash "$out.zip"
    if ($hash.Hash -ne ((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]) {throw 'Archive checksum mismatch'}
    Import-Csv "$out\summary.csv" | Format-Table experiment,method,mean32_accuracy,mean32_macro_f1,worst_f1,replayed
    if (Test-Path "$out\training_energy.csv") {Import-Csv "$out\training_energy.csv" | Format-Table -AutoSize}
    $hash | Format-List
} finally {
    Pop-Location
    foreach ($p in $prior) {
        $now=Get-Item -LiteralPath $p.FullName
        if ($now.Length -ne $p.Length -or $now.LastWriteTimeUtc -ne $p.LastWriteTimeUtc) {throw "Changed prior archive $($p.FullName)"}
    }
    Write-Host "Prior ZIP sizes and timestamps preserved $($prior.Count)"
}
