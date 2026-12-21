# Build a per-user x64 MSI from the explicitly authored payload. No personal data is harvested.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$windows = Split-Path -Parent $PSScriptRoot
$root = (Resolve-Path (Join-Path $windows '..\..')).Path
& (Join-Path $PSScriptRoot 'check_environment.ps1')
$wix = (Get-Command wix.exe -CommandType Application -ErrorAction Stop).Source
$product = Join-Path $windows 'sources\Product.wxs'
$ui = Join-Path $windows 'sources\UI.wxs'
[xml]$definition = Get-Content -LiteralPath $product -Raw
$version = $definition.Wix.Package.Version
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid MSI version.' }
$core = Get-Content -LiteralPath (Join-Path $root 'json_core.py') -Raw
if ($core -notmatch ('(?m)^VERSION\s*=\s*[''\"]' + [regex]::Escape($version) + '[''\"]\s*$')) {
    throw 'The MSI and application versions must match.'
}
$output = Join-Path $windows 'output'
$work = Join-Path $windows ('build\' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $output,$work -Force | Out-Null
$name = "JSON_editor_CLI_v$version.msi"
$staged = Join-Path $work $name
$log = Join-Path $work 'build.log'
New-Item -ItemType File -Path $log -Force | Out-Null
# Build in an isolated directory; failed builds do not replace the previous successful MSI.
Push-Location $work
try {
    $arguments = @('build', $product, $ui, '-arch', 'x64', '-culture', 'en-us', '-d', "SourceRoot=$root", '-ext', 'WixToolset.UI.wixext/5.0.2', '-ext', 'WixToolset.Util.wixext/5.0.2', '-o', $staged)
    # Windows PowerShell can turn native stderr into ErrorRecords; retain diagnostics and check the exit code.
    $previousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & $wix @arguments 2>&1 | Tee-Object -FilePath $log
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $staged -PathType Leaf)) {
        throw "WiX build failed (exit $code). See $log"
    }
    $destination = Join-Path $output $name
    Copy-Item -LiteralPath $staged -Destination $destination -Force
    $hash = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $name" | Set-Content -LiteralPath (Join-Path $output 'SHA256SUMS.txt') -Encoding Ascii
    Copy-Item -LiteralPath $log -Destination (Join-Path $output 'build.log') -Force
    Write-Host "MSI: $destination"
    Write-Host "SHA-256: $hash"
    Write-Host "Build workspace: $work"
} finally { Pop-Location }
