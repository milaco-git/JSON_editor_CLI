# Validation report — JSON Editor Standalone 5.0.0

Built from the Revision 4 archive. Tested with Python 3.13.5, Tk 8.6 on Linux using Xvfb. No XF project files modified.

## Automated results

| Suite | Tests | Result |
|---|---:|---|
| Core and original CLI regression | 7 | PASS |
| Expanded CLI and settings | 10 | PASS |
| GUI regression and V5 clipboard/Save and Add | 13 | PASS |
| Model library persistence and safety | 5 | PASS |
| Total | 35 | PASS |

Command: `xvfb-run -a python -m unittest discover -s tests -v`. All 35 passed in 16.152 s. Core CLI regression and real headless subprocess smoke tests execute the entry point; expanded command coverage also invokes the same parser/dispatcher directly to test each operation. GUI tests exercise actual Tk widgets, synthetic mouse events and the Tk clipboard, with file and confirmation dialogs mocked when needed. CLI clipboard dispatch tests mock the OS clipboard adapter; native Windows/macOS/Linux helper clipboard execution was not tested. No native Windows validation was performed.

Covered: recursive text copy, selected preview text, unsaved document copy even with preview hidden, no-document controls, saved-document archive, Save and Add cancellation, detected external changes, physical byte-identical copies, automatic reload, removal of original source, duplicate and rename, export, unregister/delete, invalid/missing registered model, corrupt registry preservation, registry conflict and rollback on simulated write failure, paths with spaces/Unicode, JSON type/array edits, both themes, old document operations, help, settings, exit codes and error-path no-mutation tests.

## Deliberate design choices and limitations

- V5 implements the approved copy, persistence, physical archive, Model naming and CLI requirements. Additional proposed library management and safety features included. Compatibility CLI aliases retained; historical V2–V4 reports kept unchanged under docs/history.
- Default Model Library ships with registered example `device.json`. Application settings are stored at the editor root, with an environment override. Appearance settings retain previous per-user location. Disabling auto_save asks for confirmation rather than staging an unsaved registry separately from archive changes.
- Registry and archived file replacements are individually atomic, with a cooperating-process lock and rollback for handled errors, not a fully crash-atomic multi-file transaction. Stale lock recovery is manual; see docs/MODEL_LIBRARY.md. No guarantee against arbitrary non-cooperating external edits during a mutation.
- CLI covers application operations; GUI-only display controls and session undo/redo are not independent persistent CLI operations. Settings CLI manages library settings. GUI launch flags control appearance/navigation. Clipboard depends on OS availability; print operations are headless alternatives.
- Native OS dialogs and Model manager context menu may look different on Windows. Windows PowerShell, Win32 clipboard and desktop interaction still require user verification. Source comparison in Save and Add compares parsed/serialized values rather than byte-identical original formatting. Python JSON numeric representation is not arbitrary-precision lexical preservation. No JSON Schema support.
