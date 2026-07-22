$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$env:WRANGLER_LOG_PATH = ".wrangler/wrangler.log"

$process = Start-Process `
  -FilePath "node.exe" `
  -ArgumentList @((Join-Path $projectRoot "node_modules/vinext/dist/cli.js"), "dev") `
  -WorkingDirectory $projectRoot `
  -WindowStyle Hidden `
  -PassThru `
  -RedirectStandardOutput (Join-Path $projectRoot "dev.stdout.log") `
  -RedirectStandardError (Join-Path $projectRoot "dev.stderr.log")

$process.Id
