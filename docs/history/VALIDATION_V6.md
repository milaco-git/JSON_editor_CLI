# Validation report — JSON Editor Standalone V6.0.0

Baseline: `json_editor_standalone_v5.zip`, extracted into a separate working directory. No XF framework files modified. The package uses Python and Tkinter only, with no new dependencies. Drag & Drop (V6-028–034) is explicitly excluded.

## Implemented scope

- V6-001–018: effective library and registry paths, `import_path` and migration from `source_path`, visible session-only Model / Model Path columns, node model actions, view toggles, lifecycle and Undo/Redo. No per-document sidecar files or embedded metadata.
- V6-019–027: red Modified check, original values in memory, typed comparison, original-value preview and restore, history and save lifecycle, direct container versus child changes.
- V6-035–039: `appearance.theme` in shared settings, immediate persistence on View theme selection, automatic startup restore, CLI setting commands, transient `--theme` override.

## Actual automated execution

Environment: Linux, Python 3.13.5, Tk 8.6, Xvfb 1600x1000. Command:

```sh
xvfb-run -a -s '-screen 0 1600x1000x24' python -m unittest discover -s tests -v
```

47 tests passed, zero failures/errors (see `docs/TEST_RESULTS_V6.txt`):

| Suite | Passed |
|---|---:|
| CLI (including new commands and settings) | 11 |
| Core | 7 |
| GUI | 17 |
| Model library | 6 |
| Editing session | 6 |
| Total | 47 |

Tests cover existing commands, model archive operations, migration, clipboard in GUI, session-only originals and references, typed modifications, array index changes, escaped pointers, rename, duplicate, delete, undo/redo, model replacement, restore, clear-reference, Save/Save As and reopening, red-cell appearance, library path fields, import path display, theme persistence/override, and small-window menu sizing. CLI clipboard dispatch is mocked; no native Windows clipboard test.

## Notes and limits

- No test was run on the user's Windows PC. Native dialogs/Explorer integration, fonts, red-cell alignment on Windows DPI settings and native CLI clipboard still need verification there. The GUI uses an overlay for the visible red Modified cells because Tk Treeview does not provide per-cell foreground colors. Long paths may require horizontal scrolling.
- Session reference snapshots add memory overhead for large or deeply nested documents; no large-document benchmark was performed. Raw container editing preserves matching child references by key or index; explicit array move commands preserve item identity. The direct container indicator uses structural changes or whole-value edits, not automatic propagation of every descendant change. Renames/reordering affect the parent structure; existing node model provenance remains intact.
- No persistent session tracking, automatic synchronization with models, or extra metadata documents. Restore Original Value acts on the in-memory reference, not the current contents of the model file. Save does not reset session indicators; reopening does.
- Model registry migration retains the same version and other fields. If migration cannot be written, normalized entries remain in memory with a warning. A bundled/old entry without known import source shows a blank Import Path. Original source files are never altered by migration.
- Existing V5 archive concurrency/atomic-write limitations remain. No guarantee of multi-file atomicity on sudden process termination or power failure.
