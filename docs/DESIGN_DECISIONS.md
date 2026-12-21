# Design decisions — JSON_editor_CLI V1.2.0 phase 1

All predecessor decisions remain binding unless explicitly superseded. V1.0.0 changed identity and distribution layout; the V1.1 development checkpoint extends appearance settings and model export without changing document semantics.

| Area | Binding decision |
|---|---|
| Independence | No XF, IDE, build system or external project root dependency. |
| JSON | Native types, heterogeneous arrays, no application fields or sidecars. |
| GUI/CLI | Shared services; GUI imported only on demand. |
| UI | VS Code-like Light/Dark, English tooltips, icons, check marks, adaptive layout and contextual menus. No unnecessary duplicate toolbar actions. |
| Model Library | Physical archive, default `models_lib`, relative registry paths, informational `import_path`, no global active model. |
| Safety | Dirty/overwrite confirmations, atomic individual writes, cooperative lock and ordinary exception rollback; never delete external import sources. |
| Session | Model, Model Path, Modified and original references in RAM; Undo/Redo restores data and session state. |
| Validation | Valid means standard JSON compliance, not application semantics or JSON Schema. |
| Theme | Persistent `appearance.theme`; CLI launch override is temporary. |
| Drag & Drop | Cancelled; do not implement without new explicit approval. |
| Compatibility | Existing entry point, commands, aliases, registry version and per-user preference location retained. |

## Copy semantics

Preview Copy and Tools Copy text copy all current in-memory JSON, including unsaved edits. Preview context Copy text or Ctrl+C copies the selection if present, otherwise the whole document. Root copies the full value; an object property includes its key in a valid JSON object; array elements copy only their value. All include descendants, without line numbers or visual wrapping. Copy JSON Pointer and Copy Model Path are separate operations.

## Editing semantics

The original reference is the value at open or node initialization, not last save. Returning to it clears Modified. Restore uses RAM, not the current model file. Models are not live links. Container structural changes are distinct from child-only edits; insertion from a model marks the direct receiving container Modified, including an object, array or root. The inserted subtree starts with fresh, unmodified references. Ancestors are not automatically marked. Undo/Redo, deletion restoring the original structure and Restore Original Value update the indicator consistently. This supersedes the earlier model-only insertion exception (057–063). Save/Save As preserve session indicators; Close/Open/Reload reset them. No `*.models.json` or `*.meta.json` document sidecars are produced. Legacy sidecars are ignored.

## Compatibility and migration

Registry version 1 stays unchanged. Legacy `source_path` is normalized to `import_path`, informational only; unknown origins remain blank. Legacy template CLI aliases are retained, not used as new GUI terminology. Custom library paths are not rewritten automatically. Read the migration instructions in the README before copying personal libraries. The previous application preference location is retained to avoid losing existing geometry/font/view settings.

See [historical decisions](history/LEGACY_DESIGN_DECISIONS.md) for the original record.

## V1.1 checkpoint decisions

Color theme is edited through the existing `appearance.theme` setting, not a second preference. Theme-only Apply preserves the effective library. Export-and-register is intentionally a two-stage operation: an independent external export followed by the existing archive transaction. A successful export survives a subsequent registration failure or cancellation. Managed paths are protected; no new model reference is added to the edited node. GUI and CLI share archive/export safety checks. The agreed Windows installer technology is WiX 5.0.2 with Burn (build-only); installer integration and release automation are outside this checkpoint.

## V1.2.0 phase 1 decisions

Portable defaults and legacy GUI preference location are unchanged. Installed launchers explicitly select `JSON_EDITOR_MODE=installed`; `json_paths.py` centralizes mode and data paths. Installed settings, preferences and default library live under `%LOCALAPPDATA%\JSON_editor_CLI`; relative configured library paths are data-root-relative. Explicit CLI paths remain caller-relative. Clean seed resources are separate from the portable library. Seed only absent default settings and an absent default library directory, never merge/overwrite existing user data. No automatic migration. Installer-selected interpreter, user PATH, native shortcuts, prerequisite detection and upgrade/uninstall behavior require later installer phases.

## V1.2.0 phase 2 MSI source decisions

Use explicit allowlisted payload, per-user MSI scope, HKCU component key paths and fixed identities (one ProductCode per version, stable UpgradeCode). Standard native WiX dialogs plus a Python/theme options dialog and optional feature selection tree. The MSI searches standard Python.org registry locations, permits manual interpreter selection, verifies the interpreter and Tk before first install/major upgrade, and binds launchers to the selected interpreter. Repair/removal do not run the prerequisite probe. The installer stores only install path, interpreter and initial theme in its own HKCU registry key. The initial theme is applied only when default installed settings are absent and the application path matches. Never manage personal settings or models as MSI components. Cleanup removes only empty application directories (and empty Programs parent for ICE64); no recursive deletion. Optional user-data removal, missing-Python installation and Burn are deferred. Source implementation does not establish native build or behavior.

## V1.2.0 phase 3 decisions

Use standard WiX Burn UI and an embedded, pinned official Python installer (3.14.11 x64), checked against the published SHA-256 and valid PSF signature during build. The license page states conditional prerequisite consent. Registry presence is preliminary only; MSI validates the actual runtime. Python is permanent shared software, not removed on rollback or uninstall. The standalone MSI remains available for unregistered interpreters or users declining prerequisite installation. No runtime application changes. Native acceptance remains pending.


## V1.2.0 phase 4 decisions

Optional removal is opt-in twice: the user requests removal and independently confirms permanent deletion. The standalone MSI maintenance wizard and original English WixStdBA theme expose the same choices; the bundle passes both properties only for the explicit uninstall action. Unattended removal needs both explicit properties/variables; otherwise keep data. Use a user-impersonated MSI commit action with fixed embedded PowerShell code, not installed Python or an arbitrary path. Exclude major upgrades, patches, repair, rollback-disabled runs and partial feature removal. The current user's verified local application-data folder is the only root; delete only default settings, installed preferences and the contents of the default models_lib directory. Unknown items in the data root, custom libraries elsewhere, portable data, original source documents and Python remain untouched. Refuse reparse points, service identities and initialization/library locks. Cleanup is irreversible and cannot guarantee atomicity or defend against arbitrary concurrent writers: close the editor and back up data. If cleanup fails, the uninstall can still succeed, and the MSI log records the failure; inspect it rather than assuming data was deleted. A native Windows test uses an isolated temporary directory and a junction to an external sentinel.

Release packaging uses an explicit version-controlled source manifest and the clean seed settings/library rather than the developer's current portable data. BuildAll stages the three deliverables, runs native MSI validation, verifies ZIP contents/CRC and SHA-256, performs basic MSI/PE header checks and publishes only named files with the checksum last. Previous output is not touched until build/validation succeeds. Replacement failures attempt rollback of the named files. Concurrent publishing and abrupt power loss are not transactional; do not distribute output following an unsuccessful build. No new Python dependencies. Native signing remains outside this checkpoint, and unsigned binaries must be identified as such.

WiX technical references used for authoring: https://docs.firegiant.com/wix/schema/wxs/customaction/ and https://docs.firegiant.com/wix/schema/wxs/msiproperty/ ; the standard BA page/control interface was checked against WiX 5.0.2 at https://github.com/wixtoolset/wix/tree/v5.0.2/src/ext/Bal/stdbas/Resources . The custom theme is authored for this project; no upstream theme file is vendored.
