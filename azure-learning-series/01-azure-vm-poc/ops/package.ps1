<#
.SYNOPSIS
  Packs the 01-azure-vm-poc folder into a .tgz for upload to the VM (runs on your PC).
.EXAMPLE
  .\ops\package.ps1                      # -> $env:TEMP\azlab-poc.tgz
#>
param(
    [string]$OutFile = (Join-Path $env:TEMP 'azlab-poc.tgz')
)
$ErrorActionPreference = 'Stop'
$pocDir = Split-Path -Parent $PSScriptRoot          # ...\01-azure-vm-poc
$parent = Split-Path -Parent $pocDir
$name   = Split-Path -Leaf $pocDir

# Use Windows' built-in tar (bsdtar). If Git's GNU tar comes first in PATH it treats
# "C:\..." as a remote host ("Cannot connect to C: resolve failed").
$tar = Join-Path $env:SystemRoot 'System32\tar.exe'
if (-not (Test-Path $tar)) { $tar = 'tar' }

# Never ship secrets or local caches. The VM keeps its own .env (see install-release.sh).
& $tar -czf $OutFile `
    --exclude="$name/.env" `
    --exclude="$name/infra/azure-cli/vars.env" `
    --exclude='__pycache__' --exclude='.pytest_cache' --exclude='.venv' `
    -C $parent $name
if ($LASTEXITCODE -ne 0) { throw "tar failed with exit code $LASTEXITCODE" }

$size = '{0:N1} KB' -f ((Get-Item $OutFile).Length / 1KB)
Write-Host "Packed $name -> $OutFile ($size)"
$OutFile
