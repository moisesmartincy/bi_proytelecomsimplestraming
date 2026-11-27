param(
    [int]$DagsterPort = 3000
)

$ErrorActionPreference = "Stop"

function Get-PythonMajorMinor {
    param(
        [string]$PythonExe
    )

    if (-not (Test-Path $PythonExe)) {
        return $null
    }

    return (& $PythonExe -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')").Trim()
}

$root = $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    throw "No existe .venv. Ejecuta primero .\01_crear_entorno_local.ps1"
}

$venvPython = ".\.venv\Scripts\python.exe"
$venvDagster = ".\.venv\Scripts\dagster.exe"
$requiredVersion = "3.11"
$venvVersion = Get-PythonMajorMinor -PythonExe $venvPython

if ($venvVersion -ne $requiredVersion) {
    throw "El entorno .venv usa Python $venvVersion. Esta plantilla exige Python $requiredVersion. Recrea el entorno con .\01_crear_entorno_local.ps1"
}

& .\.venv\Scripts\Activate.ps1

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
}

$envMap = @{}
Get-Content ".\.env" | ForEach-Object {
    $line = $_.Trim()
    if (-not $line -or $line.StartsWith("#")) {
        return
    }
    $parts = $line -split "=", 2
    if ($parts.Count -eq 2) {
        $envMap[$parts[0].Trim()] = $parts[1].Trim()
    }
}

$minioApiPort = if ($envMap.ContainsKey("MINIO_API_PORT")) { $envMap["MINIO_API_PORT"] } else { "9000" }
$supersetPort = if ($envMap.ContainsKey("SUPERSET_PORT")) { $envMap["SUPERSET_PORT"] } else { "9005" }
$minioRootUser = if ($envMap.ContainsKey("MINIO_ROOT_USER")) { $envMap["MINIO_ROOT_USER"] } else { "admin" }
$minioRootPassword = if ($envMap["MINIO_ROOT_PASSWORD"]) { $envMap["MINIO_ROOT_PASSWORD"] } else { throw "Configura MINIO_ROOT_PASSWORD en .env" }
$supersetAdminUser = if ($envMap.ContainsKey("SUPERSET_ADMIN_USERNAME")) { $envMap["SUPERSET_ADMIN_USERNAME"] } else { "admin" }
$supersetAdminPassword = if ($envMap["SUPERSET_ADMIN_PASSWORD"]) { $envMap["SUPERSET_ADMIN_PASSWORD"] } else { throw "Configura SUPERSET_ADMIN_PASSWORD en .env" }

$env:MINIO_ENDPOINT = "localhost:$minioApiPort"
$env:MINIO_ACCESS_KEY = $minioRootUser
$env:MINIO_SECRET_KEY = $minioRootPassword
$env:MINIO_BUCKET = "datalake"
$env:SUPERSET_URL = "http://127.0.0.1:$supersetPort"
$env:SUPERSET_USERNAME = $supersetAdminUser
$env:SUPERSET_PASSWORD = $supersetAdminPassword
$env:DUCKDB_PATH = Join-Path $root "analytics\duckdb\equipo_analytics.duckdb"

Write-Host "Variables locales cargadas:"
Write-Host "- MINIO_ENDPOINT=$env:MINIO_ENDPOINT"
Write-Host "- SUPERSET_URL=$env:SUPERSET_URL"
Write-Host "- DUCKDB_PATH=$env:DUCKDB_PATH"
Write-Host "- PYTHON_VERSION=$venvVersion"
Write-Host ""
Write-Host "Iniciando Dagster en puerto $DagsterPort ..."

& $venvDagster dev -p $DagsterPort -m app_dagster_base.definitions
