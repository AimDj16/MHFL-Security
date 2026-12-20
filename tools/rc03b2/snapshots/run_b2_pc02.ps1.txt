$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') {throw 'PC02 only'}
$repo='D:\Research\DataHub-Images'
$root='D:\ResearchData\DataHub'
$py='D:\Research\DataHub\.venv\Scripts\python.exe'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONHASHSEED='0'
$env:PYTHONPATH="$repo\src"
$res=Join-Path $HOME 'MHFL-results'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$out=Join-Path $res "E60D1B2-$stamp"
$stageA=Join-Path $res 'E60D1-Partitions-20261217-175847-376.zip'
$stageB=Join-Path $res 'E60D1B-20261217-181113-031.zip'
$prior=@(Get-ChildItem $res -File -Filter '*.zip' | Select-Object FullName,Length,LastWriteTimeUtc)
$roots=@($root)
$opts=@('--repo',$repo,'--root',$root,'--stage_a',$stageA,'--stage_b',$stageB,'--out',$out)
foreach ($v in (Get-Volume | Where-Object { $_.DriveLetter -and $_.FileSystemLabel -eq 'DATAHUB' })) {
    $path="$($v.DriveLetter):\DataHub"
    if (Test-Path -LiteralPath $path) {$roots+=$path; $opts+=@('--extra',$path)}
}
$missing=@()
foreach ($file in @('raw\ton-iot\network-subset-v1\train_test_network.csv','splits\ton-iot\hpa-v1\preprocessing_manifest.json','raw\5g-nidd\encoded-v1\Encoded.csv')) {
    $hits=@($roots | ForEach-Object { Join-Path $_ $file } | Where-Object {Test-Path -LiteralPath $_})
    if ($hits.Count) {Write-Host "Found $($hits -join ', ')"} else {$missing+=$file}
}
if ($missing.Count) {throw "Connect DATAHUB or recover missing files: $($missing -join ', ')"}
Push-Location $PSScriptRoot
try {
    & $py -B -c "import importlib.util,sys;sys.exit(0 if importlib.util.find_spec('pandas') else 1)"
    if ($LASTEXITCODE) {
        $pkg=Join-Path $HOME ".mhfl-envs\b2-$stamp"
        & $py -B -m pip install --only-binary=:all: --no-deps --target $pkg 'pandas==3.0.1' python-dateutil six tzdata
        if ($LASTEXITCODE) {throw 'Isolated pandas installation failed'}
        $env:PYTHONPATH="$repo\src;$pkg"
    }
    & $py -B -m unittest test_e60d1 test_e60b_split test_e60b2 -v
    if ($LASTEXITCODE) {throw 'Tests failed'}
    Write-Host "Output $out"
    & $py -B -u .\e60b2.py @opts | Tee-Object -FilePath "$out.log"
    $rc=$LASTEXITCODE
    if (!(Test-Path "$out.zip.sha256")) {throw 'Incomplete refit. Keep the log.'}
    $hash=Get-FileHash "$out.zip"
    if ($hash.Hash -ne ((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]) {throw 'ZIP mismatch'}
    (Get-Content "$out\run.json" -Raw | ConvertFrom-Json).reports | Format-Table -AutoSize
    $hash | Format-List
    if ($rc) {throw 'Review required. Keep the archive.'}
} finally {
    Pop-Location
    foreach ($item in $prior) {
        $now=Get-Item -LiteralPath $item.FullName
        if ($item.Length -ne $now.Length -or $item.LastWriteTimeUtc -ne $now.LastWriteTimeUtc) {throw "Changed archive metadata $($item.FullName)"}
    }
    Write-Host "Prior ZIP sizes and timestamps verified: $($prior.Count)"
}
