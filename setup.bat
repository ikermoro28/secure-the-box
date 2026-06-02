@echo off
setlocal enabledelayedexpansion

:: ============================================================
::  Secure The Box - Setup para Windows 11
::  Verifica: Git, Python, Docker Desktop (instalalos antes).
::  Crea el entorno virtual e instala requirements.txt
:: ============================================================

echo.
echo ============================================================
echo   Secure The Box  ^|  Setup Windows 11
echo ============================================================
echo.

set "REPO_URL=https://github.com/ikermoro28/secure-the-box.git"
set "REPO_DIR=secure-the-box"
set "APP_DIR="
set "ERRORS=0"

:: ============================================================
:: 1. Git
:: ============================================================
echo [1/4] Comprobando Git...
git --version >nul 2>&1
if !errorLevel! neq 0 (
    echo.
    echo  ERROR: Git no encontrado.
    echo  Instálalo manualmente y vuelve a ejecutar este script:
    echo    https://git-scm.com/download/win
    echo.
    set "ERRORS=1"
) else (
    for /f "tokens=*" %%v in ('git --version 2^>nul') do echo       OK - %%v
)
echo.

:: ============================================================
:: 2. Python
:: ============================================================
echo [2/4] Comprobando Python...
python --version >nul 2>&1
if !errorLevel! neq 0 (
    echo.
    echo  ERROR: Python no encontrado.
    echo  Instálalo manualmente y vuelve a ejecutar este script:
    echo    https://python.org/downloads
    echo  IMPORTANTE: Marca "Add Python to PATH" durante la instalacion.
    echo.
    set "ERRORS=1"
) else (
    for /f "tokens=*" %%v in ('python --version 2^>nul') do echo       OK - %%v
)
echo.

:: ============================================================
:: 3. Docker Desktop
:: ============================================================
echo [3/4] Comprobando Docker Desktop...
docker --version >nul 2>&1
if !errorLevel! neq 0 (
    echo.
    echo  ERROR: Docker Desktop no encontrado o no está en marcha.
    echo  Instálalo manualmente y vuelve a ejecutar este script:
    echo    https://www.docker.com/products/docker-desktop/
    echo  IMPORTANTE: Asegúrate de que Docker Desktop esté iniciado.
    echo.
    set "ERRORS=1"
) else (
    for /f "tokens=*" %%v in ('docker --version 2^>nul') do echo       OK - %%v
)
echo.

if !ERRORS! neq 0 (
    echo  Corrige los errores anteriores antes de continuar.
    pause
    exit /b 1
)

:: ============================================================
:: 4. Clonar o actualizar el repositorio
:: ============================================================
echo [4/4] Repositorio...

:: Caso A: setup.bat ya esta dentro del repo (junto a app.py)
if exist "%~dp0app.py" (
    set "APP_DIR=%~dp0"
    if "!APP_DIR:~-1!" == "\" set "APP_DIR=!APP_DIR:~0,-1!"
    echo      El script esta dentro del repositorio.
    cd /d "!APP_DIR!"
    git pull
    goto :RepoReady
)

:: Caso B: el repo ya fue clonado junto al script
if exist "%~dp0%REPO_DIR%\app.py" (
    set "APP_DIR=%~dp0%REPO_DIR%"
    echo      Repositorio encontrado. Actualizando...
    cd /d "!APP_DIR!"
    git pull
    goto :RepoReady
)

:: Caso C: clonar desde GitHub
echo      Clonando repositorio desde GitHub...
cd /d "%~dp0"
git clone "%REPO_URL%"
if not exist "%REPO_DIR%\app.py" (
    echo.
    echo  ERROR: No se pudo clonar el repositorio.
    echo  Comprueba tu conexion a Internet.
    echo.
    pause
    exit /b 1
)
set "APP_DIR=%~dp0%REPO_DIR%"
cd /d "!APP_DIR!"

:RepoReady
echo       Proyecto en: !APP_DIR!
echo.

:: ============================================================
:: Entorno virtual de Python + dependencias
:: ============================================================
echo Entorno virtual de Python...
cd /d "!APP_DIR!"

if not exist "venv\Scripts\python.exe" (
    echo      Creando entorno virtual...
    python -m venv venv
    if !errorLevel! neq 0 (
        echo.
        echo  ERROR: No se pudo crear el entorno virtual.
        echo.
        pause
        exit /b 1
    )
) else (
    echo      Entorno virtual ya existe.
)

echo      Instalando dependencias desde requirements.txt...
call "venv\Scripts\activate.bat"
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt
if !errorLevel! neq 0 (
    echo.
    echo  ERROR: Fallo al instalar dependencias Python.
    echo.
    pause
    exit /b 1
)
echo       OK. Dependencias instaladas.
echo.

:: ============================================================
:: Convertir logo.png a logo.ico (necesario para el acceso directo)
:: ============================================================
if not exist "!APP_DIR!\logo.ico" (
    if exist "!APP_DIR!\logo.png" (
        echo      Convirtiendo logo.png a logo.ico...
        "!APP_DIR!\venv\Scripts\python.exe" -c "from PIL import Image; img=Image.open('logo.png'); img.save('logo.ico', format='ICO', sizes=[(256,256),(48,48),(32,32),(16,16)])" >nul 2>&1
    )
)

:: ============================================================
:: Accesos directos (menu inicio + escritorio)
:: ============================================================
echo Creando accesos directos...

set "PYTHONW=!APP_DIR!\venv\Scripts\pythonw.exe"
set "START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
set "DESKTOP=%USERPROFILE%\Desktop"
set "ICO=!APP_DIR!\logo.ico"
set "VBS_TMP=%TEMP%\stb_setup_shortcuts.vbs"

(
    echo Set ws = CreateObject^("WScript.Shell"^)
    echo.
    echo Sub CreateShortcut^(dest^)
    echo     Set lnk = ws.CreateShortcut^(dest^)
    echo     lnk.TargetPath      = "!PYTHONW!"
    echo     lnk.Arguments       = """!APP_DIR!\app.py"""
    echo     lnk.WorkingDirectory = "!APP_DIR!"
    echo     lnk.Description     = "Secure The Box - Defensive CTF Trainer"
    echo     If Len^(Dir^("!ICO!"^)^) ^> 0 Then lnk.IconLocation = "!ICO!"
    echo     lnk.Save
    echo End Sub
    echo.
    echo CreateShortcut "!START_MENU!\Secure The Box.lnk"
    echo CreateShortcut "!DESKTOP!\Secure The Box.lnk"
    echo WScript.Echo "      OK. Accesos directos creados."
) > "!VBS_TMP!"

cscript //nologo "!VBS_TMP!"
del "!VBS_TMP!" >nul 2>&1
echo.

:: ============================================================
:: Resumen final
:: ============================================================
echo ============================================================
echo   Instalacion completada con exito.
echo ============================================================
echo.
echo   Para ejecutar la aplicacion:
echo     1. Abre una terminal en: !APP_DIR!
echo     2. Ejecuta:
echo        venv\Scripts\activate
echo        python app.py
echo.
echo   O ejecuta directamente sin activar el venv:
echo     !APP_DIR!\venv\Scripts\python.exe !APP_DIR!\app.py
echo.

pause
exit /b 0
