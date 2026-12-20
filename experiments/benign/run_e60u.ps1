$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'STU-CZC623738D') { throw 'This qualification uses the PC02 IDS archives only' }
$Python = Join-Path $HOME '.mhfl-envs\fa08c-cu130\Scripts\python.exe'
$Results = Join-Path $HOME 'MHFL-results'
$Run = "E60U-PC02-$env:COMPUTERNAME-" + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$OutputDir = Join-Path $Results $Run
$Package = Join-Path $HOME ".mhfl-envs\$Run-dev9"
$Pin = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
$env:CUDA_VISIBLE_DEVICES='0'
$env:CUBLAS_WORKSPACE_CONFIG=':4096:8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH=''
if (!(Test-Path -LiteralPath $Python) -or !(Test-Path -LiteralPath $Results)) { throw 'Missing PC02 environment or results' }
$Lock = [IO.File]::Open((Join-Path $Results 'E60G.lock'),'OpenOrCreate','ReadWrite','None')
try {
    Start-Transcript -Path "$OutputDir.log" -NoClobber
    Push-Location $PSScriptRoot
    try {
        $Dirty = git status --porcelain
        if ($LASTEXITCODE -or $Dirty) { throw 'Require clean checkout' }
        if ((Test-Path $OutputDir) -or (Test-Path $Package)) { throw 'Run already exists' }
        Write-Host "PC02 | E6.0-U | $OutputDir" -ForegroundColor Cyan
        & $Python -B -m unittest test_e60u test_e60q test_e60r -v -b
        if ($LASTEXITCODE) { throw 'Qualification tests failed' }
        & $Python -B -c "import torch,fedagghub as f; assert torch.cuda.is_available() and f.__version__=='0.1.0.dev8'; print(torch.cuda.get_device_name(0),torch.__version__,f.__version__)"
        if ($LASTEXITCODE) { throw 'Check CUDA and original FedAggHub dev8' }
        & $Python -B -m unittest test_e60k.Tests.test_cuda_resume_replay -v
        if ($LASTEXITCODE) { throw 'CUDA restart fixture failed' }
        & $Python -m pip install --no-deps --target $Package "git+https://github.com/AimDj16/FedAggHub.git@$Pin"
        if ($LASTEXITCODE) { throw 'Isolated dev9 installation failed' }
        & $Python -B -u .\e60u.py $Results $OutputDir $Package
        if ($LASTEXITCODE) { throw "Qualification incomplete. Preserve $OutputDir and transcript." }
        $Hash = Get-FileHash -LiteralPath "$OutputDir.zip" -Algorithm SHA256
        $Expected = ((Get-Content -LiteralPath "$OutputDir.zip.sha256" -Raw) -split '\s+')[0]
        if ($Hash.Hash -ne $Expected) { throw 'Output checksum mismatch' }
        Get-Content -LiteralPath "$OutputDir\verification.json" -Raw
        $Hash | Format-List
        Write-Host 'E6.0-U PASSED | Preserve the original report, ZIP, checksum and log' -ForegroundColor Green
    } finally {
        Pop-Location
        Stop-Transcript
    }
} finally {
    $Lock.Dispose()
}
