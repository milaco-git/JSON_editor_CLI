# JSON_editor_CLI — V1.2.0 (Phase 4 release candidate source checkpoint)

Generic JSON document editor, GUI and headless CLI. Python 3.10+ and Tkinter for GUI; no third-party Python packages. Independent of XF, VS Code and any IDE.

## Quick start (Windows / PowerShell)

Extract into a new directory and enter the directory containing `json_editor.py`.

```powershell
python -m tkinter
python json_editor.py --version
python json_editor.py --file tests/fixtures/settings.json --expand-all
python json_editor.py --help
```

A bundled `models_lib/device.json` model is already registered. Use **Models → Manage Models** to import more JSON files; each is copied into the archive. **File → New from Model** and node **Insert from Model / Replace from Model** choose an available model at the point of use. No global active model. Model data are copied independently into the document. Use **File → Add to Model Library** for the current saved document, with a Save and Add prompt if dirty, and an external modification check. Source files outside the archive are not changed by imports. See [Model Library](docs/MODEL_LIBRARY.md).

Copy: the JSON Preview button and Tools → Copy text copy the complete current document including unsaved changes; right-click the preview to copy selected text or the entire document if nothing is selected. Node Copy text copies a named key and its full value as a valid JSON object, or an array element/root value as JSON. Line numbers and visual wrapping are not copied. Copy JSON Pointer remains separate.

```powershell
python json_editor.py --file "E:/Test/settings.json"
python json_editor.py --new "E:/Test/new.json"
python json_editor.py --file tests/fixtures/settings.json --theme light --select /devices/0/name
python json_editor.py --list-models
python json_editor.py --file tests/fixtures/settings.json --print-node /build
```

- [User guide](docs/USER_GUIDE.md): menu, editing and validation.
- [CLI reference](docs/CLI_REFERENCE.md): all options, syntax and exit codes.
- [Model library](docs/MODEL_LIBRARY.md): archive, configuration and safeguards.
- [Architecture](docs/ARCHITECTURE.md): shared services and limitations.
- [Validation V1.1 checkpoint](VALIDATION_V1.1.md): tests and platform limits.

## Editing session and appearance

The main tree has **Model**, **Model Path** and **Modified** between Value and Valid. Model and Model Path identify the model used during this editing session; Modified is a red check when a value or its direct container structure has changed relative to its original reference (including insertion from a model). These indicators and original values are RAM-only. Save / Save As preserve them while the document remains open; Open / Reload / Close discard them. No additional document files are created. View toggles each session column; node menus allow Show Original Value, Restore Original Value, Show Model Information, Copy Model Path, Show Model in File Explorer and Clear Model Reference. Restore and Clear Model Reference are undoable.

Manage Models shows the effective absolute library directory and registry file and the original **Import Path** of each model. V5 registry entries using `source_path` are migrated to `import_path` with atomic replacement and the library lock. If the registry cannot be written, the migrated entries remain available in memory and a warning is reported. Bundled models without known provenance have no import path. The archived model itself is still independent of the import source.

View → Light theme / Dark theme saves `appearance.theme` immediately in `json_editor_settings.json`. Startup restores this setting. `--theme` overrides it for that run only; `--set-setting appearance.theme light` changes the permanent setting. The default is dark if the setting is absent or invalid. Existing per-user geometry/font/view preferences remain separate from the shared theme. Drag-and-drop is intentionally unsupported.

## Migration from JSON Editor Standalone V6.0.0

V1.0.0 is the first baseline under the JSON_editor_CLI name, derived from the previous editor V6.0.0 without removing its editing functions. Extract separately; keep the original installation and back up your documents, settings and library. To migrate a personal library, copy the complete legacy `ModelsLib/` archive (including its registry) into a separate directory, then configure `model_library.directory` to that directory, or replace the bundled `models_lib/` directory with the backed-up copy after checking for conflicts. When copying legacy settings, explicitly change `model_library.directory` from `ModelsLib` to `models_lib` if using the new default location. Existing custom paths remain valid and are not rewritten automatically. Verify with `--model-library-info`, `--list-models` and `--validate-model-library`. Do not merge registries blindly. The registry format is unchanged; older `source_path` entries are normalized to `import_path` as before. Legacy CLI aliases and the per-user GUI preferences location remain compatible. Standard JSON documents need no migration. No session metadata is persisted.

## Project governance

See [project context](docs/PROJECT_CONTEXT.md), [instructions](docs/PROJECT_INSTRUCTIONS.md), [requirements](docs/REQUIREMENTS.md), [design decisions](docs/DESIGN_DECISIONS.md), [coding rules](docs/CODING_RULES.md), [history](docs/DEVELOPMENT_HISTORY.md) and [next steps](docs/NEXT_DEVELOPMENT_STEPS.md). Historical records under `docs/history/` refer to the predecessor project, not current validation. The former examples directory has been removed; the regression JSON fixture is under `tests/fixtures/`.

## V1.1.0 development checkpoint — editor features

This package implements requirements JSON-CLI-V1.1-001–012 and test portability corrections 053–056. Revision 2 corrected test portability and passed all 53 tests on Windows according to the user. Revision 3 implements 057–063: inserting from a model marks the direct receiving container, while the inserted nodes start unmodified. The user confirmed 57/57 Windows tests and manual validation for revision 3; v1.1.0 was merged and tagged, as confirmed by the user's Git output. This V1.2.0 checkpoint derives from the renamed V1.1.0 Alpha archive. Windows installers and GitHub Actions remain pending. Preserve both stable tags.

Settings → Editor Settings now includes a Color theme choice (Dark/Light). Apply persists the selection and updates View immediately; Cancel discards dialog changes. Restore Defaults stages Dark until Apply. A theme-only Apply preserves the currently loaded library and invocation override.

Node Actions → Save Selected as Model and Add to Library exports the selected in-memory value to a separate file and registers a physical copy in the current library. No document save is required. The existing export-only operation is unchanged. Choose an export location outside the archive directory and application settings. A cancelled or failed registration leaves a successfully exported file available. For headless use:

```powershell
python json_editor.py --file tests/fixtures/settings.json --export-and-register-model /build "build_model.json"
```

This explicit operation writes to the configured library. Use a separate test library for experiments. Back up personal models and settings before applying the checkpoint to a working copy; do not overwrite them with the distributed defaults.

## V1.2.0 phase 1 — installed and portable runtime

The application reports version 1.2.0. The portable entry point and CLI syntax remain compatible. The new installed launchers select a separate user data root under `%LOCALAPPDATA%\JSON_editor_CLI`; seed resources are independent of the portable working library. See [Windows installer development](installers/windows/README.md) for precise layout, first-use behavior, launcher usage, safety limits and remaining installer work. See [V1.2 validation](VALIDATION_V1.2.md). The MSI and Burn sources, optional confirmed data cleanup and BuildAll.cmd release pipeline are included. Native Windows compilation and acceptance of Phase 4 are pending. No installer binaries are included.

## Build the Windows MSI (phase 2)

From PowerShell on a Windows x64 development machine with WiX 5.0.2 and the pinned UI/Util extensions:

```powershell
.\installers\windows\Build.cmd
```

See [Windows MSI build and acceptance guide](installers/windows/README.md) for native validation, guided install, repair and uninstall. Application/user data separation is retained. The generated MSI requires an existing Python with Tkinter. The build has not yet been executed on native Windows for this source checkpoint.

## V1.2.0 phase 3 — Burn setup sources

Run `.\installers\windows\BuildSetup.cmd` on Windows to build the MSI and an embedded Python prerequisite bundle. The existing MSI-only Build.cmd is unchanged. See [installer guide](installers/windows/README.md#phase-3--burn-setup-source-checkpoint) for prerequisite consent, pinning and acceptance tests. Native Burn validation is pending.


## Windows release packaging (Phase 4)

On the Windows development PC with the pinned WiX 5.0.2 toolchain and Python 3.10+:

```powershell
.\installers\windows\BuildAll.cmd
```

This builds MSI and Burn in fresh staging, runs native MSI validation, creates a clean portable/source ZIP from an explicit manifest and checks the SHA-256 of all three packages before publishing. See [installer guide](installers/windows/README.md) for individual builds, uninstall options and acceptance procedures. Personal data is preserved by default. Optional cleanup requires two confirmations and is limited to the installed default settings, preferences and Model Library. Python and external libraries remain outside its scope. The Phase 4 packages are unsigned and not yet accepted for publication.
