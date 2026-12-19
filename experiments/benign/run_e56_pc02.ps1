param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'PC02 only' }
$env:PYTHONPATH=Join-Path $HOME '.mhfl-envs\e56-dependencies'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONHASHSEED='0'
$py='D:\Research\DataHub\.venv\Scripts\python.exe'
$results=Join-Path $HOME 'MHFL-results'
$source=Join-Path $results 'E52-HOMO-20261216-192200-620.zip'
$optim=Join-Path $results 'E52B-CIFAR-20261216-200204-192.zip'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E56-Images-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E56-Images-\d{8}-\d{6}-\d{3}$') { throw 'Use the printed E56 run name' }
    $name=$Resume
}
$out=Join-Path $results $name
$zip="$out.zip"
if (!$Resume -and ((Test-Path $out) -or (Test-Path $zip))) {throw 'Output exists'}
if ($Resume -and !(Test-Path "$out\run.json")) {throw 'Missing run.json'}
Push-Location $PSScriptRoot
try {
    $dirty=git status --porcelain --untracked-files=no
    if ($LASTEXITCODE -or $dirty) {throw 'Check working tree'}
    if (!(Test-Path $zip)) {
        & $py -B -m unittest test_image_epochs -v
        if ($LASTEXITCODE) {throw 'Tests failed'}
        $opts=@('--source',$source,'--optim',$optim,'--out',$out,'--repo','D:\Research\DataHub-Images','--root','D:\ResearchData\DataHub')
        if ($Resume) { $opts+='--resume' }
        Write-Host "Run directory $out"
        & $py -B -u .\image_epochs.py @opts | Tee-Object -FilePath "$out-$stamp.log"
        if ($LASTEXITCODE) {throw "Queue stopped. Keep $name for resume."}
        if (!(Test-Path $zip)) {throw 'No ZIP'}
        Set-Content -LiteralPath "$zip.sha256" -Value (Get-FileHash $zip).Hash -Encoding ascii
    }
    if ((Get-FileHash $zip).Hash -ne (Get-Content "$zip.sha256" -Raw).Trim()) {throw 'Bad ZIP'}
    Import-Csv "$out\comparison.csv" | Where-Object scope -eq primary | Format-Table dataset,seed,epochs,accuracy,macro_f1,worst_f1,f1_gain_pp -AutoSize
    Get-FileHash $zip | Format-List
    if ($env:OneDriveCommercial) {
        $dest=Join-Path $env:OneDriveCommercial "MHFL-Security\experiments\image-classification\$env:COMPUTERNAME\$name"
        New-Item -ItemType Directory -Force -Path $dest | Out-Null
        foreach ($file in (@($zip,"$zip.sha256")+@(Get-ChildItem $results -Filter "$name-*.log" | ForEach-Object FullName))) {
            $target=Join-Path $dest (Split-Path $file -Leaf)
            if (!(Test-Path $target)) {[IO.File]::Copy($file,$target,$false)}
            if ((Get-FileHash $file).Hash -ne (Get-FileHash $target).Hash) {throw 'Copy mismatch'}
        }
        Write-Host "Local OneDrive copies verified in $dest. Verify cloud sync separately."
    }
} finally { Pop-Location }
