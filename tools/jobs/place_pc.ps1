# PLACE-v1, the same command for every PC, any time, also after a restart. Finished runs are skipped.
# PC01 to PC10 run their IDS block (6 runs). Then every PC works on the 60 image runs: PC07 to PC16 their own block
# first, and any PC without own work helps the others. Claims in OneDrive keep two PCs from taking the same run.
# IDS runs use 3ec6c75. Image runs started from here use the next commit, which only changes who takes which run.
$ErrorActionPreference = 'Continue'
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
$pc = $map[$env:COMPUTERNAME]
$n = if ($pc) { [int]$pc.Substring(2) } else { 0 }        # 0: PC17 to PC24, images only
if (!$pc) { $pc = $env:COMPUTERNAME }
$jobs = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object CommandLine)
if ($jobs -match 'ids_grid|ids_attacked|image_grid') { Write-Host "$pc is already working. Nothing started." -ForegroundColor Yellow; return }
function Start-Part($commit, $script, $more) {
    $code = Join-Path $HOME ('MHFL-PLACE-' + $commit.Substring(0,7))
    if (!(Test-Path $code)) { git clone --quiet https://github.com/AimDj16/MHFL-Security.git $code }
    git -C $code checkout --quiet $commit
    if ((git -C $code rev-parse HEAD) -ne $commit) { Write-Host "Could not get $commit. Check GitHub and run this again." -ForegroundColor Red; return }
    powershell -NoProfile -ExecutionPolicy Bypass -File "$code/experiments/benign/$script" @more
}
function Count-Ids { @(Get-ChildItem (Join-Path $HOME 'MHFL-results/IDS-PLACE-v1') -Filter 'IDS-ATK-*-results.zip' -ErrorAction SilentlyContinue).Count }
Write-Host "$pc  placement runs" -ForegroundColor Cyan
if ($n -ge 1 -and $n -le 10) {
    if ((Count-Ids) -lt 6) { Start-Part '3ec6c7540a27516917ae76314cb04a1d1d190f38' 'run_ids_grid.ps1' @('-Part','place','-Yes') }
    Write-Host "$pc  IDS runs finished: $(Count-Ids) of 6" -ForegroundColor Cyan
}
Start-Part '3faa046cf581bbb1d0673fbd9fea61915a73ccd6' 'run_image_grid.ps1' @('-Part','place')
