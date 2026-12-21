# Windows-only test. Always use an isolated temporary directory, never real user data.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\scripts\remove_personal_data.ps1')
$testRoot = Join-Path ([IO.Path]::GetTempPath()) ('JSON_editor_CLI-cleanup-test-' + [Guid]::NewGuid().ToString('N'))
$local = Join-Path $testRoot 'local'
$data = Join-Path $local 'JSON_editor_CLI'
$library = Join-Path $data 'models_lib'
$external = Join-Path $testRoot 'external'
$link = Join-Path $library 'external-link'
function Assert-True([bool]$Value, [string]$Message) { if (-not $Value) { throw $Message } }
try {
    New-Item -ItemType Directory -Path $library,$external -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $data 'json_editor_settings.json') -Value '{}'
    Set-Content -LiteralPath (Join-Path $data 'preferences.json') -Value '{}'
    Set-Content -LiteralPath (Join-Path $library 'model.json') -Value '{}'
    Set-Content -LiteralPath (Join-Path $external 'model.json') -Value '{"external":true}'
    Set-Content -LiteralPath (Join-Path $data 'unrelated.json') -Value '{"keep":true}'
    # A lock prevents any cleanup.
    $lock = Join-Path $library '.models_library.json.lock'
    Set-Content -LiteralPath $lock -Value 'test'
    $refused = $false
    try { Remove-EditorPersonalData $local } catch { $refused = $true }
    Assert-True $refused 'Cleanup must refuse a locked library.'
    Assert-True (Test-Path -LiteralPath (Join-Path $data 'json_editor_settings.json')) 'Preflight must preserve settings.'
    Remove-Item -LiteralPath $lock
    # Junctions are available on Windows without developer mode or symlink privileges.
    New-Item -ItemType Junction -Path $link -Target $external | Out-Null
    $refused = $false
    try { Remove-EditorPersonalData $local } catch { $refused = $true }
    Assert-True $refused 'Cleanup must refuse a reparse point.'
    Assert-True (Test-Path -LiteralPath (Join-Path $library 'model.json')) 'Preflight must preserve models.'
    [IO.Directory]::Delete($link, $false)
    Remove-EditorPersonalData $local
    Assert-True (-not (Test-Path -LiteralPath $library)) 'Default library was not removed.'
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $data 'json_editor_settings.json'))) 'Settings were not removed.'
    Assert-True (-not (Test-Path -LiteralPath (Join-Path $data 'preferences.json'))) 'Preferences were not removed.'
    Assert-True (Test-Path -LiteralPath (Join-Path $data 'unrelated.json')) 'An unrelated document was removed.'
    Assert-True (Test-Path -LiteralPath (Join-Path $external 'model.json')) 'An external document was removed.'
    Remove-EditorPersonalData $local
    Assert-True (Test-Path -LiteralPath (Join-Path $data 'unrelated.json')) 'Repeated cleanup removed unrelated data.'
    Write-Output 'Personal-data removal tests passed.'
} finally {
    # Remove the junction itself first, even if an earlier assertion failed.
    if (Test-Path -LiteralPath $link) { [IO.Directory]::Delete($link, $false) }
    if (Test-Path -LiteralPath $testRoot) { Remove-Item -LiteralPath $testRoot -Recurse -Force }
}
