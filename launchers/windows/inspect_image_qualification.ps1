[CmdletBinding()]
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
& $Python (Join-Path $root 'launchers/python/inspect_image_qualification.py') --repo $root
if ($LASTEXITCODE -ne 0) { throw 'Qualification plan validation failed' }
