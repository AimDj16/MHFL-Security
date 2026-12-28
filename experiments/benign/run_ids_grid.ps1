[CmdletBinding()]
param(
    [string]$As,
    [ValidateSet('main','boost','dcfl','http','repeat','place')][string]$Part = 'main',
    [int]$Limit = 0,
    [ValidateRange(1,4)][int]$Workers = 1,
    [switch]$DryRun,
    [switch]$Yes,
    [string]$Python
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
$pc = $map[$env:COMPUTERNAME]
if (!$pc) { throw "Unregistered workstation: $env:COMPUTERNAME" }
$rev = (& git -C $code rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $rev -notmatch '^[a-f0-9]{40}$') { throw 'Not a git checkout' }
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'Use a clean MHFL-Security checkout' }
if (!$Python) { $Python = 'D:/Research/DataHub/.venv/Scripts/python.exe' }
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python not found: $Python" }
$root = Join-Path $HOME 'MHFL-results'
$common = @('run','--pc',$pc,'--part',$Part,'--root',$root,'--backup',('D:/ResearchData/MHFL-IDS-Backups/' + @{main='IDS-GRID-v1'; boost='IDS-BOOST-v1'; dcfl='IDS-DCFL-V0-v1'; http='IDS-HTTPFLOOD-v1'; repeat='IDS-REPEAT-v1'; place='IDS-PLACE-v1'}[$Part]))
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS'
if (Test-Path -LiteralPath $cloud -PathType Container) {
    $common += @('--cloud',(Join-Path $cloud @{main='Grid-v1'; boost='Boost-v1'; dcfl='DcflV0-v1'; http='HttpFlood-v1'; repeat='Repeat-v1'; place='Place-v1'}[$Part]))
} else {
    Write-Host 'OneDrive folder not found. Results stay on this PC and D: and can be copied later.' -ForegroundColor Yellow
}
if ($As) { $common += @('--as',$As) }
$common += @('--workers',$Workers)
if ($Limit -gt 0) { $common += @('--limit',$Limit) }
Push-Location $PSScriptRoot
$started = $false
$lock = $null
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    Write-Host "IDS grid on $pc ($env:COMPUTERNAME), revision $rev" -ForegroundColor Cyan
    $preview = @(& $Python -B -u ids_grid.py @common --dry-run)
    if ($LASTEXITCODE -ne 0) { throw 'The plan could not be read' }
    $preview | Select-Object -First 12 | ForEach-Object { Write-Host $_ }
    if ($DryRun) { return }
    if (!$Yes) {
        $answer = Read-Host "Start these runs on $pc now? Type yes to continue"
        if ($answer -ne 'yes') { Write-Host 'Nothing was run.'; return }
    }
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $code 'tools/jobs/check_ready.ps1') -Python $Python -Fix
    if ($LASTEXITCODE -ne 0) { throw 'This PC is not ready. Fix the red lines above, then run the same command again.' }
    $lock = [IO.File]::Open((Join-Path $root 'IDS-attacks.queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    $log = Join-Path $root ("IDS-GRID-$pc-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
    Start-Transcript -Path $log -NoClobber
    $started = $true
    $active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'") | Where-Object {
        $_.CommandLine -match 'ids_grid|image_grid|a1_homo192|a3_pilot_images|night192|image_e60|ids_attacked|e60hi|clean_matrix|ids_matrix|tier_matrix'
    }
    if ($active) {
        $active | Select-Object ProcessId,Name,CreationDate | Format-Table -AutoSize
        throw 'Another study job is active on this computer'
    }
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONHASHSEED = '0'
    $fed = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
    $deps = Join-Path $env:TEMP ("IDS-GRID-"+[guid]::NewGuid().ToString('N'))
    & $Python -B -m pip install --quiet --target $deps --no-deps "git+https://github.com/AimDj16/FedAggHub.git@$fed" threadpoolctl==3.6.0
    if ($LASTEXITCODE -ne 0) { throw 'Pinned FedAggHub installation failed' }
    $env:PYTHONPATH = $deps
    & $Python -B -c 'import torch,numpy,fedagghub,sys; assert torch.cuda.device_count()==1; print(sys.version.split()[0],numpy.__version__,torch.__version__,fedagghub.__version__,torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'CUDA or FedAggHub dependency check failed' }
    & $Python -B -m unittest test_unified_attacks test_ids_attacked test_ids_tier_attacked test_ids_grid test_ids_grid_training test_boosting test_dcfl_label_free test_repeat_seeds test_placement
    if ($LASTEXITCODE -ne 0) { throw 'Worker tests failed' }
    & $Python -B -u ids_grid.py @common
    if ($LASTEXITCODE -ne 0) { throw 'Some runs failed. Run the same command again: finished runs are skipped and failed ones are retried.' }
    Write-Host "All unlocked runs of this share are finished." -ForegroundColor Green
} finally {
    Pop-Location
    if ($lock) { $lock.Dispose() }
    if ($started) { Stop-Transcript }
}
