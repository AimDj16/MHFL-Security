$base = Join-Path $HOME 'MHFL-results'
Get-ChildItem $base -Directory -Filter 'Images192-v1-PC??' | ForEach-Object {
    $root = $_.FullName
    $total = 0
    $expected = if ($_.Name -match 'PC0[13]$') { 1544 } else { 772 }
    $list = foreach ($dir in Get-ChildItem -LiteralPath $root -Directory) {
        $files = @(Get-ChildItem -LiteralPath $dir.FullName -File -Filter 'round-*.npz' | Sort-Object Name)
        $total += $files.Count
        if ($files.Count) {
            [pscustomobject]@{Experiment=$dir.Name; Records=$files.Count; Latest=$files[-1].Name; Updated=$files[-1].LastWriteTime}
        }
    }
    $list | Format-Table -AutoSize
    Write-Host "$total / $expected checkpoints present. Counts alone do not verify completion."
    if (Test-Path "$root.zip.sha256") {
        $hash = (Get-FileHash -LiteralPath "$root.zip" -Algorithm SHA256).Hash
        if ($hash -ne (Get-Content "$root.zip.sha256" -Raw).Trim()) { throw 'ZIP mismatch' }
        Write-Host "Verified $root.zip $hash"
    }
}
Get-ChildItem $base -File -Filter 'Images192-v1-PC*.log' | Sort-Object LastWriteTime -Descending |
    Select-Object -First 1 | ForEach-Object { Get-Content -LiteralPath $_.FullName -Tail 12 }
