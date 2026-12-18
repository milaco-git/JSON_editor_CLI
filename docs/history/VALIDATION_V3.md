# Revision 3 validation

## Scope

Updated the Revision 2 archive. Standard JSON document semantics and headless CLI operations are preserved. Added a version option, in-client menu overlays, a File/Close document lifecycle, per-row Actions menus, themed menu icons, an About dialog and a session-local multi-template library.

## Executed tests

- Python 3.13.5 / Tk 8.6, Linux with Xvfb graphical display.
- `python -m py_compile *.py`: passed.
- `python json_editor.py --version`: `JSON Editor 3.0.0`.
- `xvfb-run -a python -m unittest discover -s tests -v`: 14 tests passed (6 core/CLI, 8 GUI).
- Additional X11 XTest pointer-event check: clicked the File menu and Close, reopened a document through Open with a mocked file picker, selected Light through View, opened the Actions menu through its tree cell and renamed a property. Passed.
- Visual inspection of dark File menu and light node menu screenshots.

The automated GUI tests use Tk mouse events, with file and text-dialog responses mocked where needed. These tests exercise actual menu dispatch, rather than only calling backend methods. The X11 check uses real pointer events within a virtual X display. It does not validate Windows behavior.

## Limitations

- The exact cause of the V2 menu failure on Windows has not been reproduced. The separate popup window and grab mechanism were replaced with an overlay within the main window to avoid that class of focus/input problems.
- Windows-native file/confirmation dialogs keep their OS appearance. English menu hover descriptions are displayed in the status bar rather than separate floating windows, to avoid obstructing click targets.
- Loaded templates are retained for the session only. Templates are ordinary JSON files, and inserted values are independent copies.
- Root cannot be renamed or deleted, because a valid JSON document has one root; array elements are identified by their index, not named keys.
- Full native Windows GUI testing remains necessary.
