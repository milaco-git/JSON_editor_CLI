# Windows installer development — V1.2.0 phase 2

This is the first production MSI **source checkpoint**, not a verified MSI binary or Burn bundle. The application version remains 1.2.0. WiX and .NET SDK are build-only dependencies. Run setup as the intended Windows user, not as a different administrator. The MSI targets Windows 10/11 x64 and requires an existing compatible Python with Tkinter. It does not install or remove Python.

## Build the MSI on Windows

Use the existing pinned WiX 5.0.2 toolchain and global `WixToolset.UI.wixext/5.0.2` and `WixToolset.Util.wixext/5.0.2` extensions. From the project root in PowerShell:

```powershell
.\installers\windows\Build.cmd
if ($LASTEXITCODE -ne 0) { throw 'MSI build failed; inspect the reported build log.' }
```

The script locates the source root independently of the caller's working directory, checks the toolchain and version, builds in an isolated `build/<guid>` directory and publishes `output/JSON_editor_CLI_v1.2.0.msi`, `output/SHA256SUMS.txt` and `output/build.log` after a successful WiX build. A failed build leaves any previous successful output untouched; do not install stale output after failure. The build log and source-specific `.wixpdb` are kept in the work directory. `Build.cmd` changes execution policy only for its child PowerShell process. It never installs tools or changes persistent execution policy. The generated package is unsigned; the development test should not be confused with a signed distribution release.

Run the native MSI consistency checks separately before installation:

```powershell
$msi = (Resolve-Path .\installers\windows\output\JSON_editor_CLI_v1.2.0.msi).Path
wix msi validate $msi
if ($LASTEXITCODE -ne 0) { throw 'MSI validation failed; inspect diagnostics.' }
```

The allowlist in `Product.wxs` includes the application modules, icons, launchers, MIT license and dedicated clean seed resources only. It never harvests the working `models_lib`, root settings, tests, build files, personal documents or registry exports. `UpgradeCode` and component GUIDs are stable; `ProductCode` is fixed for version 1.2.0. Allocate a new ProductCode when incrementing the product version; retain the UpgradeCode and stable component identities for unchanged resources. Do not distribute different payloads as the same released version. See [WiX v5 CLI reference](https://velopack.github.io/wix5-docs/docs/tools/wixexe/) and [quiet execution](https://docs.firegiant.com/wix/tools/wixext/quietexec/).

## Guided install and runtime checks

```powershell
$msi = (Resolve-Path .\installers\windows\output\JSON_editor_CLI_v1.2.0.msi).Path
$log = Join-Path $env:TEMP 'JSON_editor_CLI_install.log'
$p = Start-Process msiexec.exe -ArgumentList ('/i "' + $msi + '" /L*v "' + $log + '"') -Wait -PassThru
$p.ExitCode
```

The proposed wizard displays the MIT license, Python installation directory and Dark/Light initial theme, destination, optional features, and confirmation. The native feature-selection tree offers a Desktop shortcut (off by default) and CLI user PATH (on by default). Start Menu and required application files are mandatory. The default destination is `%LOCALAPPDATA%\Programs\JSON_editor_CLI`. Select a new or empty destination; a related major upgrade may reuse its registered installation directory. The prerequisite probe rejects an application destination overlapping `%LOCALAPPDATA%\JSON_editor_CLI` (including ancestors), and a nonempty unrelated directory. It does not relocate personal data. Close all editor instances before install, upgrade, repair or uninstall.

The MSI looks for a previously registered interpreter first, then standard Python.org PEP 514 `PythonCore/3.15` through `3.10` HKCU/HKLM 64-bit install-path registry entries, newest first and current-user before machine for each version. The user can correct the detected directory or specify a compatible interpreter installed elsewhere. An invalid/stale candidate does not automatically retry another interpreter; the final probe must succeed before installation. It launches the selected `python.exe` directly via WiX QuietExec, checks Python >=3.10, matching `pythonw.exe`, and creates/destroys a Tk window. This is a real runtime check, not just a registry-existence test, but its Windows behavior is not yet validated. Python is not launched during removal or repair so these can work even if Python has been removed. In case of failure, search the verbose log for `VerifyRuntime` or `WixQuietExec`. This checkpoint does not yet provide automatic Python installation, a dynamic list of all Python providers, or a retry-in-place dialog for a failed probe.

For explicit command-line configuration use MSI public properties `PYTHONDIR`, `INSTALLFOLDER` and `INITIALTHEME` (`dark` or `light`), using full paths and appropriate Windows quoting. Optional features can be selected in the wizard or with `ADDLOCAL=MainFeature,PathFeature,DesktopFeature` in a silent install. Only include the desired optional features. Silent mode skips the wizard, not the first-install runtime probe. Silent and upgrade feature migration require native verification. MSI installation status codes 0 and 3010 indicate success (3010 requests reboot); 1602 means cancelled, 1603 is a general failure requiring log inspection.

## Installed usage

Open from Start Menu (or optional Desktop shortcut); the shortcut targets the selected `pythonw.exe` directly. To use the CLI, open a **new terminal** after setup:

```powershell
Get-Command json_editor_cli
json_editor_cli --version
json_editor_cli --model-library-info
json_editor_cli --list-models
```

If the terminal still has a stale PATH, sign out/in or launch a fresh shell from Explorer. If PATH integration was not selected, use the full path to `launchers\json_editor_cli.cmd` in the installed application. The launcher selects Installed mode, preserves the caller's working directory, and returns the CLI exit code. For a registered application directory it uses the MSI-selected interpreter recorded under `HKCU\Software\JSON_editor_CLI\Installer`; a missing configured interpreter is reported rather than silently substituted. An explicit `JSON_EDITOR_PYTHON` environment override is still supported. Unregistered development copies use the PATH fallback. The GUI entry point selects Installed mode and suppresses bytecode generation; the CLI launcher passes `-B`. No `.json` file association is changed.

The registered InitialTheme is used only when the default installed settings file is absent, by the matching application directory. Existing settings, explicit settings overrides and portable settings are never rewritten to force the installer theme. An installed settings file deleted later can be re-created with the registered initial theme. Data remain in `%LOCALAPPDATA%\JSON_editor_CLI`, outside all MSI-managed files and registry component keys. There is no automatic portable-to-installed data migration.

## Repair and uninstall

Reopen the original MSI to use its Repair/Remove maintenance dialog, or use Windows Apps & features. Change/relocation is disabled in this checkpoint. For explicit repair, use `msiexec /fa` with the full MSI path; for uninstall:

```powershell
$log = Join-Path $env:TEMP 'JSON_editor_CLI_uninstall.log'
$p = Start-Process msiexec.exe -ArgumentList ('/x "' + $msi + '" /L*v "' + $log + '"') -Wait -PassThru
$p.ExitCode
```

Only installer-owned files, shortcuts, registry values and the optional PATH entry are scheduled for removal. Empty directory cleanup is authored, including the shared `Programs` parent only when empty (required for profile-directory cleanup); no wildcard file removal or recursive directory deletion is present. Unexpected files in the application folder may remain. Python, user data and custom external libraries are retained. The optional, explicitly confirmed user-data deletion requested for the final installer is deferred, not implemented in this MSI. Do not manually delete user data as part of normal acceptance testing. If a rebuilt MSI of the same version was already installed during development, uninstall the earlier test package before installing the new test build.

## Native acceptance matrix (pending)

| Test | Expected behavior |
|---|---|
| WiX build and `wix msi validate` | Successful compilation and ICE checks; investigate every diagnostic |
| Fresh install, default path | Registered per-user app, Start Menu, Python/Tk verified |
| Custom empty path with spaces | Correct files, launchers, shortcuts and PATH |
| Optional Desktop and PATH | Each selected option installed; each deselected option absent |
| Dark/Light setup | Correct theme on first-use with no existing settings; preserve existing settings |
| Missing, stale or incompatible Python | Clean installation failure with diagnostic; no application files written |
| Unrelated nonempty destination or user-data directory | Reject without overwriting existing files |
| CLI from another working directory | Correct version, paths, output and exit code; no GUI on help/version |
| Start Menu GUI | Correct installed data root and no console |
| Repair | Restore a missing installer-owned file, preserve personal data |
| Uninstall | Remove installer resources and PATH entry, retain Python and personal data |
| Major upgrade | Test with a separate higher-version package, stable UpgradeCode and new ProductCode; preserve data and prior feature choices |

Use a disposable Windows user or VM for clean-install, missing-Python, custom-directory and uninstall scenarios. Back up existing personal data before testing. Do not remove the working Python installation on the development PC just to simulate missing prerequisites. Native Windows compilation and tests have not been performed in the Linux authoring environment.

## Phase 1 runtime reference

## Layout and first use

- Application files: eventually `%LOCALAPPDATA%\Programs\JSON_editor_CLI` by default (or a user-selected folder). Include the whole `launchers/` and `installers/windows/resources/defaults/` trees at their relative locations.
- Installed user data: `%LOCALAPPDATA%\JSON_editor_CLI` (an absolute `LOCALAPPDATA` is required). This includes `json_editor_settings.json`, `models_lib/` and `preferences.json` (geometry/font/view). Relative configured library paths resolve against this data root. Absolute library paths are unchanged. Explicit CLI document/model/output paths and `--model-library` remain relative to the caller's working directory when relative; `JSON_EDITOR_SETTINGS` retains its existing absolute/working-directory-relative semantics.
- Portable: `python json_editor.py` defaults to portable, unless `JSON_EDITOR_MODE=installed` was explicitly supplied. Settings and relative library paths remain application-root-relative by default; geometry/font/view retain their legacy per-user location. No automatic migration between modes. The installed launchers select installed mode explicitly, rather than detecting installation by folder name.
- `resources/defaults/` contains the clean, version-controlled seed settings and library. Do not copy a developer's personal library into this directory. The installed settings are seeded only if the default file is absent and no explicit `JSON_EDITOR_SETTINGS` override is set. The default library is seeded when its registry is requested and its directory does not exist. An existing directory, even an empty one or one missing a registry, is never merged or re-seeded. A missing settings file can be re-created from defaults. Existing settings, custom libraries, preferences and models are not rewritten during initialization. No automatic copying of legacy preferences or personal models.
- Cooperative exclusive initialization locks prevent simultaneous seed writers. A concurrent initializer may return a busy error; retry. If a process was killed and left an initialization lock in the user data directory, remove that lock only after confirming no process is initializing data. Library seed staging uses a temporary directory on the same filesystem and publishes the whole directory. There is no guarantee against arbitrary non-cooperating external writers or power loss.
- `--help` and `--version` do not create user data. Library and settings commands can initialize defaults on first use; `--model-library` bypasses default library seeding. An explicit settings override is never automatically seeded, but when using its default library configuration the installed library can still be initialized. No document metadata is persisted.

## Test launchers before MSI

From the application root, PowerShell:

```powershell
.\launchers\json_editor_cli.cmd --version
.\launchers\json_editor_cli.cmd --model-library-info
.\launchers\json_editor_cli.cmd --list-models
```

The CLI launcher uses `python.exe` on PATH for development or the explicit `JSON_EDITOR_PYTHON` environment variable (full path to a compatible console interpreter, without surrounding quotes). It preserves the caller's working directory and returns the CLI exit code. This describes the original Phase 1 development launcher; the Phase 2 registered interpreter and optional user PATH are described above. The GUI entry point must be launched with the matching `pythonw.exe` to avoid a console, not rely on `.pyw` file association:

```powershell
$pythonw = Join-Path (Split-Path (Get-Command python.exe).Source) 'pythonw.exe'
Start-Process -FilePath $pythonw -ArgumentList ('"' + (Join-Path $PWD 'launchers\json_editor_gui.pyw') + '"')
```

Use a temporary data root for a clean development test if desired: save `$env:LOCALAPPDATA`, set it to an absolute temporary directory in the same PowerShell session, then restore it after the editor exits. Never delete existing real user data as part of testing. Launchers do not configure PATH themselves. The Phase 2 MSI source extends this runtime; native validation and Burn are still pending.


## Phase 3 — Burn setup (source checkpoint)

Build the complete setup on the Windows development PC:

```powershell
.\installers\windows\BuildSetup.cmd
```

This downloads the official Python 3.14.11 x64 traditional installer at build time, verifies its published SHA-256 and Authenticode signature (Python Software Foundation), rebuilds the MSI and embeds both packages in a Burn EXE. The pinned release is documented at https://www.python.org/downloads/release/python-31411/. For an already downloaded identical installer, use `BuildSetup.cmd -PythonInstaller "C:\Downloads\python-3.14.11-amd64.exe"`. No executable is included in the source archive. Build.cmd remains MSI-only. Output contains the MSI, Setup EXE and SHA256SUMS.txt for both. Do not distribute output following any failed build: an older EXE might remain alongside a newer MSI. The unsigned setup requires native compilation and validation.

The standard Burn license page explicitly describes conditional Python installation and consent before Install. Python is installed for the current user with Tcl/Tk, without Python PATH or file-association changes. Burn uses standard PythonCore 3.10–3.15 registry presence as a preliminary detection, not a runtime test. A registered interpreter with missing Tk or stale paths may block MSI installation; correct the interpreter in the MSI wizard or repair Python manually. Nonstandard unregistered interpreters are not discovered by Burn; use standalone MSI to select them without installing another Python. The MSI performs the real runtime probe. For interactive install the bundle requests the MSI wizard. Python is permanent: uninstall, rollback, or cancellation after Python setup will not remove it. The user may manage Python separately. Existing user data remains outside installer ownership. Optional explicit data deletion is deferred. Silent/maintenance flows are not yet validated; use interactive setup for acceptance.

Test on a disposable Windows VM or account: existing compatible Python (skip prerequisite), clean machine (install prerequisite with consent), stale registry/missing Tk (fail safely), cancel before and after Python, custom MSI options, launchers, repair, uninstall (retain Python and personal data), standalone MSI-to-bundle transition and upgrade. Test offline on a clean machine to verify the embedded prerequisite is sufficient. Do not uninstall the development Python to simulate a clean machine. Run `Start-Process` with `-Wait -PassThru` and `-log` to collect the Burn log. No native Windows build or bundle execution was performed by the authoring environment.

### Phase 3 revision 2 — build log

The bundle build pre-creates bundle-build.log before invoking WiX. An empty log is valid when WiX succeeds without output. Check the build exit code and generated artifacts; an empty log alone does not establish success.


## Phase 4 — optional uninstall cleanup and complete packaging

### Uninstall choices

The MSI maintenance dialog reached by opening the installed version's MSI and choosing Remove, and the Burn repair/uninstall page, have two independent unchecked boxes: remove installed personal data and confirm permanent deletion. Selecting neither or only one preserves data. Direct Windows Apps uninstall flows that bypass the MSI wizard retain data unless both explicit properties are supplied. Standard repair, upgrade, cancellation and rollback do not request cleanup. The bundle passes both properties only on the explicit uninstall action. Close the editor and back up data before any removal. The cleanup runs at MSI commit as the installing user without Python. Its fixed scope is the OS-verified local data directory `%LOCALAPPDATA%\JSON_editor_CLI`: `json_editor_settings.json`, `preferences.json`, and the default `models_lib` subtree. Unknown root entries, custom library directories outside the default subtree, external source documents, portable preferences and Python are never intentionally removed. Nothing follows paths from settings or the model registry. Reparse points or library/initialization locks cause refusal. Unknown files inside the default Model Library are part of the selected library removal. No recursive Remove-Item is used by production cleanup. Close other writers; the script cannot guarantee protection from concurrent non-cooperating path replacement, read-only/locked files or power loss. Cleanup failures are logged and do not reverse a successful application uninstall. Verify the retained/deleted data and MSI log. Deletion is permanent, not sent to Recycle Bin.

For **explicit unattended deletion only** after a backup and confirmation, use both properties/variables. Omit them for the normal safe uninstall. These command paths are examples for native Windows acceptance; their behavior has not been executed in the authoring environment.

```powershell
# MSI-only installation, using the same installed-version MSI:
msiexec.exe /x "C:\path\JSON_editor_CLI_v1.2.0.msi" /qn REMOVEEDITORPERSONALDATA=1 CONFIRMEDITORPERSONALDATA=1 /L*v "C:\path\cleanup.log"
# Burn installation (run the installed-version bundle):
& "C:\path\JSON_editor_CLI_Setup_v1.2.0.exe" /uninstall /quiet RemovePersonalData=1 ConfirmPersonalData=1 /log "C:\path\setup-cleanup.log"
```

### Complete build

```powershell
.\installers\windows\BuildAll.cmd
# Optional cached official prerequisite and explicit build Python:
.\installers\windows\BuildAll.cmd -PythonInstaller "C:\Downloads\python-3.14.11-amd64.exe" -PythonExe "C:\Program Files\Python314\python.exe"
```

Requires the same WiX 5.0.2 and extensions, Windows PowerShell, and Python 3.10+ for portable packaging. Build.cmd and BuildSetup.cmd remain available. BuildAll uses a fresh `build/release-*` staging directory; native `wix msi validate` must succeed before publishing. The version-controlled `resources/portable_manifest.txt` lists every approved source/document/test/resource path. Maintain it when adding files. The portable ZIP uses the clean seed settings and models, never the developer's mutable `models_lib` or `json_editor_settings.json`. It excludes Git internals, output, build caches and unlisted files. ZIP CRC/content and basic binary headers are checked; SHA256SUMS.txt lists the ZIP/MSI/EXE and is checked after publication. `output/logs/` contains the three build/validation logs. Unrelated output files are preserved. Failed compilation or validation does not replace the previous release outputs. A replacement failure attempts to restore previous named files; concurrent builds and abrupt interruption are not a transactional group. Always verify the checksums and require a successful exit before distribution. The MSI and EXE are unsigned; hash checks are integrity checks, not publisher authentication. No real native package is included in this source checkpoint.

### Windows acceptance

The Phase 2/3 development packages share the 1.2.0 ProductCode/version. Uninstall the earlier test package using its original installer first (preserve data), then build/install the Phase 4 candidate. Do not treat same-version reinstall as a major-upgrade test. Keep earlier artifacts separately. Run `python -m unittest discover -s tests -v` (87 tests expected on Windows; the isolated PowerShell cleanup test uses temporary files and a junction, not actual user data). Use a disposable VM/account for irreversible cleanup, old/new package upgrade tests, and offline missing-Python installation. Verify default keep, each opt-in separately, both opt-ins, cancel, repair, silent keep and explicit cleanup, external files and custom libraries, reparse-point refusal, Python retention, and reinstallation. Verify the actual MSI commit-action log, not merely the bundle success screen. Native compilation and execution of Phase 4 are pending.


## Phase 4 revision 2 — Windows validation corrections

User log: initial BuildAll failed because Python discovery returned two executables. The manually corrected selection succeeded and built MSI and Burn; native MSI validation then stopped with exit 204 (ICE34 and ICE69 errors, ICE03 and ICE91 warnings). Previous release output was preserved according to the log. Approved corrective requirements 022–030 are addressed at source level. The selector chooses the first real PATH executable and rejects WindowsApps aliases, including explicit aliases. The existing version probe remains mandatory. The radio control now uses an independent defaulted EditorTheme property; INITIALTHEME retains its original explicit > saved > dark precedence and receives the UI selection on Next. Both shortcuts use INSTALLFOLDER-relative launcher arguments. The long fixed runtime and encoded cleanup payloads are stored in private Property table entries and expanded by the existing short type-51 Custom Actions. No cleanup code, consent guards, execution context, rollback behavior, component identities or application modules changed. ICE91 warnings are expected for the deliberately per-user-only package (Scope=perUser and NOT ALLUSERS launch condition); no ICE suppression is introduced. All validation remains enabled. Native compilation, ICE results, theme UI, property expansion and uninstall execution require Windows confirmation. Linux: 85 distinct passes and two Windows-only skips across runs; full run timed out during Installed tests, and remaining groups were rerun. No commit/push performed.
