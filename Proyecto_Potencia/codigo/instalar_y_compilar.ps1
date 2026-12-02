# Instala arduino-cli, el paquete del ESP32 y las bibliotecas, y compila el código.
# Uso (PowerShell, dentro de la carpeta del proyecto bajada de GitHub):
#   powershell -ExecutionPolicy Bypass -File codigo\instalar_y_compilar.ps1
# Para cargar al ESP32 conectado por USB, agregue el puerto:
#   powershell -ExecutionPolicy Bypass -File codigo\instalar_y_compilar.ps1 -Puerto COM3

param([string]$Puerto = "")
$ErrorActionPreference = "Stop"

$aqui   = Split-Path -Parent $MyInvocation.MyCommand.Path
$sketch = Join-Path $aqui "Correccion_FP_SSR"
$cliDir = Join-Path $env:LOCALAPPDATA "arduino-cli"
$cli    = Join-Path $cliDir "arduino-cli.exe"
$fqbn   = "esp32:esp32:esp32"

if (-not (Test-Path $cli)) {
    Write-Host "1/5 Bajando arduino-cli..."
    New-Item -ItemType Directory -Force $cliDir | Out-Null
    $zip = Join-Path $env:TEMP "arduino-cli.zip"
    Invoke-WebRequest "https://downloads.arduino.cc/arduino-cli/arduino-cli_latest_Windows_64bit.zip" -OutFile $zip
    Expand-Archive $zip -DestinationPath $cliDir -Force
} else { Write-Host "1/5 arduino-cli ya está instalado" }

Write-Host "2/5 Configurando el paquete del ESP32..."
& $cli config init --overwrite | Out-Null
& $cli config add board_manager.additional_urls "https://espressif.github.io/arduino-esp32/package_esp32_index.json"
& $cli core update-index

Write-Host "3/5 Instalando el ESP32 (tarda varios minutos la primera vez)..."
& $cli core install esp32:esp32

Write-Host "4/5 Instalando bibliotecas..."
& $cli lib install "PZEM004Tv30" "LiquidCrystal I2C"

Write-Host "5/5 Compilando..."
& $cli compile --fqbn $fqbn $sketch
if ($LASTEXITCODE -ne 0) { Write-Host "ERROR al compilar: mande una captura de este texto." -ForegroundColor Red; exit 1 }
Write-Host "Compilación terminada sin errores." -ForegroundColor Green

if ($Puerto -ne "") {
    Write-Host "Cargando al ESP32 en $Puerto (si se queda en 'Connecting...', mantenga presionado BOOT)..."
    & $cli upload -p $Puerto --fqbn $fqbn $sketch
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Cargado. Abriendo el monitor serie (Ctrl+C para salir)..." -ForegroundColor Green
        & $cli monitor -p $Puerto -c baudrate=115200
    }
} else {
    Write-Host "Puertos detectados (conecte el ESP32 por USB para verlo aquí):"
    & $cli board list
}
