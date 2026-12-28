# Image grid on one PC. The same command works on every PC, and again after a restart.
# It prepares and tests this PC, waits for a running IDS grid or image pilot to end, then starts.
[CmdletBinding()]
param(
    [ValidatePattern('^PC(0[1-9]|1[0-9]|2[0-4])$')][string]$Pc,
    [int]$Limit = 0,
    [ValidateSet('main','repeat','place')][string]$Part = 'main',
    [switch]$SetupOnly,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
    'STU-CZC6237383'='PC17'; 'STU-CZC623737Y'='PC18'; 'STU-CZC623738V'='PC20'; 'STU-CZC623738W'='PC21'
    'STU-CZC623738X'='PC22'; 'STU-CZC623738G'='PC23'; 'STU-CZC623738M'='PC24'
}
$known = $map[$env:COMPUTERNAME]
if ($known -and $Pc -and $Pc -ne $known) { throw "This computer is $known, not $Pc" }
if ($known) { $Pc = $known }
if (!$Pc) {   # PC19 has no registered name. Its own earlier logs say which PC it is.
    $was = @(Get-ChildItem (Join-Path $HOME 'MHFL-results') -Filter 'IMG-GRID-PC*.log' -ErrorAction SilentlyContinue | ForEach-Object { if ($_.Name -match '^IMG-GRID-(PC\d\d)-') { $Matches[1] } } | Sort-Object -Unique)
    if ($was.Count -eq 1) { $Pc = $was[0] }
}
if (!$Pc) { $Pc = (Read-Host "This computer is $env:COMPUTERNAME. Which PC is it (PC01 to PC24)").Trim().ToUpper() }
if ($Pc -notmatch '^PC(0[1-9]|1[0-9]|2[0-4])$') { throw 'Expected PC01 to PC24' }
if (!$known -and ($map.Values -contains $Pc)) { throw "$Pc is another computer" }
$rev = (& git -C $code rev-parse HEAD).Trim()
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Use a clean MHFL-Security checkout' }
$hubPin = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fed = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$transfer = '28ea058f63b38eeec4f23b6da2e375a66ea7e252'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$base = Join-Path $HOME 'MHFL-results'
New-Item -Path $base -ItemType Directory -Force | Out-Null
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol'
$lock = $null
$started = $false
function Get-StudyJobs([string]$pattern) {
    @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'") | Where-Object { $_.CommandLine -match $pattern }
}
Push-Location $PSScriptRoot
try {
    Start-Transcript -Path (Join-Path $base "IMG-GRID-$Pc-$stamp.log") -NoClobber
    $started = $true
    Write-Host "Image grid $Pc = $env:COMPUTERNAME, revision $rev" -ForegroundColor Cyan
    if (Get-StudyJobs 'image_grid') { throw 'The image grid is already running on this computer' }
    & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
    if ($LASTEXITCODE -ne 0) { throw 'No NVIDIA GPU or driver found' }
    if (!(Test-Path -LiteralPath $cloud -PathType Container)) { throw 'Sign in to the UWE OneDrive first' }

    Write-Host '1/5 Python' -ForegroundColor Cyan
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

    Write-Host '2/5 DataHub code' -ForegroundColor Cyan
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

    Write-Host '3/5 Image data' -ForegroundColor Cyan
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

    Write-Host '4/5 FedAggHub and tests (several minutes the first time)' -ForegroundColor Cyan
    $env:PYTHONPATH = ''
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:E58_HUB = $hub
    $env:IMG_FED_PIN = $fed
    $env:CUDA_VISIBLE_DEVICES = '0'
    $env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
    $env:PYTHONHASHSEED = '0'
    $deps = Join-Path $env:TEMP ('IMG-GRID-' + [guid]::NewGuid().ToString('N'))
    & $python -B -m pip install --quiet --disable-pip-version-check --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'FedAggHub installation failed. Sign in to GitHub when asked, then run this again.' }
    $env:PYTHONPATH = $deps
    & $python -B -c 'import torch,numpy,fedagghub; assert torch.cuda.device_count()==1; print(torch.__version__,numpy.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA check failed' }
    & $python -B -m unittest test_image_attacks test_image_grid test_repeat_seeds test_placement
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
    $passed = Join-Path $base "IMG-GRID-tests-passed-$rev.txt"
    if (!(Test-Path -LiteralPath $passed)) {
        & $python -B -m unittest test_image_grid_worker
        if ($LASTEXITCODE -ne 0) { throw 'Worker tests failed' }
        Set-Content -LiteralPath $passed -Value $stamp
    }
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    Write-Host "SETUP OK $Pc $env:COMPUTERNAME" -ForegroundColor Green
    if ($SetupOnly) { return }

    Write-Host '5/5 Runs' -ForegroundColor Cyan
    $store = @{main='IMG-GRID-v1'; repeat='IMG-REPEAT-v1'; place='IMG-PLACE-v1'}[$Part]
    $run = @('run','--part',$Part,'--pc',$Pc,'--repo',$hub,'--root',$data,'--work',(Join-Path $base $store),
             '--cloud',(Join-Path $cloud ('PhD/MHFL-Security/E6-Images/' + @{main='Grid-v1'; repeat='Repeat-v1'; place='Place-v1'}[$Part])))
    if (Test-Path -LiteralPath 'D:/' -PathType Container) { $run += @('--backup',"D:/ResearchData/MHFL-Image-Backups/$store") }
    if ($Limit -gt 0) { $run += @('--limit',$Limit) }
    if ($DryRun) { & $python -B -u image_grid.py @run --dry-run; return }
    $others = 'ids_grid|ids_attacked|ids_tier_attacked|image_pilot|a1_homo192|a3_pilot_images|night192|image_e60'
    if (Get-StudyJobs $others) {
        Write-Host 'Another study job is running here. Leave this window open: the image grid starts by itself when that job ends.' -ForegroundColor Yellow
        while (Get-StudyJobs $others) { Start-Sleep -Seconds 60 }
        Start-Sleep -Seconds 60
    }
    $lock = [IO.File]::Open((Join-Path $base 'E60A-Images.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    & $python -B -u image_grid.py @run
    if ($LASTEXITCODE -ne 0) { throw 'Some runs failed. Run the same command again: finished runs are skipped.' }
    Write-Host "Nothing left to start on $Pc." -ForegroundColor Green
} finally {
    Pop-Location
    if ($lock) { $lock.Dispose() }
    if ($started) { Stop-Transcript }
}
