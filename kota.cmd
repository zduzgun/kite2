@echo off
chcp 65001 >nul
title MN5 kota sayaci
setlocal
for /f "delims=" %%i in ('wsl -e wslpath -a "%~dp0tools\mn5\kota.sh"') do set "KOTA=%%i"
if not defined KOTA (
  echo HATA: WSL bulunamadi ya da kota.sh yolu cozulemedi.
  pause
  exit /b 2
)
wsl -e bash "%KOTA%" %*
echo.
echo Kapatmak icin bir tusa bas. Ayrinti icin: kota.cmd --detay
pause >nul
