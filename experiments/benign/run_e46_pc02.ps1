$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'PC02 only' }
$py = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$root = Join-Path $HOME 'MHFL-results'
Push-Location $PSScriptRoot
try {
    & $py -B -m unittest test_freeze_ids -v
    if ($LASTEXITCODE) { throw 'E4.6 regression tests failed' }
    $lines = & $py -B -u freeze_ids.py $root | ForEach-Object { Write-Host $_; $_ }
    if ($LASTEXITCODE) { throw 'E4.6 verification failed' }
    $zip = $lines[-1]
    $out = $zip.Substring(0,$zip.Length - 4)
    $side = "$zip.sha256"
    if ((Get-FileHash -LiteralPath $zip).Hash -ne (Get-Content -LiteralPath $side -Raw).Trim()) {
        throw 'Local checksum mismatch'
    }
    foreach ($file in @('primary_means.csv','sensitivity_means.csv')) {
        Write-Host $file
        Import-Csv (Join-Path $out $file) | Format-Table dataset,mode,method,accuracy,macro_f1,sd32,worst_f1,delta_pp,gain_pp -AutoSize
    }
    Write-Host "Local results verified $zip"
    if (!$env:OneDriveCommercial) { Write-Warning 'OneDriveCommercial unavailable. Local results only.'; return }
    $name = Split-Path $out -Leaf
    $dest = Join-Path $env:OneDriveCommercial "MHFL-Security\experiments\ids\$env:COMPUTERNAME\$name"
    New-Item -ItemType Directory -Path $dest -Force | Out-Null
    foreach ($file in @($zip,$side)) {
        $target = Join-Path $dest (Split-Path $file -Leaf)
        [IO.File]::Copy($file,$target,$false)
        if ((Get-FileHash $file).Hash -ne (Get-FileHash $target).Hash) { throw "Copy mismatch $target" }
    }
    Write-Host "Local OneDrive copies verified in $dest. Check remote sync separately."
} finally { Pop-Location }
