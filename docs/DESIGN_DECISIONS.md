# Design decisions — JSON_editor_CLI V1.0.0

All predecessor decisions remain binding unless explicitly superseded. Only project identity, release numbering, default library directory, examples placement and documentation organization change in this baseline.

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

The original reference is the value at open or node initialization, not last save. Returning to it clears Modified. Restore uses RAM, not the current model file. Models are not live links. Container structural changes are distinct from child-only edits; insertion solely from a model is not a manual parent edit. Save/Save As preserve session indicators; Close/Open/Reload reset them. No `*.models.json` or `*.meta.json` document sidecars are produced. Legacy sidecars are ignored.

## Compatibility and migration

Registry version 1 stays unchanged. Legacy `source_path` is normalized to `import_path`, informational only; unknown origins remain blank. Legacy template CLI aliases are retained, not used as new GUI terminology. Custom library paths are not rewritten automatically. Read the migration instructions in the README before copying personal libraries. The previous application preference location is retained to avoid losing existing geometry/font/view settings.

See [historical decisions](history/LEGACY_DESIGN_DECISIONS.md) for the original record.
