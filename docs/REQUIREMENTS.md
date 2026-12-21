# Requirements — JSON_editor_CLI V1.2.0 (phase 1 development checkpoint)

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



## V1.1.0 application checkpoint

All 001–012 were formally approved by the user on 2026-12-18 and are implemented here, subject to validation limits.

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1.1-001 | Dark/Light in Editor Settings | Implemented |
| JSON-CLI-V1.1-002 | Persist selected theme | Implemented |
| JSON-CLI-V1.1-003 | Synchronize View theme checks | Implemented |
| JSON-CLI-V1.1-004 | Apply, Cancel and Restore Defaults | Implemented |
| JSON-CLI-V1.1-005 | Save Selected as Model and Add to Library | Implemented |
| JSON-CLI-V1.1-006 | Keep export-only action | Implemented |
| JSON-CLI-V1.1-007 | Physical copy in current Model Library | Implemented |
| JSON-CLI-V1.1-008 | Registry update and immediate availability | Implemented |
| JSON-CLI-V1.1-009 | Conflicts, cancellation and errors | Implemented |
| JSON-CLI-V1.1-010 | Preserve document and session | Implemented |
| JSON-CLI-V1.1-011 | CLI --export-and-register-model | Implemented |
| JSON-CLI-V1.1-012 | Documentation and regression tests | Implemented |

## Subsequent work (not implemented in this checkpoint)

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1.1-013 | installers/windows directory | Implemented: Windows installer source tree |
| JSON-CLI-V1.1-014 | Windows setup wizard | MSI wizard authored; native validation pending |
| JSON-CLI-V1.1-015 | Automatic prerequisite checks | MSI Python/Tk runtime probe authored; native validation pending |
| JSON-CLI-V1.1-016 | Guided missing prerequisite installation | Deferred to Burn phase |
| JSON-CLI-V1.1-017 | WiX + Burn replaces PowerShell/WinForms primary installer proposal | WiX MSI authored; Burn pending |
| JSON-CLI-V1.1-018 | Per-user installation | Per-user MSI authored; native validation pending |
| JSON-CLI-V1.1-019 | Custom installation directory | MSI destination selection and guard authored; native validation pending |
| JSON-CLI-V1.1-020 | Optional desktop shortcut | Optional MSI feature authored; native validation pending |
| JSON-CLI-V1.1-021 | Start menu shortcut | MSI Start Menu shortcut authored; native validation pending |
| JSON-CLI-V1.1-022 | Windows application registration | MSI product registration authored; native validation pending |
| JSON-CLI-V1.1-023 | GUI without console | pythonw shortcut authored; native validation pending |
| JSON-CLI-V1.1-024 | json_editor_cli command | CMD, interpreter binding and optional user PATH authored; native validation pending |
| JSON-CLI-V1.1-025 | Separate application and user data | Runtime implemented; MSI excludes personal data; native validation pending |
| JSON-CLI-V1.1-026 | Portable and installed modes | Runtime implemented; Windows functionality user-confirmed |
| JSON-CLI-V1.1-027 | Upgrade and repair | MSI major-upgrade and repair authoring; native validation pending |
| JSON-CLI-V1.1-028 | Protect user data on upgrade | Data excluded from MSI payload; upgrade validation pending |
| JSON-CLI-V1.1-029 | Guided uninstall | MSI maintenance Remove authored; native validation pending |
| JSON-CLI-V1.1-030 | Optional user data retention | Default preserve implemented by MSI design; optional confirmed deletion deferred |
| JSON-CLI-V1.1-031 | Never uninstall Python automatically | MSI has no Python uninstall; Burn protection pending |
| JSON-CLI-V1.1-032 | Windows install docs | MSI source/build/acceptance guide added |
| JSON-CLI-V1.1-033 | Installer tests and validation | Static source and runtime tests implemented; native MSI acceptance pending |
| JSON-CLI-V1.1-034 | No permanent Execution Policy change | Process-only execution policy in Build.cmd; no permanent change |
| JSON-CLI-V1.1-035 | No automatic JSON association | No file-association changes authored |
| JSON-CLI-V1.1-036 | Initial theme choice | Initial theme wizard and first-use seed implemented; native validation pending |
| JSON-CLI-V1.1-037 | Native MSI | MSI sources authored; native build pending |
| JSON-CLI-V1.1-038 | Burn Setup EXE | Deferred to Burn phase |
| JSON-CLI-V1.1-039 | WiX installer sources | Product.wxs and UI.wxs added; native compilation pending |
| JSON-CLI-V1.1-040 | Installer build script | MSI build and environment scripts added; native execution pending |
| JSON-CLI-V1.1-041 | WiX build-only dependency | WiX build-only by design; MSI end-user acceptance pending |
| JSON-CLI-V1.1-042 | Public GitHub repo | User-confirmed repository configuration; not modified here |
| JSON-CLI-V1.1-043 | Git VCS | User-confirmed repository configuration; not modified here |
| JSON-CLI-V1.1-044 | MIT license | User-confirmed repository configuration; not modified here |
| JSON-CLI-V1.1-045 | gitignore | User-confirmed repository configuration; not modified here |
| JSON-CLI-V1.1-046 | Changelog and tags | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-047 | GitHub Actions tests | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-048 | GitHub Actions Windows build | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-049 | GitHub Releases | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-050 | SHA-256 checksums | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-051 | Exclude personal data | Pending; implementation not part of this checkpoint |
| JSON-CLI-V1.1-052 | Pinned build tool versions | Pending; implementation not part of this checkpoint |

Installer proposals 013–041 accepted in conversation, with 017 superseding the PowerShell/Windows Forms primary installer. Public repo/MIT/SSH/main/tag configuration confirmed; detailed automation proposals 046–052 remain subject to review.

## Approved corrective requirements (revision 2)

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1.1-053 | Normalize paths in cross-platform tests | Implemented; Linux pass; Windows Rev2 pass (user-confirmed) |
| JSON-CLI-V1.1-054 | Test popup keyboard focus and Escape reliably | Implemented in tests only; Linux pass; Windows Rev2 pass (user-confirmed) |
| JSON-CLI-V1.1-055 | Synchronize modal Tkinter tests with actual dialog opening | Implemented; Linux pass; Windows Rev2 pass (user-confirmed) |
| JSON-CLI-V1.1-056 | Fail GUI tests on Tkinter callback exceptions | Implemented; Linux pass; Windows Rev2 pass (user-confirmed) |

## Approved structural modification requirements (revision 3)

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1.1-057 | Mark direct receiving container Modified on model insertion | Implemented |
| JSON-CLI-V1.1-058 | Apply to object, array and root | Implemented |
| JSON-CLI-V1.1-059 | New model nodes start unmodified | Implemented |
| JSON-CLI-V1.1-060 | Clear indicator when original structure is restored, preserving other changes | Implemented |
| JSON-CLI-V1.1-061 | Coherent Undo/Redo and Restore Original Value | Implemented |
| JSON-CLI-V1.1-062 | Shared GUI, CLI and Session semantics | Implemented |
| JSON-CLI-V1.1-063 | Update documentation, design decisions and regression tests | Implemented |

These approved requirements supersede the legacy exception for model-only insertion. Windows revision 3 regression (57/57) and manual functional validation passed, as confirmed by the user.

## Approved V1.2.0 phase 1 requirements

The user approved proceeding with the phase 1 scope. These IDs detail, but do not replace, the original approved installer requirements 013–041. Native Windows launcher and installer acceptance are separate from implementation.

| ID | Requirement | Status |
|---|---|---|
| JSON-CLI-V1.2-001 | Portable and installed modes | Implemented |
| JSON-CLI-V1.2-002 | Central application paths | Implemented in json_paths.py |
| JSON-CLI-V1.2-003 | Separate application and user data | Implemented |
| JSON-CLI-V1.2-004 | First-use settings initialization | Implemented |
| JSON-CLI-V1.2-005 | First-use Model Library initialization | Implemented |
| JSON-CLI-V1.2-006 | Preserve user data during upgrades | Runtime protection implemented; MSI upgrade validation pending |
| JSON-CLI-V1.2-007 | Independent of caller working directory | Implemented for application and data paths |
| JSON-CLI-V1.2-008 | Preserve existing CLI overrides | Implemented |
| JSON-CLI-V1.2-009 | Console-free GUI launcher | MSI pythonw shortcut authored; native validation pending |
| JSON-CLI-V1.2-010 | CLI launcher callable from any directory | CMD interpreter binding and optional MSI PATH authored; native validation pending |
| JSON-CLI-V1.2-011 | Portable compatibility | Implemented; see validation report |
| JSON-CLI-V1.2-012 | Documentation and regression tests | Implemented; see validation report |

Original installer requirements 023–026, 028 and 032 are partially addressed by this runtime phase; MSI registration, actual installed upgrade and native launchers still require acceptance. Requirements 013–041 otherwise remain open for subsequent phases. GitHub automation is deferred.
