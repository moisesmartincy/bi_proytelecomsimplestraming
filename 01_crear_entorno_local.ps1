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

$venvPython = ".\.venv\Scripts\python.exe"
$requiredVersion = "3.11"

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "No se encontro el launcher 'py'. Instala Python 3.11 y vuelve a ejecutar este script."
}

try {
    $launcherVersion = (& py -3.11 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')").Trim()
} catch {
    throw "Python 3.11 no esta instalado o no puede resolverse con 'py -3.11'. Instala Python 3.11 y vuelve a ejecutar este script."
}

if ($launcherVersion -ne $requiredVersion) {
    throw "Se esperaba Python $requiredVersion pero el launcher devolvio Python $launcherVersion."
}

if (-not (Test-Path $venvPython)) {
    Write-Host "Creando entorno virtual local con Python $requiredVersion ..."
    py -3.11 -m venv .venv
}

$venvVersion = Get-PythonMajorMinor -PythonExe $venvPython
if ($venvVersion -ne $requiredVersion) {
    throw "El entorno .venv existe pero usa Python $venvVersion. Elimina .venv y vuelve a ejecutar este script para recrearlo con Python $requiredVersion."
}

Write-Host "Activando entorno virtual Python $venvVersion ..."
& .\.venv\Scripts\Activate.ps1

Write-Host "Actualizando pip..."
& $venvPython -m pip install --upgrade pip

Write-Host "Instalando proyecto en modo editable..."
& $venvPython -m pip install -e .

Write-Host ""
Write-Host "Entorno local listo con Python $requiredVersion."
Write-Host "Siguiente paso: .\02_iniciar_docker.ps1"
