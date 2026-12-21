@echo off
setlocal DisableDelayedExpansion
set "JSON_EDITOR_MODE=installed"
if defined JSON_EDITOR_PYTHON goto explicit_python
rem Use the MSI-selected interpreter only for this registered application directory.
set "EDITOR_INSTALLDIR="
set "EDITOR_PYTHON="
for /f "tokens=2,*" %%A in ('"%SystemRoot%\System32\reg.exe" query HKCU\Software\JSON_editor_CLI\Installer /v InstallDir /reg:64 2^>nul') do if /i "%%A"=="REG_SZ" set "EDITOR_INSTALLDIR=%%B"
if not defined EDITOR_INSTALLDIR goto path_python
for %%I in ("%~dp0..") do set "EDITOR_APPDIR=%%~fI"
for %%I in ("%EDITOR_INSTALLDIR%\.") do set "EDITOR_INSTALLDIR=%%~fI"
if /i not "%EDITOR_APPDIR%"=="%EDITOR_INSTALLDIR%" goto path_python
for /f "tokens=2,*" %%A in ('"%SystemRoot%\System32\reg.exe" query HKCU\Software\JSON_editor_CLI\Installer /v PythonExe /reg:64 2^>nul') do if /i "%%A"=="REG_SZ" set "EDITOR_PYTHON=%%B"
if not defined EDITOR_PYTHON goto missing_python
if not exist "%EDITOR_PYTHON%" goto missing_python
"%EDITOR_PYTHON%" -B "%~dp0..\json_editor.py" %*
exit /b %ERRORLEVEL%
:explicit_python
"%JSON_EDITOR_PYTHON%" -B "%~dp0..\json_editor.py" %*
exit /b %ERRORLEVEL%
:path_python
python.exe -B "%~dp0..\json_editor.py" %*
exit /b %ERRORLEVEL%
:missing_python
>&2 echo JSON_editor_CLI: The configured Python interpreter is missing. Reinstall Python or set JSON_EDITOR_PYTHON.
exit /b 4
