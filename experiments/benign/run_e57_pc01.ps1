param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC6237384') { throw 'PC01 only' }
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
$env:PYTHONDONTWRITEBYTECODE='1'
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONHASHSEED='0'
$py='D:\Research\DataHub\.venv\Scripts\python.exe'
$results=Join-Path $HOME 'MHFL-results'
$source=Join-Path $results 'E56-Images-20261217-092858-497.zip'
$pin='0C7CFE63120EA80A20D1F526456669F4F41A8B6EA18FCB6F33E252F551EEB568'
if (!(Test-Path -LiteralPath $source)) {
    if (!$env:OneDriveCommercial) {throw "Missing PC02 reference. Copy the verified E56 ZIP to $source"}
    $cloud=Join-Path $env:OneDriveCommercial 'MHFL-Security\experiments\image-classification\STU-CZC623738D\E56-Images-20261217-092858-497\E56-Images-20261217-092858-497.zip'
    if (!(Test-Path -LiteralPath $cloud)) {throw "PC02 OneDrive sync pending. Expected $cloud"}
    $tmp="$source.$([guid]::NewGuid()).partial"
    try {
        [IO.File]::Copy($cloud,$tmp,$false)
        if ((Get-FileHash -LiteralPath $tmp).Hash -ne $pin) {throw 'PC02 reference checksum mismatch'}
        [IO.File]::Move($tmp,$source)
    } finally {
        if (Test-Path -LiteralPath $tmp) {Remove-Item -LiteralPath $tmp}
    }
}
if ((Get-FileHash -LiteralPath $source).Hash -ne $pin) {throw 'Existing E56 ZIP differs. Preserved.'}
Write-Host 'Verified PC02 E5.6 reference'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E57-Images-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E57-Images-\d{8}-\d{6}-\d{3}$') { throw 'Use the printed E57 run name' }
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
        $probe="import importlib.metadata as md,sys; sys.exit(0 if any(d.name.lower()=='fedagghub' and d.version=='0.1.0.dev8' for d in md.distributions()) else 1)"
        & $py -B -c $probe
        if ($LASTEXITCODE) {
            $dep=Join-Path $HOME '.mhfl-envs\e57-pc01-dev8'
            if (!(Test-Path $dep)) {
                $tmp="$dep.$([guid]::NewGuid())"
                & $py -m pip install --no-deps --target $tmp 'git+https://github.com/AimDj16/FedAggHub.git@6e49f2cc529520fed37ecca4af634550af3148ca'
                if ($LASTEXITCODE) {throw 'Isolated FedAggHub installation failed'}
                [IO.Directory]::Move($tmp,$dep)
            }
            $env:PYTHONPATH=$dep
        }
        & $py -B -m unittest test_image_epochs test_image_two test_pc01_replay -v
        if ($LASTEXITCODE) {throw 'Tests failed'}
        $opts=@('--source',$source,'--out',$out,'--repo','D:\Research\DataHub','--root','D:\ResearchData\DataHub')
        if ($Resume) { $opts+='--resume' }
        Write-Host "Run directory $out"
        & $py -B -u .\image_two.py @opts | Tee-Object -FilePath "$out-$stamp.log"
        if ($LASTEXITCODE) {throw "Queue stopped. Keep $name for resume."}
        if (!(Test-Path $zip)) {throw 'No ZIP'}
        Set-Content -LiteralPath "$zip.sha256" -Value (Get-FileHash $zip).Hash -Encoding ascii
    }
    if ((Get-FileHash $zip).Hash -ne (Get-Content "$zip.sha256" -Raw).Trim()) {throw 'Bad ZIP'}
    Import-Csv "$out\paired.csv" | Where-Object scope -eq primary | Format-Table -AutoSize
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

