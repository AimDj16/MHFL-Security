param([string]$Resume = '')
$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC6237384') { throw 'PC01 only' }
$repo = 'D:\Research\DataHub'
$root = 'D:\ResearchData\DataHub'
$python = Join-Path $repo '.venv\Scripts\python.exe'
$pin = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
$fa = '6e49f2cc529520fed37ecca4af634550af3148ca'
$results = Join-Path $HOME 'MHFL-results'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
if ($Resume) {
    if ($Resume -notmatch '^E55-Images-\d{8}-\d{6}-\d{3}$') { throw 'Supply the original run directory name' }
    $name = $Resume
} else {
    $name = "E55-Images-$stamp"
}
$out = Join-Path $results $name
$zip = "$out.zip"
$log = "$out-$stamp.log"
New-Item -ItemType Directory -Force -Path $results | Out-Null
if (!$Resume -and ((Test-Path $out) -or (Test-Path $zip))) { throw 'Output exists' }
$optim = Join-Path $results 'E52B-CIFAR-20261216-200204-192.zip'
$optimHash = '47778676f509365b66a323201f901b3e5dbeb94c5c70f3ca2b9952280ff2fb56'
if ((Get-FileHash -LiteralPath $optim).Hash -ne $optimHash) { throw 'E5.2B checksum mismatch' }
$source = Join-Path $results 'E52-HOMO-20261216-192200-620.zip'
$sourceHash = 'f40817f8e852b47c4a5515b0447e467356d9a58032ef6e3d8d81586afc1969fd'
if ((Get-FileHash -LiteralPath $source).Hash -ne $sourceHash) { throw 'E5.2 archive mismatch' }
Write-Host "E5.2 verified $source"
if (!(Test-Path $zip)) {
    foreach ($dir in @($PSScriptRoot,$repo)) {
        $changes = git -C $dir status --porcelain --untracked-files=no
        if ($LASTEXITCODE -or $changes) { throw "Check tracked files in $dir" }
    }
    $rev = git -C $repo rev-parse HEAD
    if ($LASTEXITCODE -or $rev -ne $pin) { throw 'Check DataHub commit' }
    $lock = Join-Path $root "reports\image-classification\research_qualification\idqp-05ab-v1\$pin\handoff.json"
    if ((Get-FileHash $lock).Hash -ne '663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90') { throw 'Handoff mismatch' }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONNOUSERSITE = '1'
    $env:CUDA_VISIBLE_DEVICES = '0'
    $env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
    $env:OMP_NUM_THREADS = '1'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:PYTHONPATH = $null
    $deps = Join-Path $HOME ".mhfl-envs\e55-$stamp"
    if (Test-Path $deps) { throw 'Dependency directory exists' }
    & $python -m pip install --disable-pip-version-check --no-deps --target $deps "git+https://github.com/AimDj16/FedAggHub.git@$fa"
    if ($LASTEXITCODE) { throw 'FedAggHub installation failed' }
    $env:PYTHONPATH = $deps
    & $python -c "import torch, fedagghub,os,pathlib; assert pathlib.Path(fedagghub.__file__).is_relative_to(os.environ['PYTHONPATH']); print(fedagghub.__version__,torch.__version__,torch.cuda.get_device_name(),torch.cuda.mem_get_info())"
    if ($LASTEXITCODE) { throw 'Check CUDA and dependencies' }
    & $python "$PSScriptRoot\test_image_fl.py" $repo -v
    if ($LASTEXITCODE) { throw 'Image regression tests failed' }
    & $python "$PSScriptRoot\test_image_homo.py" $repo -v
    if ($LASTEXITCODE) { throw 'E5.2 regression tests failed' }
    & $python "$PSScriptRoot\test_cifar_optim.py" $repo -v
    if ($LASTEXITCODE) { throw 'E5.2B regression tests failed' }
    & $python "$PSScriptRoot\test_image_matrix.py" $repo -v
    if ($LASTEXITCODE) { throw 'Image matrix regression tests failed' }
    $opts = @('--optim',$optim,'--source',$source,'--repo' ,$repo,'--root',$root,'--out',$out)
    if ($Resume) { $opts += '--resume' }
    Write-Host "Output $out"
    & $python -u "$PSScriptRoot\image_matrix.py" @opts | Tee-Object -FilePath $log
    if ($LASTEXITCODE -or !(Test-Path $zip)) { throw "Qualification stopped. Preserve $out" }
}
if ((Get-FileHash -LiteralPath $source).Hash -ne $sourceHash) { throw 'E5.2 changed' }
if ((Get-FileHash -LiteralPath $optim).Hash -ne $optimHash) { throw 'E5.2B changed' }
Import-Csv (Join-Path $out 'paired.csv') | Format-Table -AutoSize
Import-Csv (Join-Path $out 'summary.csv') | Format-Table experiment,scope,accuracy,macro_f1,mean32,sd32,change32_pp -AutoSize
Import-Csv (Join-Path $out 'gpu.csv') | Format-Table experiment,phase,seconds,util_percent_mean,watts_mean,Wh -AutoSize
$hash = (Get-FileHash $zip).Hash
Write-Host "Local ZIP $zip SHA256 $hash"
$side = "$zip.sha256"
if (!(Test-Path $side)) { Set-Content -LiteralPath $side -Value $hash -Encoding ascii }
if ((Get-Content $side -Raw).Trim() -ne $hash) { throw 'Archive checksum changed' }
if (!$env:OneDriveCommercial) { Write-Warning 'Local archive only. OneDriveCommercial unavailable.'; return }
$dest = Join-Path $env:OneDriveCommercial "MHFL-Security\experiments\image-classification\$env:COMPUTERNAME\$name"
New-Item -ItemType Directory -Path $dest -Force | Out-Null
foreach ($file in (@($zip,$side) + @(Get-ChildItem $results -Filter "$name-*.log" | ForEach-Object FullName))) {
    $copy = Join-Path $dest (Split-Path $file -Leaf)
    if (!(Test-Path $copy)) { [IO.File]::Copy($file,$copy,$false) }
    if ((Get-FileHash $file).Hash -ne (Get-FileHash $copy).Hash) { throw "Copy mismatch $copy" }
}
Write-Host "Verified local OneDrive copies in $dest. Check cloud sync separately."
