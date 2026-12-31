@echo off
schtasks /Delete /TN EnflasyonmetreTrafik /F
rmdir /S /Q "%LOCALAPPDATA%\EnflasyonmetreTrafik"
echo Kaldirildi.
if not defined SESSIZ pause
