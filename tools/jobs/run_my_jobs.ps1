[CmdletBinding()]
param(
    [string]$Pc,
    [string]$Only,
    [string]$Python,
    [switch]$List,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
$code = (Resolve-Path "$PSScriptRoot/../..").Path
$map = @{
    'STU-CZC6237384'='PC01'; 'STU-CZC623738D'='PC02'; 'STU-CZC623738S'='PC03'; 'STU-CZC623738T'='PC04'
    'STU-CZC623737Z'='PC05'; 'STU-CZC6237388'='PC06'; 'STU-CZC623738R'='PC07'; 'STU-CZC623738L'='PC08'
    'STU-CZC623738N'='PC09'; 'STU-CZC6237385'='PC10'; 'STU-CZC623738F'='PC11'; 'STU-CZC623738J'='PC12'
    'STU-CZC6237382'='PC13'; 'STU-CZC623738C'='PC14'; 'STU-CZC623738B'='PC15'; 'STU-CZC623738Z'='PC16'
}
$all = @(Import-Csv -LiteralPath (Join-Path $PSScriptRoot 'JOBS-v1.csv'))
if ($List) {
    $all | Format-Table id,pc,kind,dataset,seed,condition,method,cell -AutoSize
    return
}
$detected = $map[$env:COMPUTERNAME]
if ($Pc) {
    if ($detected -and $Pc -ne $detected) { throw "You asked for $Pc but this computer is $detected ($env:COMPUTERNAME)" }
    $me = $Pc
} elseif ($detected) {
    $me = $detected
} else {
    $me = Read-Host "Computer $env:COMPUTERNAME is not registered. Which PC is this (PC01 to PC16)"
}
if ($me -notmatch '^PC(0[1-9]|1[0-6])$') { throw "Not a valid PC name: $me" }
$rev = (& git -C $code rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $rev -notmatch '^[a-f0-9]{40}$') { throw 'Not a git checkout' }
$dirty = & git -C $code status --porcelain --untracked-files=no
if ($dirty) { throw 'Use a clean MHFL-Security checkout' }
$mine = @($all | Where-Object { $_.pc -eq $me })
if ($Only) { $mine = @($mine | Where-Object { $_.id -eq $Only }) }
$cloud = Join-Path $HOME 'OneDrive - UWE Bristol/PhD/MHFL-Security'
function Test-Done($j) {
    if ($j.kind -eq 'image-pilot') {
        $name = "$($j.dataset)-$($j.seed)-HOMO-FedAvg-w8-$($j.cell)"
        $run = "A3-PILOT-IMG-$name"
        return (Test-Path -LiteralPath (Join-Path $cloud "E6-Images/A3-Pilot-Images/$name/$run.zip"))
    }
    $name = "IDS-ATK-$($j.dataset)-$($j.seed)-$($j.condition)-$($j.method)-$($j.cell)"
    if ($j.cell -eq 'clean') {
        # A clean control must come from this computer, so another PC's OneDrive copy does not count.
        return (Test-Path -LiteralPath (Join-Path $HOME "MHFL-results/$name.zip"))
    }
    return (Test-Path -LiteralPath (Join-Path $cloud "E6-IDS/Attacked-v1/$($j.dataset)-$($j.seed)/$name.zip"))
}
$base = Join-Path $HOME 'MHFL-results'
New-Item -Path $base -ItemType Directory -Force | Out-Null
$log = Join-Path $base ("JOBS-$me-" + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
$started = $false
$pythonArgs = @()
if ($Python) { $pythonArgs = @('-Python', $Python) }
try {
    Start-Transcript -Path $log -NoClobber
    $started = $true
    Write-Host "This computer is $me ($env:COMPUTERNAME). Revision $rev" -ForegroundColor Cyan
    if (!$mine) { Write-Host "No jobs are assigned to $me."; return }
    Write-Host "Jobs assigned to ${me}:"
    foreach ($j in $mine) {
        $state = if (Test-Done $j) { 'already done, will be skipped' } else { 'to run' }
        Write-Host ("  {0,-22} {1,-12} {2} {3} {4} {5} {6}  [{7}]" -f $j.id,$j.kind,$j.dataset,$j.seed,$j.condition,$j.method,$j.cell,$state)
    }
    if (!$Yes) {
        $answer = Read-Host "Run the jobs above on $me now? Type yes to continue"
        if ($answer -ne 'yes') { Write-Host 'Nothing was run.'; return }
    }
    $fixer = if ($Python) { $Python } else { 'D:/Research/DataHub/.venv/Scripts/python.exe' }
    & $fixer -B (Join-Path $code 'tools/ids/recover_names.py') $base (Join-Path $cloud 'E6-IDS/Attacked-v1') 'D:/ResearchData/MHFL-IDS-Backups'
    if ($LASTEXITCODE -ne 0) { throw 'Recovery of finished archives failed; nothing was removed' }
    foreach ($j in $mine) {
        if (Test-Done $j) { Write-Host "SKIP $($j.id): already done" -ForegroundColor Yellow; continue }
        Write-Host "START $($j.id)" -ForegroundColor Cyan
        if ($j.kind -eq 'image-pilot') {
            & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $code 'experiments/benign/run_a3_pilot_images.ps1') `
                -Revision $rev -Dataset $j.dataset -Seed ([int]$j.seed) -Cell $j.cell
        } elseif ($j.kind -eq 'ids') {
            & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $code 'experiments/benign/run_ids_attacked.ps1') `
                -Revision $rev -Dataset $j.dataset -Seed ([int]$j.seed) -Condition $j.condition -Method $j.method -Cell $j.cell @pythonArgs
        } else {
            throw "Unknown job kind: $($j.kind)"
        }
        if ($LASTEXITCODE -ne 0) { throw "Job $($j.id) stopped. Fix the cause and run this command again; finished jobs are skipped and partial work resumes." }
        Write-Host "DONE $($j.id)" -ForegroundColor Green
    }
    Write-Host "All jobs for $me finished." -ForegroundColor Green
} finally {
    if ($started) { Stop-Transcript }
    Write-Host "Transcript: $log"
}
