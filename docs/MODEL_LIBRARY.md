# Model Library

`models_lib` is the default physical archive at the editor project root. `models_library.json` indexes archived files by relative filename. The default example is registered. Any standard JSON value can be used as a model; source path may be absolute or relative to the caller's current working directory. Imports validate and preserve source bytes, including formatting. The `import_path` is informational, not a dependency. V5 used `source_path`; it is normalized on load and the registry is atomically migrated under the library lock. If migration cannot be persisted, a warning is retained and normalized entries remain in memory. An existing `import_path` takes precedence if both keys are present. No model content is changed. Moving/copying the entire library directory preserves the archive and references.

```json
{
    "version": 1,
    "models": [{"name": "device.json", "path": "device.json"}]
}
```

Settings (`json_editor_settings.json` next to the executable script, optional `JSON_EDITOR_SETTINGS` environment override) set `model_library.directory`, `registry_file`, `auto_load`, `auto_save`. Relative directory is resolved against the editor root, not cwd. The registry name must be a simple filename. CLI `--model-library PATH` overrides the registry for that invocation; its parent is the archive directory. `--no-model-library` suppresses automatic population of the GUI; explicit Manage Models/Reload loads it. Explicit CLI library operations always load the registry. GUI changes persist automatically or ask for approval if auto_save is false; CLI explicit changes commit immediately. Changing paths does not silently migrate files.

Manage Models displays the effective absolute Library Directory and Registry File and the Import Path of each model (blank if unknown), with copy and open-directory actions. Import one or more files, inspect preview and validity, reload, validate. Per-row Actions and right-click: show info, open archived file for editing, rename, duplicate, validate, export, show directory, unregister or delete. Unregister removes only the index entry; Delete removes the archive and index after confirmation; external source is not deleted. If the file was already in the archive directory, it is registered in place. Name conflicts ask Replace / different name / Cancel, CLI default refuses and --force explicitly replaces (case-only filename collisions rejected for portability). Missing or invalid registered models remain indexed and cannot be selected. A corrupt registry is not overwritten. Fix it externally or select another registry, then Reload. Before use, models are reread and validated. A model edited externally is reflected on reload/use; source file edits outside the archive have no effect.

File → Add to Model Library checks saved state and validates disk vs current data. Save and Add confirms dirty/new documents, saves successfully and rereads the file. If an external semantic change is detected against the last saved state before saving, the operation stops. The comparison is of parsed JSON in normal serialization, not timestamps/byte formatting. Cancelled or failed save does not import. Node Save Selected as Model exports the selected value as a regular JSON file, which can then be imported.

Archive and registry writes use atomic replacement individually. Library mutation rollback restores archive state on ordinary caught errors. A lock file `.<registry>.lock` guards cooperating editor/CLI writers; after abnormal termination remove a stale lock only after ensuring no writer is running. This is not a crash-proof two-file database transaction. Avoid modifying the library directly from other processes during an operation; back up the directory. All managed archive filenames are simple relative names; traversal, symlinks, reserved registry/lock names and portable case conflicts are blocked.

## Export and register selection (V1.1 development)

The new node action and `--export-and-register-model POINTER FILE` first export the current selected value and then register a separate physical copy in the effective library, using the existing import and lock/rollback machinery. GUI conflict handling and auto-save confirmation are reused. The registered copy records the export path as `import_path`, not the original open document. Export-only is unchanged. A failed or declined registration does not delete the exported file. Choose an export destination outside the archive directory to prevent bypassing the archive transaction. No session or document metadata is changed.

## Deployment mode (V1.2.0)

Portable relative library settings still resolve against the application root. Installed relative library settings resolve against the user data root `%LOCALAPPDATA%\JSON_editor_CLI`. The default installed archive is seeded from clean distribution resources only when its directory is absent; existing user directories and registries are never merged or replaced during initialization. Explicit `--model-library` overrides bypass seeding. See [Windows installer development](../installers/windows/README.md).
