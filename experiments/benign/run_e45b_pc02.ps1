param([string]$PythonExe='', [string]$Resume='', [switch]$Preflight)
$ErrorActionPreference='Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'PC02 only' }
$root='D:\ResearchData\DataHub'
$results=Join-Path $HOME 'MHFL-results'
$source=Join-Path $results 'E44-IDS-20261216-212846-843.zip'
$pin='05F1CA5BA3033C96050F72C25D4AB11A4B532BE4B17E4363A068C113DACE2722'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $pin) { throw 'E4 checksum mismatch' }
$dirty=git -C $PSScriptRoot status --porcelain --untracked-files=no
if ($LASTEXITCODE -or $dirty) { throw 'Check E4.5B tracked files' }
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$name="E45B-HSM-$stamp"
if ($Resume) {
    if ($Resume -notmatch '^E45B-HSM-\d{8}-\d{6}-\d{3}$') { throw 'Use the printed run directory name' }
    $name=$Resume
}
$out=Join-Path $results $name
$zip="$out.zip"
if (!$Resume -and ((Test-Path $out) -or (Test-Path $zip))) { throw 'Output exists' }
if ($Resume -and (Test-Path $zip) -and !(Test-Path "$zip.sha256")) { throw "Verify existing archive first" }
if (!(Test-Path $zip)) {
    $env:PYTHONDONTWRITEBYTECODE='1'
    $env:CUDA_VISIBLE_DEVICES='0'
    $env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
    $env:OMP_NUM_THREADS='1'
    $env:OPENBLAS_NUM_THREADS='1'
    $env:MKL_NUM_THREADS='1'
    $candidates=@($PythonExe)
    if ($env:VIRTUAL_ENV) { $candidates+=Join-Path $env:VIRTUAL_ENV 'Scripts\python.exe' }
    $candidates+=@("$HOME\MHFL-Security\.venv\Scripts\python.exe","$HOME\FedAggHub\.venv\Scripts\python.exe","$HOME\.venv\Scripts\python.exe")
    foreach ($base in @($HOME,"$HOME\.venvs","$HOME\.mhfl-envs","$HOME\MHFL-Security","$HOME\FedAggHub","$HOME\FA08C","D:\Research")) {
        if (Test-Path $base) {
            foreach ($dir in (Get-ChildItem $base -Force -Directory -ErrorAction SilentlyContinue)) {
                $candidates+=Join-Path $dir.FullName 'Scripts\python.exe'
                $candidates+=Join-Path $dir.FullName '.venv\Scripts\python.exe'
            }
        }
    }
    $probe=@'
import sys, zipfile, json, platform
try:
    with zipfile.ZipFile(sys.argv[1]) as z:
        ref=json.loads(z.read('run.json'))
    import numpy as np, torch, fedagghub
    from datahub.adapters.tabular import ton_iot_n5, five_g_nidd_n5
    actual=(platform.python_version(),np.__version__,str(torch.__version__),fedagghub.__version__)
    if actual!=tuple(ref[k] for k in ('python','numpy','torch','fedagghub')) or not torch.cuda.is_available():
        sys.exit(1)
    print('Matched E4',actual,torch.cuda.get_device_name(0))
except Exception:
    sys.exit(1)
'@
    $py=$null
    foreach ($candidate in ($candidates | Where-Object { $_ } | Select-Object -Unique)) {
        if ((Test-Path -LiteralPath $candidate -PathType Leaf) -and ($candidate -notmatch '^E:')) {
            & $candidate -c $probe $source
            if ($LASTEXITCODE -eq 0) { $py=$candidate; break }
        }
    }
    if (!$py) { throw 'No matching E4 environment. Pass -PythonExe with the original training python.exe path.' }
    Write-Host "Using $py"
    Push-Location $PSScriptRoot
    try {
        & $py -m unittest test_extend_hsm test_ids_matrix test_optimise test_clean_matrix test_gpu_clients -v
        if ($LASTEXITCODE) { throw 'CPU tests failed' }
        $options=@($out,'--root',$root,'--source',$source)
        if ($Resume) { $options+='--resume' }
        if ($Preflight) { $options+='--preflight' }
        Write-Host "Run directory $out"
        & $py -u .\extend_hsm.py @options | Tee-Object -FilePath "$out-$stamp.log"
        if ($LASTEXITCODE) { throw "Queue stopped. Preserve $out" }
        if ($Preflight) { Write-Host 'Preflight passed'; return }
    } finally { Pop-Location }
}
if (!(Test-Path $zip)) { throw 'No completed archive' }
if ((Get-FileHash -LiteralPath $source).Hash -ne $pin) { throw 'Previous archive changed' }
$hash=(Get-FileHash -LiteralPath $zip).Hash
$side="$zip.sha256"
if (!(Test-Path $side)) { Set-Content -LiteralPath $side -Value $hash -Encoding ascii }
if ((Get-Content $side -Raw).Trim() -ne $hash) { throw 'Archive mismatch' }
Write-Host "Local ZIP $zip SHA256 $hash"
Import-Csv (Join-Path $out 'comparison.csv') | Format-Table -AutoSize
if (!$env:OneDriveCommercial) { Write-Warning 'Local archive only. OneDriveCommercial unavailable.'; return }
$dest=Join-Path $env:OneDriveCommercial "MHFL-Security\experiments\ids\$env:COMPUTERNAME\$name"
New-Item -ItemType Directory -Path $dest -Force | Out-Null
foreach ($file in (@($zip,$side)+@(Get-ChildItem $results -Filter "$name-*.log" | ForEach-Object FullName))) {
    $target=Join-Path $dest (Split-Path $file -Leaf)
    if (!(Test-Path $target)) { [IO.File]::Copy($file,$target,$false) }
    if ((Get-FileHash $file).Hash -ne (Get-FileHash $target).Hash) { throw "Copy mismatch $target" }
}
Write-Host "Local OneDrive copies verified in $dest. Check remote sync separately."

