<#
.SYNOPSIS
  PC -> VM: package the POC, upload it, install it (keeping the VM's .env), optionally deploy.
.EXAMPLE
  .\ops\sync.ps1 -VmHost 20.40.1.2 -KeyPath "$HOME\.ssh\azlab_ed25519"
.EXAMPLE
  .\ops\sync.ps1 -VmHost azlab-xyz.centralindia.cloudapp.azure.com -KeyPath "$HOME\.ssh\azlab_ed25519" -Deploy
#>
param(
    [Parameter(Mandatory)] [string]$VmHost,
    [Parameter(Mandatory)] [string]$KeyPath,
    [string]$User = 'azureuser',
    [switch]$Deploy
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $KeyPath)) { throw "Key not found: $KeyPath" }

$archive = & (Join-Path $PSScriptRoot 'package.ps1') | Select-Object -Last 1
$target  = "$User@$VmHost"

Write-Host "Uploading to ${target}:~/azlab-poc.tgz"
scp -i $KeyPath $archive "${target}:~/azlab-poc.tgz"
if ($LASTEXITCODE -ne 0) { throw 'scp failed (check the NSG rule for port 22, that the VM is running, and the key path)' }

# Extract only the installer from the archive, then let it replace the release folder.
$install = 'tar -xzf ~/azlab-poc.tgz -C /tmp 01-azure-vm-poc/ops/install-release.sh 2>/dev/null; ' +
           'bash /tmp/01-azure-vm-poc/ops/install-release.sh ~/azlab-poc.tgz'
ssh -i $KeyPath $target $install
if ($LASTEXITCODE -ne 0) { throw 'install on the VM failed' }

if ($Deploy) {
    ssh -i $KeyPath $target 'cd ~/azlab/01-azure-vm-poc && ./ops/deploy.sh'
    if ($LASTEXITCODE -ne 0) { throw 'deploy failed - ssh in and run ./ops/compose.sh logs' }
}
Write-Host 'Sync complete.'
