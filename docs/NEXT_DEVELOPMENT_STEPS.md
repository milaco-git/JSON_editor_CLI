# Next development steps

1. Extract JSON_editor_CLI V1.0.0 into a separate directory on Windows. Back up personal settings and libraries; migrate only as described in the README.
2. Verify `python -m tkinter`, `python json_editor.py --version`, `python json_editor.py --help`, `python json_editor.py --file tests/fixtures/settings.json --expand-all`.
3. Check File and node menus, Manage Models paths and Import Path, model insertion, Modified and original-value restoration, rename/move/duplicate, Undo/Redo, Save/Save As and reopening, themes across restart and recursive copy. Verify small-window scrolling and Windows DPI/red-cell rendering.
4. Check `--list-models`, `--model-library-info`, `--validate-model-library`, `--get-setting appearance.theme`, `--set-setting appearance.theme light`, and `--file tests/fixtures/settings.json --print-node /build`. Use copies for mutations; restore the preferred theme. Verify native Windows clipboard and PowerShell quoting.
5. Report acceptance and collect subsequent numbered requests; no further revision is approved. Implement only on explicit request.
6. Optional: agree on a dedicated Git repository, license, remote and initial `v1.0.0` tag. XF integration remains external through CLI/API.

Do not reintroduce Drag & Drop, document sidecars, persistent provenance or nonstandard JSON types without an explicit new decision.
