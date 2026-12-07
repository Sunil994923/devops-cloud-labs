<#
.SYNOPSIS
  Windows wrapper with the same behaviour as compose.sh (local runs with Docker Desktop).
.EXAMPLE
  .\ops\compose.ps1 up -d --build --wait
.EXAMPLE
  .\ops\compose.ps1 logs -f worker
#>
$ErrorActionPreference = 'Stop'
$pocDir  = Split-Path -Parent $PSScriptRoot
$envFile = if ($env:ENV_FILE) { $env:ENV_FILE } else { Join-Path $pocDir '.env' }
$appFile = if ($env:APP_COMPOSE) { $env:APP_COMPOSE } else { 'sample-app/compose.app.yaml' }
if (-not (Test-Path $envFile)) { throw "$envFile not found. Copy .env.example to .env first." }

$mode = 'http'
$line = Select-String -Path $envFile -Pattern '^PROXY_MODE=(.*)$' | Select-Object -Last 1
if ($line -and $line.Matches[0].Groups[1].Value.Trim()) { $mode = $line.Matches[0].Groups[1].Value.Trim() }
if ($mode -notin @('http', 'https')) { throw "PROXY_MODE must be http or https (got '$mode')" }

$project = if ($env:PROJECT_NAME) { $env:PROJECT_NAME } else { 'azlab' }
docker compose --project-name $project --project-directory $pocDir --env-file $envFile `
    -f (Join-Path $pocDir 'platform/compose.proxy.yaml') `
    -f (Join-Path $pocDir "platform/compose.$mode.yaml") `
    -f (Join-Path $pocDir $appFile) @args
exit $LASTEXITCODE
