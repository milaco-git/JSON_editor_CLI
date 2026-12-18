# Validation — V1.1.0 development checkpoint (phases 1–2, revision 3)

## Scope

Requirements 001–012, 053–056 and 057–063. Revision 3 starts from the supplied phase 1–2 revision 2 ZIP; its CRC was checked and the original archive preserved. The user confirmed 53/53 Windows regression tests on revision 2 and approved 057–063. Local Git files and remote repository were not inspected or modified. This is not a final release. MSI/Burn, production prerequisite handling and GitHub Actions remain outside this checkpoint.

## Implementation

`Document.add` in `json_core.py` now records the direct parent structural change for every insertion, including model insertion. New nodes retain fresh reference values and provenance. The existing shape comparison, Undo/Redo, restore, save and session reset mechanisms remain unchanged. GUI and CLI already delegate to this shared core. No new commands, persistent metadata or dependencies.

| Requirement | Verification |
|---|---|
| 057–059 | Direct object/array/root container marked; inserted subtree unmodified; no automatic ancestor marking. |
| 060 | Delete inserted node to recover original structure; other structural changes remain marked. |
| 061 | Undo/Redo, Restore Original Value, Save/Save As and reopening tested. |
| 062 | GUI Treeview Modified/Model indicators and CLI insert/append session inspected before actual save; subsequent CLI invocation starts fresh. |
| 063 | Updated current documentation and tests; historical decisions preserved. |

## Actual executed validation

Linux, Python 3.13.5, Xvfb 1920x1080x24:

```sh
xvfb-run -a -s '-screen 0 1920x1080x24' python -m unittest discover -s tests -v
```

| Suite | Passed |
|---|---:|
| Baseline | 1 |
| Core | 7 |
| CLI | 14 |
| GUI | 21 |
| Model Library | 6 |
| Session | 8 |
| Total | 57 |

57 tests in 29.876 seconds, OK. No Tkinter callback exception in the output. Four new tests; one existing session assertion updated to reflect the approved change. See [actual test output](docs/TEST_RESULTS_V1.1.txt). The earlier reports are preserved in [revision 2 validation](docs/history/VALIDATION_V1.1_REV2.md) and history test logs. GUI tests inspect real Tk widgets with mocked selection dialogs; CLI tests capture live Document state before invoking the real save method, not persistent session data.

## Limits and decisions

- Revision 3 native Windows tests were not run by the assistant. The user confirmed all 53 revision 2 tests passed on Windows. The new 57-test suite and manual Modified checks must be run on Windows before commit acceptance.
- Existing shape comparison and direct-container semantics are retained; child-only edits are not propagated to ancestors. Save preserves RAM references; reopen clears them. The inherited small-window indicator visibility limitation is unchanged.
- Previously documented export/archive safety, theme behavior and test portability corrections are preserved. No production installer or public release built or published.
- The supplied ZIP does not contain the user's locally created LICENSE and .gitignore. Preserve those files, local models and settings when applying this checkpoint to Git.
