# JSON_editor_CLI — V1.0.0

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
- [Validation V1](VALIDATION_V1.md): tests and platform limits.

## Editing session and appearance

The main tree has **Model**, **Model Path** and **Modified** between Value and Valid. Model and Model Path identify the model used during this editing session; Modified is a red check when a value has been manually changed relative to its original value. These indicators and original values are RAM-only. Save / Save As preserve them while the document remains open; Open / Reload / Close discard them. No additional document files are created. View toggles each session column; node menus allow Show Original Value, Restore Original Value, Show Model Information, Copy Model Path, Show Model in File Explorer and Clear Model Reference. Restore and Clear Model Reference are undoable.

Manage Models shows the effective absolute library directory and registry file and the original **Import Path** of each model. V5 registry entries using `source_path` are migrated to `import_path` with atomic replacement and the library lock. If the registry cannot be written, the migrated entries remain available in memory and a warning is reported. Bundled models without known provenance have no import path. The archived model itself is still independent of the import source.

View → Light theme / Dark theme saves `appearance.theme` immediately in `json_editor_settings.json`. Startup restores this setting. `--theme` overrides it for that run only; `--set-setting appearance.theme light` changes the permanent setting. The default is dark if the setting is absent or invalid. Existing per-user geometry/font/view preferences remain separate from the shared theme. Drag-and-drop is intentionally unsupported.

## Migration from JSON Editor Standalone V6.0.0

V1.0.0 is the first baseline under the JSON_editor_CLI name, derived from the previous editor V6.0.0 without removing its editing functions. Extract separately; keep the original installation and back up your documents, settings and library. To migrate a personal library, copy the complete legacy `ModelsLib/` archive (including its registry) into a separate directory, then configure `model_library.directory` to that directory, or replace the bundled `models_lib/` directory with the backed-up copy after checking for conflicts. When copying legacy settings, explicitly change `model_library.directory` from `ModelsLib` to `models_lib` if using the new default location. Existing custom paths remain valid and are not rewritten automatically. Verify with `--model-library-info`, `--list-models` and `--validate-model-library`. Do not merge registries blindly. The registry format is unchanged; older `source_path` entries are normalized to `import_path` as before. Legacy CLI aliases and the per-user GUI preferences location remain compatible. Standard JSON documents need no migration. No session metadata is persisted.

## Project governance

See [project context](docs/PROJECT_CONTEXT.md), [instructions](docs/PROJECT_INSTRUCTIONS.md), [requirements](docs/REQUIREMENTS.md), [design decisions](docs/DESIGN_DECISIONS.md), [coding rules](docs/CODING_RULES.md), [history](docs/DEVELOPMENT_HISTORY.md) and [next steps](docs/NEXT_DEVELOPMENT_STEPS.md). Historical records under `docs/history/` refer to the predecessor project, not current validation. The former examples directory has been removed; the regression JSON fixture is under `tests/fixtures/`.
