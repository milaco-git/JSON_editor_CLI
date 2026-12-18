# JSON_editor_CLI — baseline V1.1.0 (development checkpoint)

The first release under this identity is derived directly from JSON Editor Standalone V6.0.0. Both GUI and headless CLI remain first-class interfaces. The project creates, opens, edits, validates and saves standard JSON documents independently of XF, IDEs, build systems and the caller's current working directory. Any future XF integration must use the CLI or shared API without introducing reverse dependencies.

## Baseline and environment

- Stable distribution: `JSON_editor_CLI_v1.0.0.zip`. This development checkpoint is `JSON_editor_CLI_v1.1.0_phase1-2_rev3.zip`, containing `JSON_editor_CLI/`.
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

Revision 2 implemented approved test corrections 053–056 without changing application code; the user confirmed all 53 Windows regression tests passed. Revision 3 implements approved requirements 057–063: model insertion marks the direct receiving container Modified while new nodes start unmodified. Windows regression for revision 3 is pending.
