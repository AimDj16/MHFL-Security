param([switch]$Full,[switch]$WaitForArchives)
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$py=Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$res=Join-Path $HOME 'MHFL-results'
$kind=if ($Full) {'Full'} else {'Pilot'}
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH=''
function Find-CompletedMatrix([string]$prefix) {
    $latest=Get-ChildItem -LiteralPath $res -Directory -Filter "$prefix-*" |
        Where-Object {$_.Name -match "^$prefix-\d{8}-\d{6}-\d{3}$"} |
        Sort-Object Name -Descending | Select-Object -First 1
    if ($latest) {
        $file=$latest.FullName+'.zip'
        if ((Test-Path $file) -and (Test-Path "$file.sha256")) {return $file}
    }
}
$deadline=(Get-Date).AddHours(12)
while ($true) {
    $a=Find-CompletedMatrix 'E60D3A-IDS'
    $b=Find-CompletedMatrix "E60D3B-$kind"
    $busy=Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
        Where-Object { $_.CommandLine -match '(client_matrix|tier_matrix|evidence)\.py' }
    if ($a -and $b -and !$busy) {break}
    if (!$WaitForArchives -or (Get-Date) -ge $deadline) {throw 'Missing completed matrices or GPU queue active. Check training logs.'}
    Write-Host "Waiting for D.3A and D.3B $kind archives and idle training queue"
    Start-Sleep -Seconds 60
}
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$out=Join-Path $res "E60E-$kind-$stamp"
$pkg=Join-Path $HOME ".mhfl-envs\e60e-$stamp"
$pin='2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
Push-Location $PSScriptRoot
try {
    $dirty=git status --porcelain
    if ($LASTEXITCODE -or $dirty) {throw 'Use clean checkout'}
    & $py -m pip install --no-deps --target $pkg "git+https://github.com/AimDj16/FedAggHub.git@$pin"
    if ($LASTEXITCODE) {throw 'Isolated install failed'}
    $env:PYTHONPATH=$pkg
    & $py -B -m unittest test_evidence -v
    if ($LASTEXITCODE) {throw 'Evidence tests failed'}
    $h=Join-Path $res 'E60D2-HOMO-20261217-183012-832.zip'
    Write-Host "Sources $h $a $b"
    & $py -B -u .\evidence.py $out $h $a $b | Tee-Object -FilePath "$out.log"
    if ($LASTEXITCODE) {throw "Incomplete evidence. Preserve $out.log"}
    $hash=Get-FileHash "$out.zip"
    if ($hash.Hash -ne ((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]) {throw 'Checksum mismatch'}
    Import-Csv "$out\summary.csv" | Format-Table experiment,rounds,window,common_macro_f1,local_accuracy
    $hash | Format-List
} finally {Pop-Location}
