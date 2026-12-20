param(
    [Parameter(Mandatory=$true)][string]$Python,
    [Parameter(Mandatory=$true)][string]$HubRoot,
    [Parameter(Mandatory=$true)][string]$DataRoot,
    [Parameter(Mandatory=$true)][string]$OutRoot
)

$ErrorActionPreference = 'Stop'
$hubPin = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python not found: $Python" }
if (!(Test-Path -LiteralPath $HubRoot -PathType Container)) { throw "DataHub checkout not found: $HubRoot" }
if (!(Test-Path -LiteralPath (Join-Path $DataRoot 'processed/cifar10') -PathType Container) -or
    !(Test-Path -LiteralPath (Join-Path $DataRoot 'processed/fashion-mnist') -PathType Container)) {
    throw 'Qualified image data root must contain processed/cifar10 and processed/fashion-mnist'
}
$actual = (& git -C $HubRoot rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $actual -ne $hubPin) { throw "DataHub must be at $hubPin" }

$env:E58_HUB = $HubRoot
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONHASHSEED = '0'
Push-Location $PSScriptRoot
try {
    & $Python -c 'import torch; assert torch.cuda.is_available(), "CUDA unavailable"; print(torch.__version__, torch.cuda.get_device_name(0))'
    if ($LASTEXITCODE -ne 0) { throw 'PyTorch CUDA check failed' }
    & $Python -m unittest -v test_a1_qualify test_image_attacks test_night192
    if ($LASTEXITCODE -ne 0) { throw 'A1 unit tests failed' }
    & $Python smoke_night192.py --attacks-only --a1-only
    if ($LASTEXITCODE -ne 0) { throw 'A1 worker smoke failed' }
    foreach ($dataset in @('cifar10','fashion-mnist')) {
        $out = Join-Path $OutRoot $dataset
        & $Python a1_qualify.py --repo $HubRoot --root $DataRoot --out $out --dataset $dataset --device cuda
        if ($LASTEXITCODE -ne 0) { throw "A1 qualification failed: $dataset" }
        Write-Host "A1 qualification completed: $out"
    }
} finally {
    Pop-Location
}
