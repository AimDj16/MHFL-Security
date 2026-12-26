# Leave this open in the lab. It waits for new runs and starts them by itself, once this PC is free.
# Every few minutes it pulls the branch. It starts tools/jobs/start_pc.ps1 only if that file has changed since this
# window was opened and no study run is working here. With -Now it also starts once without a change, when this PC is free. Other pushes start nothing. It ends by itself after 20 hours.
param([double]$Hours = 20, [int]$Seconds = 300, [switch]$Now, [string]$Repo = (Resolve-Path "$PSScriptRoot/../..").Path)
$ErrorActionPreference = 'Continue'
function Get-Version { (& git -C $Repo rev-parse 'HEAD:tools/jobs/start_pc.ps1' | Out-String).Trim() }
function Test-Busy { [bool](@(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'") | Where-Object { $_.CommandLine -match 'image_grid|ids_grid|ids_attacked|ids_tier_attacked' }) }
try {   # keep the PC awake while this window waits
    Add-Type -Name Power -Namespace Mhfl -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
    [void][Mhfl.Power]::SetThreadExecutionState([uint32]2147483649)
} catch { Write-Host 'Could not switch off sleep mode. The PC may sleep when it is idle.' -ForegroundColor Yellow }
$seen = Get-Version
if ($seen -notmatch '^[a-f0-9]{40}$') { Write-Host "No start_pc.ps1 in $Repo" -ForegroundColor Red; exit 1 }
$end = (Get-Date).AddHours($Hours)
Write-Host "WAITING on $env:COMPUTERNAME until $($end.ToString('dd MMM HH:mm')). Leave this window open. Runs that are working now are not touched." -ForegroundColor Green
$told = $false
if ($Now) { $seen = '' }
while ((Get-Date) -lt $end) {
    Start-Sleep -Seconds $Seconds
    & git -C $Repo pull --quiet --ff-only
    $version = Get-Version
    if ($version -notmatch '^[a-f0-9]{40}$' -or $version -eq $seen) { continue }
    if (Test-Busy) {
        if (!$told) { Write-Host "$(Get-Date -Format 'HH:mm') New runs are ready. They start when the run working here ends." -ForegroundColor Cyan; $told = $true }
        continue
    }
    Write-Host "$(Get-Date -Format 'HH:mm') Starting the new runs" -ForegroundColor Cyan
    $seen = $version; $told = $false
    & (Get-Process -Id $PID).Path -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Repo 'tools/jobs/start_pc.ps1')
    Write-Host "$(Get-Date -Format 'HH:mm') Done. Waiting again." -ForegroundColor Green
}
Write-Host 'The waiting time is over.'
