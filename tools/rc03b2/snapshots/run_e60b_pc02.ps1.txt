$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$results=Join-Path $HOME 'MHFL-results'
$src=Join-Path $results 'E60D1-Partitions-20261217-175847-376.zip'
$pin='011b5f48bbd376c2c2dd88d4fbe57eca03c1c9dffad3018e2bd8c48655e8862c'
$repo='D:\Research\DataHub-Images'
$root='D:\ResearchData\DataHub'
$py='D:\Research\DataHub\.venv\Scripts\python.exe'
$env:PYTHONPATH=Join-Path $HOME '.mhfl-envs\e56-dependencies'
$env:PYTHONHASHSEED='0'
$env:PYTHONDONTWRITEBYTECODE='1'
$out=Join-Path $results "E60D1B-$stamp"
if ((Get-FileHash -LiteralPath $src).Hash -ne $pin) {throw 'Stage A checksum mismatch'}
$prior=@(Get-ChildItem $results -File -Filter '*.zip' | Select-Object FullName,Length,LastWriteTimeUtc)
Write-Host "Stage A verified. Preserving $($prior.Count) archives. New output $out"
Push-Location $PSScriptRoot
try {
    & $py -B -m unittest test_e60d1 test_e60b_split -v
    if ($LASTEXITCODE) {throw 'Regression test failure'}
    & $py -B -u .\e60b_split.py --repo $repo --root $root --source $src --out $out | Tee-Object -FilePath "$out.log"
    $exitCode=$LASTEXITCODE
    if (!(Test-Path "$out.zip.sha256")) {throw 'Qualification incomplete'}
    $expected=((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]
    $hash=Get-FileHash "$out.zip"
    if ($hash.Hash -ne $expected) {throw 'Stage B hash mismatch'}
    $run=Get-Content "$out\run.json" -Raw | ConvertFrom-Json
    $rows=@(Import-Csv "$out\allocations.csv")
    if ($rows.Count -ne 16 -or $run.preprocessing.Count -ne 4) {throw 'Incomplete reports'}
    $run.preprocessing | Format-Table dataset,status,required_fit_rows,original_train_rows -AutoSize
    $rows | Format-Table dataset,seed,policy,min_size,max_size,mean_tv,missing_clients,shared_groups,allocation -AutoSize
    $hash | Format-List
    Write-Host "Preprocessing review required: $($run.review -join ', ')" -ForegroundColor Yellow
    Write-Host "Results $out"
    if ($exitCode) {throw 'Allocation review required'}
} finally {
    Pop-Location
    if ((Get-FileHash -LiteralPath $src).Hash -ne $pin) {throw 'Stage A changed'}
    foreach ($p in $prior) {
        $now=Get-Item -LiteralPath $p.FullName
        if ($now.Length -ne $p.Length -or $now.LastWriteTimeUtc -ne $p.LastWriteTimeUtc) {throw "Archive metadata changed $($p.FullName)"}
    }
    Write-Host 'Stage A SHA256 and previous archive metadata verified'
}
