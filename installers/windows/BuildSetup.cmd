@echo off
setlocal
rem Bypass applies only to this PowerShell process.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build_setup.ps1" %*
exit /b %ERRORLEVEL%
