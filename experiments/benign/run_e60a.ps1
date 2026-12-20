param(
    [string]$Resume = '',
    [string]$PythonExe = (Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe')
)
$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'Use PC02' }
$results = Join-Path $HOME 'MHFL-results'
$archive = Join-Path $results 'E4-Optimisation-20261216-171602.zip'
$pin = '7B75BC93C10DEF188DC93668B06CEA09BF0657BA66FDF1E0333F717898C705F0'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $pin) { throw 'E4 checksum mismatch' }
foreach ($path in @($PythonExe, 'D:\ResearchData\DataHub\processed\ton-iot\hpa-v1-r0-n5-float32-v1\manifest.json',
    'D:\ResearchData\DataHub\processed\5g-nidd\balanced-1301-drop-seq-tcp-n5-float32-v1\manifest.json')) {
    if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing $path" }
}
$dirty = git -C $PSScriptRoot status --porcelain
if ($LASTEXITCODE -or $dirty) { throw 'Use a clean E6.0A checkout' }
$name = 'E60A-IDS-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
if ($Resume) {
    if ($Resume -notmatch '^E60A-IDS-\d{8}-\d{6}-\d{3}$') { throw 'Supply the run folder name only' }
    $name = $Resume
}
$out = Join-Path $results $name
if ((Test-Path "$out.zip") -or (!$Resume -and (Test-Path $out))) { throw 'Output exists' }
if ($Resume -and !(Test-Path (Join-Path $out 'run.json'))) { throw 'Missing resume metadata' }
if ((Get-PSDrive C).Free -lt 8GB) { throw 'Allow 8 GB free for checkpoints and verified ZIP' }
$env:CUDA_VISIBLE_DEVICES = '0'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$log = "$out-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff').log"
$timer = [Diagnostics.Stopwatch]::StartNew()
Push-Location $PSScriptRoot
try {
    Write-Host "PC02 E6.0A | Run $name | 16 new controls, 8 E4 references"
    Get-Content .\E60A.md -Encoding UTF8
    & $PythonExe -B -m unittest test_e60a test_ids_matrix test_gpu_clients test_clean_matrix test_epoch_two test_optimise -v
    if ($LASTEXITCODE) { throw 'Regression tests failed' }
    $options = @($out)
    if ($Resume) { $options += '--resume' }
    & $PythonExe -B -u .\e60a.py @options | Tee-Object -FilePath $log
    if ($LASTEXITCODE) { throw "E6.0A stopped. Preserve $out and inspect the traceback." }
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $pin) { throw 'E4 changed' }
    $rows = @(Import-Csv (Join-Path $out 'comparison.csv'))
    if ($rows.Count -ne 24) { throw 'Missing comparisons' }
    $rows | Format-Table reference,left,right,status,max_abs,prediction_changes,delta_pp,decision -AutoSize
    Get-FileHash -LiteralPath "$out.zip" -Algorithm SHA256 | Format-List
    Write-Host "Queue complete. Decisions require review. Time $($timer.Elapsed)"
    Write-Host "Log $log"
} finally {
    Pop-Location
}
