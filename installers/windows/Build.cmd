@echo off
setlocal
rem Bypass applies only to this PowerShell process; no permanent policy change.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build_installer.ps1"
exit /b %ERRORLEVEL%
