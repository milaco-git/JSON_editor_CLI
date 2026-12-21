# Verify the existing, pinned Windows build toolchain without installing anything.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT' -or -not [Environment]::Is64BitOperatingSystem) {
    throw 'The Windows x64 build environment is required.'
}
$dotnet = Get-Command dotnet.exe -CommandType Application -ErrorAction Stop
$wix = Get-Command wix.exe -CommandType Application -ErrorAction Stop
$sdk = & $dotnet.Source --version
if ($LASTEXITCODE -ne 0) { throw 'Unable to query the .NET SDK.' }
$version = (& $wix.Source --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch '^5\.0\.2(?:\+[^\s]+)?$') {
    throw "WiX 5.0.2 is required; found '$version'."
}
$extensions = (& $wix.Source extension list -g | Out-String)
if ($LASTEXITCODE -ne 0) { throw 'Unable to list global WiX extensions.' }
foreach ($name in @('WixToolset.UI.wixext','WixToolset.Util.wixext')) {
    if ($extensions -notmatch ('(?im)^\s*' + [regex]::Escape($name) + '\s+5\.0\.2(?:\s|$)')) {
        throw "Missing pinned global extension: $name/5.0.2. Run: wix extension add -g $name/5.0.2"
    }
}
Write-Host ".NET SDK: $sdk"
Write-Host "WiX: $version"
Write-Host $extensions
