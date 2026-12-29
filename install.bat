@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Project AOne - Install

rem End-user installation consumes a prebuilt NSIS package. It never invokes
rem Cargo, npm, Rust, MSVC, Visual Studio Installer, or the developer build.
set "INSTALLER="
if exist "%~dp0AOne-Setup.exe" set "INSTALLER=%~dp0AOne-Setup.exe"
if not defined INSTALLER if exist "%~dp0dist\AOne-Setup.exe" set "INSTALLER=%~dp0dist\AOne-Setup.exe"
if not defined INSTALLER (
  for %%F in ("%~dp0ui\src-tauri\target\release\bundle\nsis\*-setup.exe") do (
    if exist "%%~fF" if not defined INSTALLER set "INSTALLER=%%~fF"
  )
)

if not defined INSTALLER (
  echo.
  echo [ERROR] The prebuilt AOne installer was not found.
  echo.
  echo Download and extract the "AOne-Windows-Installer" artifact from the
  echo latest successful "Windows Desktop Installer" workflow:
  echo https://github.com/alizesta/AOne/actions/workflows/windows-desktop.yml
  echo.
  echo Place AOne-Setup.exe beside this script, then run install.bat again.
  echo.
  echo Developers building from source should run build_aone.bat separately.
  echo That build-only workflow requires the Rust and Node.js toolchains.
  echo.
  pause
  exit /b 1
)

echo.
echo Installing AOne from the prebuilt package:
echo   %INSTALLER%
echo.
echo No compiler or Visual Studio installation is required on this PC.
start /wait "" "%INSTALLER%"
set "INSTALL_RESULT=%ERRORLEVEL%"
if not "%INSTALL_RESULT%"=="0" (
  echo.
  echo [ERROR] AOne installer exited with code %INSTALL_RESULT%.
  pause
  exit /b %INSTALL_RESULT%
)
echo.
echo [SUCCESS] AOne installer completed.
exit /b 0
