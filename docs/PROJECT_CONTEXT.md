# JSON_editor_CLI — baseline V1.0.0

The first release under this identity is derived directly from JSON Editor Standalone V6.0.0. Both GUI and headless CLI remain first-class interfaces. The project creates, opens, edits, validates and saves standard JSON documents independently of XF, IDEs, build systems and the caller's current working directory. Any future XF integration must use the CLI or shared API without introducing reverse dependencies.

## Baseline and environment

- Distribution: `JSON_editor_CLI_v1.0.0.zip`, containing `JSON_editor_CLI/`.
- Python 3.10+ and Tkinter for GUI; no third-party Python packages.
- Intended user environment: Windows 10, PowerShell and VS Code (optional).
- Default Model Library: `models_lib/`, with `models_library.json` and registered `device.json`.
- Application settings: `json_editor_settings.json`; GUI geometry/font/view preferences use the legacy per-user location to preserve compatibility.
- The former `examples/` directory is absent; the regression fixture is `tests/fixtures/settings.json`.

## Architecture and behavior

See [architecture](ARCHITECTURE.md), [user guide](USER_GUIDE.md), [CLI reference](CLI_REFERENCE.md) and [model library](MODEL_LIBRARY.md). The entry point remains `json_editor.py`; core, GUI, CLI, session, library, settings and clipboard modules keep their existing responsibilities. GUI is loaded only when needed. JSON types are native, arrays may be heterogeneous and nested, and JSON Pointer follows RFC 6901. No application-specific validation, proprietary types or document metadata is introduced.

Model, Model Path, Modified and original references exist only in the current editing session. Save preserves them in memory; reopening resets them. Valid, Modified and document dirty state are distinct. Model import creates independent physical copies. No active model is selected globally. The library and application preferences persist, not document provenance. Drag & Drop remains explicitly excluded.

## Governance and status

[Requirements](REQUIREMENTS.md) and [design decisions](DESIGN_DECISIONS.md) define the current baseline. Historical records retain the original identifiers and rejected/superseded requirements. The predecessor V5 was confirmed working by the user; complete Windows acceptance of V6 and the new V1.0.0 is not established. See [validation](../VALIDATION_V1.md) for actual release tests. No personal models or local user changes are assumed to be present. No subsequent revision has been approved. A dedicated Git repository, remote and license remain to be agreed.
