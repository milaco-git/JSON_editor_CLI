# Exercise selection with mocked command discovery and temporary paths only.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\scripts\select_build_python.ps1')
$root = Join-Path ([IO.Path]::GetTempPath()) ('editor-python-' + [Guid]::NewGuid().ToString('N'))
try {
    $aliasPath = Join-Path $root 'Microsoft\WindowsApps\python.exe'
    $first = Join-Path $root 'Python First\python.exe'
    $second = Join-Path $root 'Python Second\python.exe'
    foreach ($path in @($aliasPath, $first, $second)) {
        New-Item -ItemType Directory -Path (Split-Path -Parent $path) -Force | Out-Null
        New-Item -ItemType File -Path $path -Force | Out-Null
    }
    function Get-Command {
        param($Name, $CommandType, [switch]$All, $ErrorAction)
        foreach ($path in $candidates) { [pscustomobject]@{Source = $path} }
    }
    $candidates = @($aliasPath, $first, $second)
    if ((Select-EditorBuildPython) -cne $first) { throw 'Automatic selection did not choose the first real executable.' }
    if ((Select-EditorBuildPython -PythonExe $second) -cne $second) { throw 'Explicit selection failed.' }
    $candidates = @($aliasPath)
    $refused = $false
    try { Select-EditorBuildPython | Out-Null } catch { $refused = $true }
    if (-not $refused) { throw 'Alias-only discovery was not refused.' }
    $refused = $false
    try { Select-EditorBuildPython -PythonExe $aliasPath | Out-Null } catch { $refused = $true }
    if (-not $refused) { throw 'Explicit alias was not refused.' }
    Write-Output 'Build Python selection tests passed.'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
}
