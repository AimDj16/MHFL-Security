param([string]$Resume='')
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'PC02 only' }
$py=Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$res=Join-Path $HOME 'MHFL-results'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E60HI-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E60HI-\d{8}-\d{6}-\d{3}$') { throw 'Invalid resume name' }
    $name=$Resume
}
$out=Join-Path $res $name
if ((Test-Path "$out.zip") -or (Test-Path "$out.zip.sha256")) { throw 'Completed archive exists' }
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH=''
$pkg=Join-Path $HOME ".mhfl-envs\e60hi-$stamp"
$pin='2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$lock=[System.IO.File]::Open((Join-Path $res 'E60G.lock'),'OpenOrCreate','ReadWrite','None')
Push-Location $PSScriptRoot
try {
    $dirty=git status --porcelain
    if ($LASTEXITCODE -or $dirty) {throw 'Use a clean checkout'}
    if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
        $_.CommandLine -match '(e60hi|e60g|client_matrix|tier_matrix|evidence)\.py'
    }) {throw 'PC02 training or replay process active'}
    foreach ($archive in 'E60E-Full-20261218-141226-003.zip','E60G-20261218-142631-667.zip') {
        if (!(Test-Path (Join-Path $res $archive))) {throw "Missing $archive"}
    }
    if ($Resume) {
        if (!(Test-Path "$out\run.json")) {throw 'No E60HI manifest'}
    } else {
        New-Item -ItemType Directory -Path $out | Out-Null
    }
    Write-Host "Run directory $out"
    & $py -B -m unittest test_e60g test_e60hi test_client_matrix test_ids_matrix test_client_homo -v
    if ($LASTEXITCODE) {throw 'Base tests failed'}
    & $py -B -c "import fedagghub as f; assert f.__version__=='0.1.0.dev8',f.__version__"
    if ($LASTEXITCODE) {throw 'Expected original PC02 dev8 environment'}
    if (Test-Path $pkg) {throw 'Dependency path exists'}
    & $py -m pip install --no-deps --target $pkg "git+https://github.com/AimDj16/FedAggHub.git@$pin"
    if ($LASTEXITCODE) {throw 'Isolated dev9 installation failed'}
    $env:PYTHONPATH=$pkg
    & $py -B -c "import fedagghub as f,sys,pathlib; assert f.__version__=='0.1.0.dev9' and pathlib.Path(f.__file__).is_relative_to(sys.argv[1])" $pkg
    if ($LASTEXITCODE) {throw 'Unexpected dev9 installation'}
    & $py -B -m unittest test_evidence test_tier_matrix -v
    if ($LASTEXITCODE) {throw 'Tier or evidence tests failed'}
    foreach ($step in 'gate8','gate9','extend8','extend9','export9') {
        $version=$step.Substring($step.Length-1)
        $phase=$step.Substring(0,$step.Length-1)
        $env:PYTHONPATH=if ($version -eq '9') {$pkg} else {''}
        Write-Host "=== E6.0-H/I $step ==="
        & $py -B -u .\e60hi.py $out $phase $version | Tee-Object -FilePath "$out-$stamp-$step.log"
        if ($LASTEXITCODE) {throw "Stopped in $step. Preserve $out and logs."}
    }
    $hash=Get-FileHash "$out.zip" -Algorithm SHA256
    if ($hash.Hash -ne ((Get-Content "$out.zip.sha256" -Raw).Trim() -split '\s+')[0]) {throw 'Archive mismatch'}
    $rows=@(Import-Csv "$out\summary.csv")
    if ($rows.Count -ne 48) {throw 'Incomplete summary'}
    $means=@(Import-Csv "$out\means.csv")
    if ($means.Count -ne 24) {throw 'Missing paired conditions'}
    $means | Format-Table dataset,method,condition,mean192,mean256,gain_pp -AutoSize
    Write-Host "PASS E6.0-I verified clean reference $out.zip" -ForegroundColor Green
    $hash | Format-List
} finally {
    $lock.Dispose()
    Pop-Location
}
