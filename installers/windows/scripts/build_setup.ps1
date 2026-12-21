# Build the embedded prerequisite bundle from a pinned, verified official Python installer.
[CmdletBinding()]
param([string]$PythonInstaller, [string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
$windows = Split-Path -Parent $PSScriptRoot
$root = (Resolve-Path (Join-Path $windows '..\..')).Path
& (Join-Path $PSScriptRoot 'check_environment.ps1')
$wix = (Get-Command wix.exe -CommandType Application -ErrorAction Stop).Source
$extensions = (& $wix extension list -g | Out-String)
if ($LASTEXITCODE -ne 0 -or $extensions -notmatch '(?im)^\s*WixToolset\.BootstrapperApplications\.wixext\s+5\.0\.2(?:\s|$)') { throw 'WiX BootstrapperApplications extension 5.0.2 is required.' }
$expected = '6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae'
$work = Join-Path $windows ('build\bundle-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work -Force | Out-Null
$payload = Join-Path $work 'python-3.14.11-amd64.exe'
if ($PythonInstaller) {
    Copy-Item -LiteralPath (Resolve-Path -LiteralPath $PythonInstaller).Path -Destination $payload
} else {
    Write-Host 'Downloading pinned Python 3.14.11 x64 from python.org (build-time only).'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $payload
}
if ((Get-FileHash -LiteralPath $payload -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw 'Python installer SHA-256 mismatch; refusing to build.' }
$signature = Get-AuthenticodeSignature -LiteralPath $payload
if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Python Software Foundation') { throw 'Python installer signature verification failed.' }
# Rebuild MSI in its own isolated workspace; stop on any error.
$output = if ($OutputDirectory) { [IO.Path]::GetFullPath($OutputDirectory) } else { Join-Path $windows 'output' }
& (Join-Path $PSScriptRoot 'build_installer.ps1') -OutputDirectory $output
[xml]$definition = Get-Content -LiteralPath (Join-Path $windows 'sources\Product.wxs') -Raw
$version = $definition.Wix.Package.Version
[xml]$bundle = Get-Content -LiteralPath (Join-Path $windows 'sources\Bundle.wxs') -Raw
if ($bundle.Wix.Bundle.Version -ne $version) { throw 'Bundle and MSI versions must match.' }
$msiName = "JSON_editor_CLI_v$version.msi"
$msi = Join-Path $output $msiName
$name = "JSON_editor_CLI_Setup_v$version.exe"
$staged = Join-Path $work $name
$log = Join-Path $work 'bundle-build.log'
New-Item -ItemType File -Path $log -Force | Out-Null
Push-Location $work
try {
    $arguments = @('build', (Join-Path $windows 'sources\Bundle.wxs'), '-arch', 'x64', '-d', "SourceRoot=$root", '-d', "EditorMsi=$msi", '-d', "PythonInstaller=$payload", '-ext', 'WixToolset.BootstrapperApplications.wixext/5.0.2', '-ext', 'WixToolset.Util.wixext/5.0.2', '-o', $staged)
    $previousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & $wix @arguments 2>&1 | Tee-Object -FilePath $log
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $staged -PathType Leaf)) { throw "Burn build failed (exit $code). See $log" }
    $destination = Join-Path $output $name
    Copy-Item -LiteralPath $staged -Destination $destination -Force
    @($msiName,$name) | ForEach-Object {
        $hash = (Get-FileHash -LiteralPath (Join-Path $output $_) -Algorithm SHA256).Hash.ToLowerInvariant()
        "$hash  $_"
    } | Set-Content -LiteralPath (Join-Path $output 'SHA256SUMS.txt') -Encoding Ascii
    Copy-Item -LiteralPath $log -Destination (Join-Path $output 'bundle-build.log') -Force
    Write-Host "Setup: $destination"
    Write-Host "Build workspace: $work"
} finally { Pop-Location }
