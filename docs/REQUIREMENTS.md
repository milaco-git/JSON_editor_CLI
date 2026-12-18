# Requirements — JSON_editor_CLI V1.0.0

## Inherited baseline requirements

All approved and released predecessor requirements are native capabilities of this baseline. The [complete historical register](history/LEGACY_REQUIREMENTS_V1_V6.md) is normative for the inherited detailed requirements, except where the new migration register explicitly changes project identity, version, library directory or examples placement. Historical IDs remain unchanged to avoid ambiguity. Released means included in the documented predecessor scope, not independently certified on Windows.

- General: standalone standard JSON GUI and headless CLI; nested heterogeneous arrays; strict parsing, validation, JSON Pointer, independent editing and save, undo/redo.
- GUI: English UI, VS Code-like themes, icons, tooltips, adaptive windows, node and File menus, preview, recursive copy, syntax highlighting, line numbers, pointer examples and per-node validation.
- Library: physical copies, configurable location, persistent registry, import/rename/duplicate/validate/export/reload/unregister/delete, protection against conflicts and corrupt registry, import provenance, selection at point of use.
- Session: RAM-only model references, original values and Modified, restore, remapping through editing and history, reset on reopen, persistence only for library/preferences.
- CLI: all existing options, aliases, headless results, error handling, library/settings operations and invocation-local session information. No cross-process history.
- Exclusions: proprietary logical types, document sidecars, persistent provenance, global active model, reference-only library and Drag & Drop remain rejected/superseded/cancelled as recorded historically. In particular JSON-V6-028–034 remain cancelled.

## Approved migration requirements

The following requirements and proposals were accepted together for this release. Implementation status is separate from Windows acceptance.

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1-001 | Rename project to JSON_editor_CLI | Implemented |
| JSON-CLI-V1-002 | Rename distribution root | Implemented |
| JSON-CLI-V1-003 | Reset application version to 1.0.0 | Implemented |
| JSON-CLI-V1-004 | Preserve predecessor functionality | Implemented; regression-tested within report limits |
| JSON-CLI-V1-005 | Rename ModelsLib to models_lib | Implemented |
| JSON-CLI-V1-006 | Update software references and default settings | Implemented |
| JSON-CLI-V1-007 | Remove examples directory | Implemented |
| JSON-CLI-V1-008 | Move regression JSON into tests/fixtures | Implemented |
| JSON-CLI-V1-009 | Reorganize Markdown documentation | Implemented |
| JSON-CLI-V1-010 | Preserve previous design decisions | Implemented |
| JSON-CLI-V1-011 | Retain historical traceability | Implemented |
| JSON-CLI-V1-012 | Update GUI, About, CLI and application version | Implemented |
| JSON-CLI-V1-013 | Update and execute regression tests | Executed; see validation report |
| JSON-CLI-V1-014 | Use new ZIP naming convention | Implemented |
| JSON-CLI-V1-015 | Document personal library migration | Implemented |
| JSON-CLI-V1-016 | Retain entry point and CLI command syntax | Implemented |

No new subsequent-revision requirements have been approved.
