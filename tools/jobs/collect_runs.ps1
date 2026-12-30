# Copies the results file of every run (IDS and images) from OneDrive into one folder. Nothing is moved or deleted.
# Run it on one PC only. It can be stopped and started again: files that are already there are skipped.
param(
    [string]$Source = (Join-Path $HOME 'OneDrive - UWE Bristol/PhD/MHFL-Security'),
    [string]$Target,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
if (!$Target) { $Target = if (Test-Path 'D:/') { 'D:/ResearchData/MHFL-All-Runs' } else { Join-Path $HOME 'MHFL-All-Runs' } }
if (!(Test-Path -LiteralPath $Source)) { Write-Host "OneDrive folder not found: $Source" -ForegroundColor Red; return }
$parts = @(
    @('E6-IDS/Grid-v1', 1908), @('E6-IDS/Boost-v1', 160), @('E6-IDS/HttpFlood-v1', 160), @('E6-IDS/DcflV0-v1', 79),
    @('E6-IDS/Repeat-v1', 285), @('E6-IDS/Place-v1', 60),
    @('E6-Images/Grid-v1', 1720), @('E6-Images/Repeat-v1', 290), @('E6-Images/Place-v1', 60)
)
$plan = @{}
foreach ($p in $parts) {
    $folder, $expected = $p
    $base = Join-Path $Source $folder
    $best = @{}
    if (Test-Path -LiteralPath $base) {
        foreach ($f in Get-ChildItem -LiteralPath $base -Recurse -File -Filter '*-results*.zip') {
            # Two PCs may have finished the same run: the second file has 12 extra characters. One file per run is enough.
            if ($f.Name -notmatch '^((?:IDS-ATK|IMG-GRID)-.+)-results(-[0-9a-f]{12})?\.zip$') { continue }
            $run = $Matches[1]
            if (!$best.ContainsKey($run) -or $f.Name.Length -lt $best[$run].Name.Length) { $best[$run] = $f }
        }
    }
    $colour = if ($best.Count -eq $expected) { 'Green' } else { 'Yellow' }
    Write-Host ("{0,-22} {1,5} of {2} files" -f $folder, $best.Count, $expected) -ForegroundColor $colour
    foreach ($run in $best.Keys) {
        # The benign runs of the class-ownership part have the same names as those of the main grid.
        $new = if ($folder -like '*Place-v1' -and $run -like '*-clean') { "$run-PLACE-results.zip" } else { "$run-results.zip" }
        if ($plan.ContainsKey($new)) { throw "Two runs would get the same name: $new" }
        $plan[$new] = [pscustomobject]@{ file = $new; from = $folder; path = $best[$run].FullName; bytes = $best[$run].Length
            online = [bool]([int]$best[$run].Attributes -band 0x400000) }
    }
}
$left = @($plan.Values | Where-Object { $t = Join-Path $Target $_.file; !(Test-Path -LiteralPath $t) -or (Get-Item -LiteralPath $t).Length -ne $_.bytes } | Sort-Object file)
$need = ($left | Measure-Object bytes -Sum).Sum / 1GB
Write-Host ("Total {0} of 4722 files. To copy: {1} files, {2:N1} GB" -f $plan.Count, $left.Count, $need) -ForegroundColor Cyan
Write-Host "Into: $Target" -ForegroundColor Cyan
if (!$left.Count) { Write-Host 'Nothing left to copy.' -ForegroundColor Green; return }
New-Item -ItemType Directory -Force -Path $Target | Out-Null
$free = (New-Object IO.DriveInfo ((Resolve-Path -LiteralPath $Target).Path)).AvailableFreeSpace / 1GB
Write-Host ("Free space there: {0:N0} GB" -f $free)
if ($free -lt $need + 5) { Write-Host 'Not enough free space. Nothing was copied.' -ForegroundColor Red; return }
$web = @($left | Where-Object online)
if ($web.Count) {
    $webGB = ($web | Measure-Object bytes -Sum).Sum / 1GB
    $homeFree = (New-Object IO.DriveInfo $HOME).AvailableFreeSpace / 1GB
    Write-Host ("{0} files ({1:N1} GB) are only online, so OneDrive downloads them first to the drive it uses (free: {2:N0} GB)" -f $web.Count, $webGB, $homeFree) -ForegroundColor Yellow
    if ($homeFree -lt $webGB + 5) { Write-Host 'Not enough free space for that download. Nothing was copied.' -ForegroundColor Red; return }
}
if (!$Yes -and (Read-Host 'Copy now? Type yes') -ne 'yes') { Write-Host 'Nothing was copied.'; return }
$n = 0; $bad = @(); $unchecked = 0
foreach ($r in $left) {
    $n++
    $to = Join-Path $Target $r.file
    try {
        Copy-Item -LiteralPath $r.path -Destination "$to.partial" -Force
        if (Test-Path -LiteralPath "$($r.path).sha256") {
            $want = (Get-Content -LiteralPath "$($r.path).sha256" -Raw).Trim()
            if ((Get-FileHash -LiteralPath "$to.partial" -Algorithm SHA256).Hash -ne $want) { throw 'the copy differs from the original' }
        } else { $unchecked++ }
        Move-Item -LiteralPath "$to.partial" -Destination $to -Force
    } catch {
        $bad += "$($r.file): $($_.Exception.Message)"
        Remove-Item -LiteralPath "$to.partial" -Force -ErrorAction SilentlyContinue
    }
    if ($n % 100 -eq 0) { Write-Host "  $n of $($left.Count)" }
}
$plan.Values | Where-Object { Test-Path -LiteralPath (Join-Path $Target $_.file) } | Sort-Object file | Select-Object file, from, bytes | Export-Csv -LiteralPath (Join-Path $Target 'list_of_files.csv') -NoTypeInformation -Encoding UTF8
$have = @(Get-ChildItem -LiteralPath $Target -Filter '*-results.zip').Count
Write-Host "In the folder now: $have files. Problems: $($bad.Count). Copied without a checksum to compare: $unchecked" -ForegroundColor $(if ($bad.Count) { 'Yellow' } else { 'Green' })
$bad | Select-Object -First 20 | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
if ($bad.Count) { Write-Host 'Run the same command again to retry these.' }
