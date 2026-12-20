$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'PC02 only' }
$py = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$res = Join-Path $HOME 'MHFL-results'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$out = Join-Path $res "E60J-$stamp"
$pkg = Join-Path $HOME ".mhfl-envs\e60j-$stamp"
$pin = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$env:CUDA_VISIBLE_DEVICES = '0'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONPATH = ''
$lock = [IO.File]::Open((Join-Path $res 'E60G.lock'),'OpenOrCreate','ReadWrite','None')
Push-Location $PSScriptRoot
try {
    $dirty = git status --porcelain
    if ($LASTEXITCODE -or $dirty) { throw 'Use a clean checkout' }
    if (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
        $_.CommandLine -match '(e60j|e60hi|e60g|client_matrix|tier_matrix|evidence)\.py'
    }) { throw 'PC02 training or replay already active' }
    if ((Test-Path $pkg) -or (Test-Path $out) -or (Test-Path "$out.zip") -or (Test-Path "$out.zip.sha256")) {
        throw 'Existing path. Start a fresh audit.'
    }
    Write-Host "E6.0-J | 24 clean blocks | output $out" -ForegroundColor Cyan
    $base = & $py -B -c "import fedagghub as f,pathlib; assert f.__version__=='0.1.0.dev8'; print(pathlib.Path(f.__file__).parent)"
    if ($LASTEXITCODE) { throw 'Expected the original PC02 dev8 environment' }
    & $py -m pip install --no-deps --target $pkg "git+https://github.com/AimDj16/FedAggHub.git@$pin"
    if ($LASTEXITCODE) { throw 'Isolated FedAggHub installation failed' }
    $env:PYTHONPATH = $pkg
    & $py -B -c "import fedagghub as f,pathlib,sys,torch; assert f.__version__=='0.1.0.dev9' and pathlib.Path(f.__file__).is_relative_to(sys.argv[1]); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))" $pkg
    if ($LASTEXITCODE) { throw 'FedAggHub or CUDA mismatch' }
    foreach ($file in 'averaging.py','heterofl.py','fedrolex.py','mapping.py','backends\numpy.py','core\contracts.py') {
        $a = Get-Content -LiteralPath (Join-Path $base $file) -Raw
        $b = Get-Content -LiteralPath (Join-Path $pkg "fedagghub\$file") -Raw
        if ($a.Replace("`r`n","`n") -cne $b.Replace("`r`n","`n")) { throw "Backend drift $file" }
    }
    & $py -B -m unittest test_e60j -v
    if ($LASTEXITCODE) { throw 'Audit tests failed' }
    & $py -B -u .\e60j.py $out
    if ($LASTEXITCODE) { throw "Audit incomplete. Inspect $out" }
    $hash = Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256
    if ($hash.Hash -ne ((Get-Content -LiteralPath "$out.zip.sha256" -Raw) -split '\s+')[0]) {
        throw 'Archive checksum mismatch'
    }
    Import-Csv "$out\summary.csv" | Format-Table -AutoSize
    $hash | Format-List
    Write-Host 'E6.0-J complete. DIFFERENCE means further review is needed.' -ForegroundColor Cyan
} finally {
    Pop-Location
    $lock.Dispose()
}
