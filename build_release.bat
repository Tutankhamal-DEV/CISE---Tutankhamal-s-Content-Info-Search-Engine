@echo off
setlocal EnableDelayedExpansion

echo ========================================================
echo   Tutas Scrapper Tool - Build Script (Windows)
echo ========================================================
echo.

:: 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found in PATH. Please install Python 3.10+ and add to PATH.
    pause
    exit /b 1
)

:: 2. Install dependencies
echo [1/4] Installing dependencies...
pip install -r requirements.txt
pip install pyinstaller

:: 3. Clean previous builds
echo.
echo [2/4] Cleaning previous builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

:: Ensure output folder exists for the installer to pick up
if not exist output mkdir output

:: 4. Build Executable with PyInstaller
echo.
echo [3/4] Building Executable with PyInstaller...
python -m PyInstaller --clean --noconfirm TutankhamalSearchEngine.spec

if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller failed. Check the logs above.
    exit /b 1
)

:: 5. Compile Installer with Inno Setup
echo.
echo [4/4] Compiling Installer with Inno Setup...

:: Attempt to find ISCC (Inno Setup Compiler) in common locations
set "ISCC_PATH="

if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    goto :FOUND_INNO
)

if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC_PATH=C:\Program Files\Inno Setup 6\ISCC.exe"
    goto :FOUND_INNO
)

where iscc >nul 2>&1
if !errorlevel! equ 0 (
    set "ISCC_PATH=iscc"
    goto :FOUND_INNO
)

goto :NO_INNO

:FOUND_INNO
echo Found Inno Setup at: "!ISCC_PATH!"
"!ISCC_PATH!" installer.iss

if !errorlevel! equ 0 (
    echo.
    echo [SUCCESS] Build Complete!
    echo Installer available at: dist\Setup\TutankhamalSearchEngine_Installer_v1.0.0.exe
) else (
    echo.
    echo [ERROR] Inno Setup compilation failed.
)
goto :END

:NO_INNO
echo.
echo [WARNING] Inno Setup Compiler (ISCC) not found.
echo.
echo The executable "dist\TutasScrapperTool.exe" was created successfully.
echo However, the installer "setup.exe" could not be generated automatically.
echo.
echo To generate the installer:
echo 1. Install Inno Setup from https://jrsoftware.org/isdl.php
echo 2. Open "installer.iss" with Inno Setup Compiler.
echo 3. Click "Compile".

:END
echo.
pause
