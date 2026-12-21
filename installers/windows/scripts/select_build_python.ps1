# Resolve one build interpreter, never a Windows Store execution alias.
function Select-EditorBuildPython([string]$PythonExe) {
    if ($PythonExe) {
        $selected = (Resolve-Path -LiteralPath $PythonExe -ErrorAction Stop).Path
    } else {
        $selected = Get-Command python.exe -CommandType Application -All -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' -and (Test-Path -LiteralPath $_.Source -PathType Leaf) } |
            Select-Object -First 1 -ExpandProperty Source
    }
    if (-not $selected -or $selected -like '*\Microsoft\WindowsApps\*' -or -not (Test-Path -LiteralPath $selected -PathType Leaf)) {
        throw 'No suitable Python executable was found. Specify -PythonExe with a real interpreter path.'
    }
    return $selected
}
