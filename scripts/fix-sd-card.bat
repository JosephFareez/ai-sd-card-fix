@echo off
title SD Card & Flash Memory Fix (No Formatting)
echo Launching interactive SD Card & Flash Memory Card Repair Script...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0fix-sd-card.ps1"
echo.
pause
