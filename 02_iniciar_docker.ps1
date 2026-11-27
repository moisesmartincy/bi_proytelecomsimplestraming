$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Se creo .env a partir de .env.example"
}

Write-Host "Levantando MinIO y Superset..."
docker compose up -d

Write-Host ""
Write-Host "Servicios esperados:"
Write-Host "- MinIO API: http://localhost:9000"
Write-Host "- MinIO Console: http://localhost:9001"
Write-Host "- Superset: http://localhost:9005"
