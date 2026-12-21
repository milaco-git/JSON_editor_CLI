# Build a complete release in a fresh staging directory before publishing any artifact.
[CmdletBinding()]
param([string]$PythonInstaller, [string]$PythonExe)
$ErrorActionPreference = 'Stop'
$windows = Split-Path -Parent $PSScriptRoot
$root = (Resolve-Path (Join-Path $windows '..\..')).Path
& (Join-Path $PSScriptRoot 'check_environment.ps1')
$wix = (Get-Command wix.exe -CommandType Application -ErrorAction Stop).Source
. (Join-Path $PSScriptRoot 'select_build_python.ps1')
$python = Select-EditorBuildPython -PythonExe $PythonExe
Write-Host "Python executable: $python"
& $python -I -B -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10 or later is required for portable packaging.' }
[xml]$definition = Get-Content -LiteralPath (Join-Path $windows 'sources\Product.wxs') -Raw
$version = $definition.Wix.Package.Version
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid release version.' }
$stage = Join-Path $windows ('build\release-' + [Guid]::NewGuid().ToString('N'))
$output = Join-Path $windows 'output'
New-Item -ItemType Directory -Path $stage -Force | Out-Null
Write-Host "Release staging directory: $stage"
& (Join-Path $PSScriptRoot 'build_setup.ps1') -PythonInstaller $PythonInstaller -OutputDirectory $stage
$msi = Join-Path $stage "JSON_editor_CLI_v$version.msi"
$log = Join-Path $stage 'msi-validation.log'
New-Item -ItemType File -Path $log -Force | Out-Null
$previousPreference = $ErrorActionPreference
try {
    $ErrorActionPreference = 'Continue'
    & $wix msi validate $msi 2>&1 | Tee-Object -FilePath $log
    $code = $LASTEXITCODE
} finally { $ErrorActionPreference = $previousPreference }
if ($code -ne 0) { throw "MSI validation failed (exit $code). See $log. Previous release output was not changed." }
& $python -I -B (Join-Path $PSScriptRoot 'build_release.py') --root $root --stage $stage --output $output --version $version
if ($LASTEXITCODE -ne 0) { throw "Release packaging failed. See $stage. Do not distribute unverified files." }
Write-Host "Complete verified release: $output"
