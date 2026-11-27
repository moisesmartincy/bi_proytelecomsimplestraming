$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
Set-Location $root

docker compose down

Write-Host "Stack Docker detenido."
