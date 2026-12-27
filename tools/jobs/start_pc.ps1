# The same command for every PC, any time, also after a restart. It works out what this PC still has to do:
#   PC01 to PC16: main IDS runs, boosted IDS runs, DC-FL without validation (12 PCs), HTTPFlood runs, five new seeds (REPEAT-v1), then
#   the images of the new seeds.   Other PCs: images of the new seeds. The main image grid is complete (1720 of 1720).
# Finished runs are skipped and interrupted ones continue. If this PC is already working, nothing is started.
$ErrorActionPreference = 'Continue'
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
# Runs confirmed as collapsed (IDS-COLLAPSE-v1.json). They never finish and are not tried again.
$collapsed = @{ PC01=3; PC02=2; PC03=1; PC04=2; PC05=2; PC16=1 }
# DC-FL without validation (IDS-DCFL-V0-v1): runs per PC. PC08 has one run fewer: ToN-IoT, seed 42, HSM, sign flip 30
# stopped four times in round 40 (weights out of control, evidence in E6-IDS/Collapsed-DCFL-V0-v1). It is not tried again.
$dcfl = @{ PC01=8; PC03=8; PC04=8; PC06=8; PC07=4; PC08=3; PC09=8; PC11=8; PC12=8; PC14=8; PC15=4; PC16=4 }
# Five new seeds (REPEAT-v1): IDS runs per PC, whole blocks.
$rep = @{ PC01=16; PC02=16; PC03=15; PC04=15; PC05=19; PC06=19; PC07=19; PC08=20; PC09=15; PC10=15; PC11=19; PC12=19; PC13=19; PC14=24; PC15=22; PC16=18 }
$pc = $map[$env:COMPUTERNAME]
$name = if ($pc) { $pc } else { $env:COMPUTERNAME }
$results = Join-Path $HOME 'MHFL-results'
function Count-Results($folder) { @(Get-ChildItem (Join-Path $results $folder) -Filter 'IDS-ATK-*-results.zip' -ErrorAction SilentlyContinue).Count }
function Start-Part($folder, $commit, $script, $more) {
    $code = Join-Path $HOME $folder
    if (!(Test-Path $code)) { git clone --quiet https://github.com/AimDj16/MHFL-Security.git $code }
    git -C $code checkout --quiet $commit
    if ((git -C $code rev-parse HEAD) -ne $commit) { Write-Host "Could not get $commit. Check GitHub and run this again." -ForegroundColor Red; return }
    powershell -NoProfile -ExecutionPolicy Bypass -File "$code/experiments/benign/$script" @more
}
$main = $boost = $free = $http = $new = $false
if ($pc) {
    $m = Count-Results 'IDS-GRID-v1'; $b = Count-Results 'IDS-BOOST-v1'
    $main = $m -lt 120 - [int]$collapsed[$pc]
    $boost = $b -lt 10
    $v = Count-Results 'IDS-DCFL-V0-v1'; $free = $v -lt [int]$dcfl[$pc]
    $h = Count-Results 'IDS-HTTPFLOOD-v1'; $http = $h -lt 10
    $n = Count-Results 'IDS-REPEAT-v1'; $new = $n -lt [int]$rep[$pc]
    Write-Host "$name  main IDS $m/120, collapsed $([int]$collapsed[$pc]), boosted IDS $b/10, DC-FL without validation $v/$([int]$dcfl[$pc]), HTTPFlood $h/10, new seeds $n/$([int]$rep[$pc])" -ForegroundColor Cyan
} else { Write-Host "$name  images only" -ForegroundColor Cyan }
$jobs = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object CommandLine)
if ($jobs -match 'ids_grid|ids_attacked') { Write-Host 'IDS runs are working here. Nothing started. Run this again when they end.' -ForegroundColor Yellow; return }
if ($jobs -match 'image_grid') {
    if ($main -or $boost -or $free) { Write-Host 'Images are working here but IDS runs are missing. Press Ctrl+C in the image window, then run this again.' -ForegroundColor Red }
    elseif ($http -or $new) { Write-Host 'Images are working here. Let them finish. The other IDS runs come after them.' -ForegroundColor Yellow }
    else { Write-Host 'Images are working here. Nothing to do.' -ForegroundColor Green }
    return
}
if ($main) { Start-Part 'MHFL-c2d08b4' 'c2d08b462c1f53d955374ded55e15c9d450026e5' 'run_ids_grid.ps1' @('-Yes') }
if ($boost) { Start-Part 'MHFL-BOOST-2a5d5dc' '2a5d5dc384e71ad1dec7b20dec2c6f09a83c5340' 'run_ids_grid.ps1' @('-Part','boost','-Yes') }
if ($free) { Start-Part 'MHFL-64fd818' '64fd81835904397b999f70adc618a77e601b35f1' 'run_ids_grid.ps1' @('-Part','dcfl','-Yes') }
if ($http) { Start-Part 'MHFL-HTTP-3a5bc02' '3a5bc02837a69a32975e8f334feac2e20e7cd62c' 'run_ids_grid.ps1' @('-Part','http','-Yes') }
if ($new) { Start-Part 'MHFL-REPEAT-1ceb224' '1ceb224ff2a296db9ebd45fd47f7374d549746f5' 'run_ids_grid.ps1' @('-Part','repeat','-Yes') }
Start-Part 'MHFL-REPEAT-1ceb224' '1ceb224ff2a296db9ebd45fd47f7374d549746f5' 'run_image_grid.ps1' @('-Part','repeat')
