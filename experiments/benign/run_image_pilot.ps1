[CmdletBinding()]
param(
    [ValidatePattern('^PC(1[7-9]|2[0-4])$')][string]$Pc,
    [switch]$SetupOnly
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
if (!$Pc) { $Pc = (Read-Host "This computer is $env:COMPUTERNAME. Which PC is it (PC17 to PC24)").Trim().ToUpper() }
if ($Pc -notmatch '^PC(1[7-9]|2[0-4])$') { throw 'The image pilot is assigned to PC17 to PC24 only' }
$rev = (& git -C $code rev-parse HEAD).Trim()
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Use a clean MHFL-Security checkout' }
$hubPin = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fed = '6e49f2cc529520fed37ecca4af634550af3148ca'
$transfer = '28ea058f63b38eeec4f23b6da2e375a66ea7e252'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$base = Join-Path $HOME 'MHFL-results'
New-Item -Path $base -ItemType Directory -Force | Out-Null
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol'
$log = Join-Path $base "IMG-PILOT-$Pc-$stamp.log"
$lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$started = $false
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "Image pilot $Pc = $env:COMPUTERNAME, revision $rev" -ForegroundColor Cyan
    & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
    if ($LASTEXITCODE -ne 0) { throw 'No NVIDIA GPU or driver found' }
    if (!(Test-Path -LiteralPath $cloud -PathType Container)) { throw 'Sign in to the UWE OneDrive first' }

    Write-Host '1/4 Python' -ForegroundColor Cyan
    $python = 'D:/Research/DataHub/.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
        $venv = Join-Path $HOME 'MHFL-Images192-venv'
        $python = Join-Path $venv 'Scripts/python.exe'
        if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
            if (!(Get-Command py -ErrorAction SilentlyContinue)) { throw 'Python is not installed. Install Python 3.14 (64-bit), then run this again.' }
            & py -3.14 -m venv $venv
            if ($LASTEXITCODE -ne 0) { throw 'Could not create the environment. Is Python 3.14 installed?' }
        }
        & $python -B -m pip install --quiet --disable-pip-version-check numpy==2.4.6
        if ($LASTEXITCODE -ne 0) { throw 'NumPy installation failed' }
        & $python -B -m pip install --quiet --disable-pip-version-check --timeout 120 torch==2.11.0+cu128 --index-url https://download.pytorch.org/whl/cu128
        if ($LASTEXITCODE -ne 0) { throw 'PyTorch installation failed' }
    }
    Write-Host "Python: $python"

    Write-Host '2/4 DataHub code' -ForegroundColor Cyan
    $hub = Join-Path $HOME 'MHFL-Images192-Hub-b21a091'
    if (!(Test-Path -LiteralPath $hub -PathType Container)) {
        $new = "$hub-$stamp"
        & git clone --quiet --no-checkout https://github.com/AimDj16/AI-Security-DataHub.git $new
        if ($LASTEXITCODE -ne 0) { throw 'DataHub clone failed. Sign in to GitHub when asked, then run this again.' }
        & git -C $new checkout --quiet --detach $hubPin
        if ($LASTEXITCODE -ne 0) { throw 'DataHub revision unavailable' }
        Move-Item -LiteralPath $new -Destination $hub
    }
    if ((& git -C $hub rev-parse HEAD).Trim() -ne $hubPin) { throw 'Wrong DataHub revision' }

    Write-Host '3/4 Image data' -ForegroundColor Cyan
    $hand = "reports/image-classification/research_qualification/idqp-05ab-v1/$hubPin/handoff.json"
    $data = @('D:/ResearchData/DataHub', (Join-Path $HOME 'MHFL-Images192-Data')) |
        Where-Object { Test-Path -LiteralPath (Join-Path $_ $hand) -PathType Leaf } | Select-Object -First 1
    if (!$data) {
        $bundle = Join-Path $cloud 'MHFL-Transfer/MHFL-Images-b21a091-v1.zip'
        if (!(Test-Path -LiteralPath $bundle -PathType Leaf)) { throw "Image data bundle not in OneDrive yet: $bundle" }
        $data = Join-Path $HOME 'MHFL-Images192-Data'
        New-Item -Path $data -ItemType Directory -Force | Out-Null
        & git -C $code fetch --quiet origin $transfer
        if ($LASTEXITCODE -ne 0) { throw 'Transfer helper unavailable' }
        $stage = Join-Path $HOME "MHFL-Images192-Transfer-$stamp"
        & git -C $code worktree add --quiet --detach $stage $transfer
        if ($LASTEXITCODE -ne 0) { throw 'Transfer checkout failed' }
        & $python -B -c 'import sys,pathlib; sys.path.insert(0,sys.argv[1]); import pc03_transfer as t; t.install(pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))' (Join-Path $stage 'experiments/benign') $data $bundle
        if ($LASTEXITCODE -ne 0) { throw 'Image data import failed' }
    }
    Write-Host "Data: $data"

    Write-Host '4/4 FedAggHub and tests' -ForegroundColor Cyan
    $env:PYTHONPATH = ''
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:E58_HUB = $hub
    $env:A1_FED_PIN = $fed
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONHASHSEED = '0'
    $deps = Join-Path $env:TEMP ('IMG-PILOT-' + [guid]::NewGuid().ToString('N'))
    & $python -B -m pip install --quiet --disable-pip-version-check --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'FedAggHub installation failed. Sign in to GitHub when asked, then run this again.' }
    $env:PYTHONPATH = $deps
    & $python -B -c 'import torch,numpy,fedagghub; assert torch.cuda.device_count()==1; print(torch.__version__,numpy.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA check failed' }
    & $python -B -m unittest test_image_attacks test_night192 test_image_pilot
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
    Write-Host "SETUP OK $Pc $env:COMPUTERNAME" -ForegroundColor Green
    if ($SetupOnly) { return }

    $active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'") | Where-Object {
        $_.CommandLine -match 'image_pilot|a1_homo192|a3_pilot_images|night192|image_e60|ids_attacked|ids_grid'
    }
    if ($active) { throw 'Another study job is active on this computer' }
    $run = @('queue','--pc',$Pc,'--repo',$hub,'--root',$data,'--work',(Join-Path $base 'IMG-PILOT-v2'),
             '--cloud',(Join-Path $cloud 'PhD/MHFL-Security/E6-Images/Pilot-v2'))
    if (Test-Path -LiteralPath 'D:/' -PathType Container) { $run += @('--backup','D:/ResearchData/MHFL-Image-Backups/IMG-PILOT-v2') }
    & $python -B -u image_pilot.py @run
    if ($LASTEXITCODE -ne 0) { throw 'Some runs failed. Run the same command again: finished runs are skipped.' }
    Write-Host "Image pilot finished on $Pc." -ForegroundColor Green
} finally {
    Pop-Location
    $lock.Dispose()
    if ($started) { Stop-Transcript }
}
