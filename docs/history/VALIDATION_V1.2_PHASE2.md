# Validation report — JSON_editor_CLI V1.2.0 phase 2

## Scope

Actual source baseline: `JSON_editor_CLI_v1.2.0_phase1.zip`, extracted and compared byte-for-byte before changes. The user reported Phase 1 working on Windows; no detailed native log or checklist results were supplied in the latest confirmation. See [Phase 1 report](docs/history/VALIDATION_V1.2_PHASE1.md). No remote repository read/write or commit performed. The source checkpoint retains version 1.2.0; it is not a compiled MSI or final release.

## Executed tests

Linux, Python 3.13.5, Tkinter, Xvfb 1920x1080x24 with isolated XDG_CONFIG_HOME. Full regression: `python -m unittest discover -s tests -v`, 68 tests in 79.314 seconds, OK. Actual log: [TEST_RESULTS_V1.2.txt](docs/TEST_RESULTS_V1.2.txt). No callback exception reported.

| Group | Passed |
|---|---:|
| Baseline | 1/1 |
| CLI | 14/14 |
| Core | 7/7 |
| GUI | 21/21 |
| Installed runtime | 6/6 |
| Installer source checks | 5/5 |
| Model Library | 6/6 |
| Session | 8/8 |
| Total | 68/68 |

The five new tests verify the explicit payload allowlist and version match, component identities/HKCU key paths and no destructive removal, prerequisite probe Python syntax and action sequencing, UI option/shortcut/PATH source properties, and first-use theme behavior without overriding existing settings. XML well-formedness was checked, not schema compilation. Static checks do not prove MSI runtime behavior. The registry-backed theme retrieval is not exercised against native Windows registry in Linux.

## Changes and limitations

- Application changes limited to `json_paths.py` and the two installed launchers; portable settings/models and unrelated application modules are byte-identical to Phase 1.
- The MSI wizard, Python lookup and runtime probe, install/repair/uninstall authoring and scripts are delivered as source. WiX/.NET/PowerShell and native Windows Installer are unavailable in this Linux environment. No MSI binary has been built, no ICE validation performed and no native CMD, registry, shortcut, PATH, prerequisite, MSI installation, upgrade or repair executed. Compilation may require corrections on the target toolchain.
- Python registry detection is bounded to standard PythonCore 3.10–3.15 and a previous installer registration; manual path supports other compatible Python distributions. An invalid selected interpreter fails the setup instead of automatically trying every candidate.
- The installer allows a new/empty destination and a registered prior destination on major upgrade. It does not manage personal files. Default data retention is authored; explicitly optional deletion is deferred.
- MSI optional features use the standard selection tree instead of custom checkboxes; repair and removal are available, relocation disabled. The initial theme is only used for absent default installed settings.
- Native prerequisite failure behavior, all installer choices, silent installation, per-user PATH update/removal, cleanup and major upgrade must be verified before release. The package is unsigned; signing and Burn are not part of this checkpoint.
- Installer-specific `.gitignore` excludes generated build/output folders. Existing root LICENSE and .gitignore are not replaced. The source ZIP preserves all Phase 1 files, including its previous validation records under docs/history.

See [Windows MSI build and acceptance guide](installers/windows/README.md) for exact commands.
