# JSON Editor Standalone — Revision 4 validation

Version: 4.0.0. Based on the supplied complete Revision 3 archive.

## Automated tests

Executed with Python 3.13.5 and Tk 8.6 under Linux, using Xvfb for GUI tests.

- `python -m unittest discover -s tests -p test_core.py -v`: **7/7 passed**.
- `xvfb-run -a python -m unittest discover -s tests -p test_gui.py -v`: **11/11 passed**.

The core suite covers standard JSON and mixed arrays, pointer escaping/editing,
independent template copies, ignoring obsolete sidecars, rejection of invalid
values, headless CLI and hierarchical validation reports. The GUI suite covers
native-type dialogs, mouse-event menu dispatch for file/node operations,
loading multiple templates from Manage Templates, choosing different models
in actual modal selection dialogs, creating documents from templates, handling
an empty template library, pointer example buttons and invalid-pointer input,
validation status propagation and recomputation, reduced toolbar, history,
view toggles, both themes, panel resizing and About.

File dialogs and confirmation prompts were mocked where needed. GUI click
checks use Tk-generated mouse events, not physical mouse input on Windows.
No test was performed on the user's actual Windows PC.

## Decisions and limitations

- The V4 implementation includes the previously proposed hierarchical
  validation, subtree validation, multi-file template loading and direct
  access to Manage Templates when the library is empty.
- Validation is structural/type validation, not application/JSON Schema
  validation. Invalid attempted edits are rejected; the Valid column describes
  the committed in-memory value, not unapplied dialog text.
- Validation runs automatically on all nodes after edits, including Undo/Redo.
  This is simple and consistent but not an incremental validator for very
  large documents.
- Template library remains session-local. Selection in Manage Templates is
  for preview/unload only, not for activating a model.
- V3 menus, themes, icons, preferences and headless CLI are retained.
  Native OS dialogs may differ visually on Windows. Docking is not implemented.
- No XF framework files were changed; no new dependencies are required.
