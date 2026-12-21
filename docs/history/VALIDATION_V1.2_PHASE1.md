# Validation report — JSON_editor_CLI V1.2.0 phase 1

## Scope

Source baseline: the supplied `JSON_editor_CLI_v1.1.0_alpha.zip`, an unchanged rename of revision 3. User confirmed 57/57 Windows tests and manual functional acceptance of V1.1.0. User confirmed main aligned, both stable tags present and develop/v1.2.0 created and pushed. This delivery does not read or modify the remote repository, and no commit or push was performed. Previous ZIP is preserved.

This checkpoint implements installed/portable runtime support (V1.2-001–012); native Windows acceptance remains pending. It is not the MSI/Burn release. The application version is 1.2.0. No new Python dependencies. Portable settings and Model Library assets remain identical to baseline. Editing, session, library and CLI operations retain their existing implementation; the version and shared path resolution are the only changes to the existing runtime modules, together with the GUI preference path import.

## Executed tests

Linux, Python 3.13.5, Tkinter, Xvfb 1920x1080x24; legacy preferences isolated via XDG_CONFIG_HOME. Command: `python -m unittest discover -s tests -v` under Xvfb. The first complete run was interrupted by the execution environment; the repeated full run finished successfully. 63 tests in 63.596 seconds, OK. Actual output: `docs/TEST_RESULTS_V1.2.txt`. No Tkinter callback exception in the completed log.

| Group | Passed |
|---|---:|
| Baseline | 1/1 |
| CLI | 14/14 |
| Core | 7/7 |
| GUI | 21/21 |
| Installed runtime | 6/6 |
| Model Library | 6/6 |
| Session | 8/8 |
| Total | 63/63 |

New subprocess tests cover help/version side-effect freedom, first-use seed and preservation of personal archive and deleted default models, existing directory and corrupt settings protection, explicit overrides and custom paths, portable/installed preference path separation, and installed GUI launcher mode selection using the console Python interpreter. They use isolated temporary data roots. The original 57 tests are retained, with version expectations updated. No native CMD or pythonw process was exercised in this environment.

## Implementation choices and limitations

- Mode is selected explicitly via `JSON_EDITOR_MODE` by the launchers; direct invocation defaults to portable. No folder-name inference. Installed mode requires an absolute LOCALAPPDATA.
- Clean installed seeds live under `installers/windows/resources/defaults` and are not sourced from the mutable portable working library. Initialization does not merge an existing library directory. A missing default settings file is seeded again; corrupt existing settings are preserved. No automatic migration between modes. Initialization is cooperative, not protection against arbitrary external writers or interrupted processes.
- The CMD launcher currently uses `python.exe` on PATH or `JSON_EDITOR_PYTHON`. The MSI must later bind the selected interpreter and register the user PATH. The GUI entry point must be invoked with `pythonw.exe` for console-free startup. These launchers are development sources, not installed shortcuts.
- Native Windows tests of the 63-test suite, launcher quoting, console-free launch, preferences and data isolation are pending. Linux GUI regression does not establish native Windows behavior. No actual MSI/EXE, detection/installation of Python, upgrade/repair/uninstall, theme setup UI, or Windows PATH modifications are implemented. The previous low-resolution GUI indicator limitation is unchanged. GitHub Actions remain deferred.
- Archive is derived from the supplied Alpha, not the live Git checkout. Preserve the repository's existing LICENSE and .gitignore and personal files when applying the update; they are not part of the Alpha input.

## Acceptance on Windows

Run the full suite in the repository with normal portable defaults. Then run the installed launchers with a temporary LOCALAPPDATA, from a different working directory; check the seed paths, theme persistence, archive preservation, and GUI launch with pythonw. See `installers/windows/README.md`. The next phase is MSI construction only after review and acceptance.
