[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Revision,
    [string]$Python,
    [string]$HubRoot,
    [string]$DataRoot
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$hosts = @{
    'STU-CZC623738D' = 'PC02'
    'STU-CZC623738R' = 'PC07'
}
$pc = $hosts[$env:COMPUTERNAME]
if (!$pc) { throw "IMG-DOSE-QUAL-v1 is assigned only to PC02 and PC07: $env:COMPUTERNAME" }
$actual = (& git -C $code rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $Revision -notmatch '^[a-f0-9]{40}$' -or $actual -ne $Revision) {
    throw 'Wrong or unpinned MHFL-Security revision'
}
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Use a clean MHFL-Security checkout' }
if (!$HubRoot) { $HubRoot = Join-Path $HOME 'MHFL-Images192-Hub-b21a091' }
if (!$Python) {
    $Python = if ($pc -eq 'PC02') { Join-Path $HOME 'MHFL-Images192-venv/Scripts/python.exe' }
              else { 'D:/Research/DataHub/.venv/Scripts/python.exe' }
}
if (!$DataRoot) {
    $DataRoot = if ($pc -eq 'PC02') { Join-Path $HOME 'MHFL-Images192-Data' }
                else { 'D:/ResearchData/DataHub' }
}
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python not found: $Python" }
if (!(Test-Path -LiteralPath $HubRoot -PathType Container)) { throw "DataHub checkout not found: $HubRoot" }
$hub = (& git -C $HubRoot rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $hub -ne 'b21a0917906e8bc97ca92642addfe00afa2fab49') {
    throw 'Wrong DataHub revision'
}
foreach ($dataset in @('cifar10','fashion-mnist')) {
    if (!(Test-Path -LiteralPath (Join-Path $DataRoot "processed/$dataset") -PathType Container)) {
        throw "Qualified image data not found under: $DataRoot"
    }
}
$base = Join-Path $HOME 'MHFL-results'
New-Item -Path $base -ItemType Directory -Force | Out-Null
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol'
if (!(Test-Path -LiteralPath $cloud -PathType Container) -or
    !(Get-Process OneDrive -ErrorAction SilentlyContinue)) {
    throw 'UWE OneDrive must be available and running'
}
$out = Join-Path $base "IMG-DOSE-QUAL-v1-$pc"
$zip = "$out.zip"
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = Join-Path $base "IMG-DOSE-QUAL-v1-$pc-$stamp.log"
$lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$started = $false
Push-Location (Join-Path $code 'experiments/benign')
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    $active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
        Where-Object { $_.CommandLine -match 'a1_homo192|night192|image_e60|pc03_images|resnet_pilot|clean_matrix|run_image_dose_qualification' })
    if ($active) { throw 'Another image study is active on this computer' }
    $env:E58_HUB = $HubRoot
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONHASHSEED = '0'
    $fed = '6e49f2cc529520fed37ecca4af634550af3148ca'
    $deps = Join-Path $env:TEMP ("IMG-DOSE-QUAL-" + [guid]::NewGuid().ToString('N'))
    & $Python -B -m pip install --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'Pinned FedAggHub installation failed' }
    $env:PYTHONPATH = "$deps;$code/src"
    $env:DOSE_FED_PIN = $fed
    & $Python -B -c 'import sys,pathlib,fedagghub,threadpoolctl; assert all(pathlib.Path(m.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve()) for m in (fedagghub,threadpoolctl))' $deps
    if ($LASTEXITCODE -ne 0) { throw 'Wrong FedAggHub library path' }
    & $Python -B -c 'import torch,fedagghub; assert torch.cuda.device_count()==1; print(torch.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA or FedAggHub dependency check failed' }
    & $Python -B -m unittest discover -s (Join-Path $code 'tests/unit') -v
    if ($LASTEXITCODE -ne 0) { throw 'Qualification contract tests failed' }
    & $Python -B -m unittest -v test_image_attacks test_night192
    if ($LASTEXITCODE -ne 0) { throw 'Image worker tests failed' }
    & $Python -B smoke_night192.py --attacks-only
    if ($LASTEXITCODE -ne 0) { throw 'Attack resume smoke failed' }
    if (!(Test-Path -LiteralPath $zip)) {
        & $Python -B -u (Join-Path $code 'launchers/python/run_image_dose_qualification.py') --repo $HubRoot --root $DataRoot --out $out
        if ($LASTEXITCODE -ne 0) { throw 'Qualification stopped; preserve output and rerun to resume' }
    }
    if (!(Test-Path -LiteralPath (Join-Path $out 'complete.json'))) { throw 'Missing completion manifest' }
    $hash = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
    if ($hash -ne (Get-Content -LiteralPath "$zip.sha256" -Raw).Trim()) { throw 'Qualification archive checksum mismatch' }
    $backupRoot = if (Test-Path -LiteralPath 'D:/') { 'D:/ResearchData/MHFL-Image-Backups' }
                  else { Join-Path $HOME 'MHFL-Image-Backups' }
    New-Item -Path $backupRoot -ItemType Directory -Force | Out-Null
    $backup = Join-Path $backupRoot ("IMG-DOSE-QUAL-v1-$pc-$hash.zip")
    if (!(Test-Path -LiteralPath $backup)) {
        $pending = "$backup-$stamp.partial"
        [IO.File]::Copy($zip,$pending,$false)
        if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne $hash) { throw 'Backup copy mismatch' }
        [IO.File]::Move($pending,$backup)
    }
    if ((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash -ne $hash) { throw 'Existing backup mismatch' }
    $cloudRoot = Join-Path $cloud "PhD/MHFL-Security/E6-Images/IMG-DOSE-QUAL-v1/$pc"
    New-Item -Path $cloudRoot -ItemType Directory -Force | Out-Null
    $destination = Join-Path $cloudRoot ("IMG-DOSE-QUAL-v1-$pc.zip")
    if (!(Test-Path -LiteralPath $destination)) {
        $pending = Join-Path $cloudRoot ("IMG-DOSE-QUAL-v1-$pc-$stamp.partial")
        [IO.File]::Copy($zip,$pending,$false)
        if ((Get-FileHash -LiteralPath $pending -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive temporary copy mismatch' }
        [IO.File]::Move($pending,$destination)
    }
    if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash) { throw 'OneDrive destination differs' }
    $cloudSide = "$destination.sha256"
    if (!(Test-Path -LiteralPath $cloudSide)) { [IO.File]::WriteAllText($cloudSide,"$hash`r`n") }
    if ((Get-Content -LiteralPath $cloudSide -Raw).Trim() -ne $hash) { throw 'OneDrive checksum differs' }
    Write-Host "PASS qualification archive, backup and OneDrive copy $pc $hash" -ForegroundColor Green
    Write-Host "OneDrive: $destination"
    Write-Host 'Wait for OneDrive synchronisation to complete.'
} finally {
    Pop-Location
    $lock.Dispose()
    if ($started) { Stop-Transcript }
    Write-Host "Transcript: $log"
}
