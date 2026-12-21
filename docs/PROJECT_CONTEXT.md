# JSON_editor_CLI — V1.2.0 phase 2 MSI source checkpoint

The first release under this identity is derived directly from JSON Editor Standalone V6.0.0. Both GUI and headless CLI remain first-class interfaces. The project creates, opens, edits, validates and saves standard JSON documents independently of XF, IDEs, build systems and the caller's current working directory. Any future XF integration must use the CLI or shared API without introducing reverse dependencies.

## Baseline and environment

- Stable development baseline: `JSON_editor_CLI_v1.1.0_alpha.zip` (renamed Rev3), with user-confirmed tags v1.0.0 and v1.1.0. Current checkpoint: `JSON_editor_CLI_v1.2.0_phase2.zip`, containing `JSON_editor_CLI/`.
- Python 3.10+ and Tkinter for GUI; no third-party Python packages.
- Intended user environment: Windows 10, PowerShell and VS Code (optional).
- Default Model Library: `models_lib/`, with `models_library.json` and registered `device.json`.
- Application settings: `json_editor_settings.json`; GUI geometry/font/view preferences use the legacy per-user location to preserve compatibility.
- The former `examples/` directory is absent; the regression fixture is `tests/fixtures/settings.json`.

## Architecture and behavior

See [architecture](ARCHITECTURE.md), [user guide](USER_GUIDE.md), [CLI reference](CLI_REFERENCE.md) and [model library](MODEL_LIBRARY.md). The entry point remains `json_editor.py`; core, GUI, CLI, session, library, settings and clipboard modules keep their existing responsibilities. GUI is loaded only when needed. JSON types are native, arrays may be heterogeneous and nested, and JSON Pointer follows RFC 6901. No application-specific validation, proprietary types or document metadata is introduced.

Model, Model Path, Modified and original references exist only in the current editing session. Save preserves them in memory; reopening resets them. Valid, Modified and document dirty state are distinct. Model import creates independent physical copies. No active model is selected globally. The library and application preferences persist, not document provenance. Drag & Drop remains explicitly excluded.

## Governance and status

[Requirements](REQUIREMENTS.md) and [design decisions](DESIGN_DECISIONS.md) define the current checkpoint. Historical requirements and exclusions remain valid. The user confirmed the V1.0.0 application works on Windows and confirmed the dedicated public repository setup (`milaco-git/JSON_editor_CLI`, MIT, main, v1.0.0, develop/v1.1.0). Local repository contents and remote state were not independently inspected. V1.1-001–012 are approved and implemented in this checkpoint; remaining installer and release automation work is pending. See [validation](../VALIDATION_V1.1.md). No personal models or local user changes are assumed to be present.

Revision 2 implemented approved test corrections 053–056 without changing application code; the user confirmed all 53 Windows regression tests passed. Revision 3 implements approved requirements 057–063: model insertion marks the direct receiving container Modified while new nodes start unmodified. The user confirmed Windows regression 57/57 and manual functionality for revision 3. The user then confirmed main aligned, v1.1.0 tag present and develop/v1.2.0 tracking origin. V1.2.0 phase 1 adds explicit installed/portable runtime paths and launchers; production MSI/Burn remains pending. See ../installers/windows/README.md and ../VALIDATION_V1.2.md.

Phase 1 runtime was reported working by the user on Windows. Phase 2 adds WiX 5.0.2 MSI authoring, build scripts, selected-interpreter binding, first-use installer theme and static source checks. Native MSI compilation and acceptance are pending; Burn remains deferred.

Phase 3 adds Burn and the pinned Python prerequisite. Phase 3 revision 2 consolidates the user-confirmed Windows build-log correction (JSON-CLI-V1.2-013). Current checkpoint: `JSON_editor_CLI_v1.2.0_phase3_rev2.zip`. Native setup acceptance remains pending.


Phase 4 checkpoint: `JSON_editor_CLI_v1.2.0_phase4.zip`. The user approved requirements 014–021. Optional double-confirmed personal-data cleanup, MSI/Burn maintenance options, clean portable packaging and BuildAll.cmd are authored. Python/application modules and launchers are unchanged from Phase 3 Rev2. The previous MSI and corrected Burn build were confirmed by the user; native uninstall/repair/upgrade, offline and missing-Python acceptance were not confirmed. Phase 4 must be rebuilt and validated on Windows. Linux regression coverage: 81 tests passed across multiple runs; one Windows-only PowerShell test skipped. GitHub automation and native signing remain deferred. No commit/push performed by the authoring environment.


## Phase 4 revision 2 — Windows validation corrections

User log: initial BuildAll failed because Python discovery returned two executables. The manually corrected selection succeeded and built MSI and Burn; native MSI validation then stopped with exit 204 (ICE34 and ICE69 errors, ICE03 and ICE91 warnings). Previous release output was preserved according to the log. Approved corrective requirements 022–030 are addressed at source level. The selector chooses the first real PATH executable and rejects WindowsApps aliases, including explicit aliases. The existing version probe remains mandatory. The radio control now uses an independent defaulted EditorTheme property; INITIALTHEME retains its original explicit > saved > dark precedence and receives the UI selection on Next. Both shortcuts use INSTALLFOLDER-relative launcher arguments. The long fixed runtime and encoded cleanup payloads are stored in private Property table entries and expanded by the existing short type-51 Custom Actions. No cleanup code, consent guards, execution context, rollback behavior, component identities or application modules changed. ICE91 warnings are expected for the deliberately per-user-only package (Scope=perUser and NOT ALLUSERS launch condition); no ICE suppression is introduced. All validation remains enabled. Native compilation, ICE results, theme UI, property expansion and uninstall execution require Windows confirmation. Linux: 85 distinct passes and two Windows-only skips across runs; full run timed out during Installed tests, and remaining groups were rerun. No commit/push performed.
