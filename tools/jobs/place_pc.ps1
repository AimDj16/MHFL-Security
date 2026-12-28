# PLACE-v1, the same command for PC01 to PC16, any time, also after a restart. Finished runs are skipped.
# PC01 to PC10 run IDS blocks; PC07 to PC16 run image blocks (PC07 to PC10 do both, IDS first). 120 runs in all.
$ErrorActionPreference = 'Continue'
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
$pc = $map[$env:COMPUTERNAME]
if (!$pc) { Write-Host "$env:COMPUTERNAME is not one of PC01 to PC16. Nothing started." -ForegroundColor Red; return }
$n = [int]$pc.Substring(2)
$jobs = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object CommandLine)
if ($jobs -match 'ids_grid|ids_attacked|image_grid') { Write-Host "$pc is already working. Nothing started." -ForegroundColor Yellow; return }
$commit = '3ec6c7540a27516917ae76314cb04a1d1d190f38'
$code = Join-Path $HOME 'MHFL-PLACE-3ec6c75'
if (!(Test-Path $code)) { git clone --quiet https://github.com/AimDj16/MHFL-Security.git $code }
git -C $code checkout --quiet $commit
if ((git -C $code rev-parse HEAD) -ne $commit) { Write-Host "Could not get $commit. Check GitHub and run this again." -ForegroundColor Red; return }
Write-Host "$pc  placement runs" -ForegroundColor Cyan
if ($n -le 10) { powershell -NoProfile -ExecutionPolicy Bypass -File "$code/experiments/benign/run_ids_grid.ps1" -Part place -Yes }
if ($n -ge 7) { powershell -NoProfile -ExecutionPolicy Bypass -File "$code/experiments/benign/run_image_grid.ps1" -Part place }
