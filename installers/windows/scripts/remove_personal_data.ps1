# Functions only. The MSI build embeds these functions and calls the entry point
# from a user-impersonated commit action, after explicit double consent.
$ErrorActionPreference = 'Stop'

function Assert-PlainPath([string]$Path) {
    # Reject redirected roots, junctions, symbolic links and other reparse points.
    $current = [IO.Path]::GetFullPath($Path)
    while ($current) {
        $item = Get-Item -LiteralPath $current -Force -ErrorAction Stop
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Personal-data cleanup refused a reparse point: $current"
        }
        $parent = [IO.Path]::GetDirectoryName($current)
        if (-not $parent -or $parent -eq $current) { break }
        $current = $parent
    }
}

function Get-ExistingItem([string]$Path) {
    try { Get-Item -LiteralPath $Path -Force -ErrorAction Stop }
    catch [System.Management.Automation.ItemNotFoundException] { return }
}

function Get-CleanupTree([string]$Path) {
    Assert-PlainPath $Path
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.Name -like '.*.lock') { throw "A Model Library lock exists: $Path" }
    if ($item.PSIsContainer) {
        # Never use recursive Remove-Item. Enumerate without following links.
        foreach ($child in Get-ChildItem -LiteralPath $Path -Force) {
            Get-CleanupTree $child.FullName
        }
    }
    $item
}

function Remove-EditorPersonalData([string]$LocalAppData) {
    if ($LocalAppData -notmatch '^[A-Za-z]:[\\/]') { throw 'An absolute local application-data path is required.' }
    Assert-PlainPath $LocalAppData
    $root = Join-Path ([IO.Path]::GetFullPath($LocalAppData)) 'JSON_editor_CLI'
    $data = Get-ExistingItem $root
    if (-not $data) { Write-Output 'No installed editor data exists.'; return }
    Assert-PlainPath $root
    if (-not $data.PSIsContainer) { throw 'The editor data root is not a directory.' }
    # Refuse cleanup during initialization; do not remove locks owned by a process.
    if (Get-ChildItem -LiteralPath $root -Force | Where-Object { $_.Name -like '.*.init.lock' -or $_.Name -like '.library-seed-*' }) {
        throw 'Editor data initialization may be active. Close the editor and inspect the data manually.'
    }
    $items = @()
    foreach ($name in @('json_editor_settings.json', 'preferences.json', 'models_lib')) {
        $path = Join-Path $root $name
        $item = Get-ExistingItem $path
        if (-not $item) { continue }
        if (($name -eq 'models_lib') -ne [bool]$item.PSIsContainer) { throw "Unexpected data type: $path" }
        $items += @(Get-CleanupTree $path)
    }
    # The complete preflight above must succeed before removing anything.
    foreach ($item in $items) {
        Assert-PlainPath $item.FullName
        if ($item.PSIsContainer) {
            [IO.Directory]::Delete($item.FullName, $false)
        } else {
            [IO.File]::Delete($item.FullName)
        }
    }
    # Unknown files/directories in the data root are deliberately retained.
    Assert-PlainPath $root
    if (@(Get-ChildItem -LiteralPath $root -Force).Count -eq 0) { [IO.Directory]::Delete($root, $false) }
    Write-Output 'Requested installed editor data removed. External libraries and Python were not touched.'
}

function Invoke-EditorPersonalDataRemoval {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    if ($identity.User.Value -in @('S-1-5-18', 'S-1-5-19', 'S-1-5-20')) { throw 'Cleanup must run as the installing user, not a service account.' }
    $local = [Environment]::GetFolderPath([Environment+SpecialFolder]::LocalApplicationData)
    if (-not $local -or -not $env:LOCALAPPDATA -or [IO.Path]::GetFullPath($local) -ne [IO.Path]::GetFullPath($env:LOCALAPPDATA)) {
        throw 'The current user local application-data path could not be verified.'
    }
    Remove-EditorPersonalData $local
}
