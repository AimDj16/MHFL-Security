param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC6237384') { throw 'PC01 only' }
$env:PYTHONPATH=''
while (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match '(image_two|resnet_pilot)\.py' }) {
    Write-Host 'Waiting for PC01 training to finish'
    Start-Sleep -Seconds 60
}
if (!(Test-Path "$HOME\MHFL-results\E57-Images-20261217-134224-343.zip")) {throw 'Missing completed E5.7B archive'}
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
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E58-ResNet20-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E58-ResNet20-\d{8}-\d{6}-\d{3}$') {throw 'Use the printed E58 run name'}
    $name=$Resume
}
$out=Join-Path $results $name
$zip="$out.zip"
if (!$Resume -and ((Test-Path $out) -or (Test-Path $zip))) {throw 'Output exists'}
if ($Resume -and !(Test-Path "$out\run.json")) {throw 'Missing run.json'}
if (Test-Path $zip) { throw 'Archive exists. Inspect it before any further action.' }
Push-Location $PSScriptRoot
try {
    Write-Host "E5.8 | PC01 | CIFAR-10 | 2 x 192 rounds | HOMO FedAvg"
    Write-Host "Reference verified: $source"
    nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv
    if ($LASTEXITCODE) { throw 'GPU unavailable' }
    & $py -B -m unittest test_resnet_pilot -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    $opts=@('--source',$source,'--out',$out,'--repo',$repo,'--root',$root)
    if ($Resume) { $opts+='--resume' }
    Write-Host "Output $out"
    Write-Host "After interruption only: powershell.exe -NoProfile -File `"$PSCommandPath`" -Resume $name"
    & $py -B -u .\resnet_pilot.py @opts | Tee-Object -FilePath "$out-$stamp.log"
    if ($LASTEXITCODE -or !(Test-Path $zip)) {throw 'Incomplete. Keep output for resume.'}
    if ((Get-FileHash -LiteralPath $source).Hash -ne $pin) {throw 'Reference changed'}
    $hash=Get-FileHash -LiteralPath $zip
    Set-Content -LiteralPath "$zip.sha256" -Value $hash.Hash -Encoding ascii -NoClobber
    Import-Csv "$out\comparison.csv" | Format-Table -AutoSize
    $hash | Format-List
} finally { Pop-Location }
