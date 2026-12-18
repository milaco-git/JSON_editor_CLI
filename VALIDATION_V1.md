# Validation report — JSON_editor_CLI V1.0.0

## Scope

Migration from the supplied JSON Editor Standalone V6.0.0 ZIP. The original archive passed CRC verification and was not modified. Source SHA-256: `3a47175597b3327effcffc102dd6582b497820284c4f2cffe8748a5c8aef4529`. Changes are limited to branding, version, default model-library directory, test fixture placement, test expectations and documentation. No new runtime dependencies or document metadata.

## Executed tests

Environment: Linux, Python 3.13.5, Tk 8.6, Xvfb virtual display 1920x1080x24.

```sh
xvfb-run -a -s '-screen 0 1920x1080x24' python -m unittest discover -s tests -v
```

All 48 tests passed in 26.136 seconds (47 inherited tests plus one new distribution/default-library regression). See `docs/TEST_RESULTS_V1.txt` for the actual output. Tests cover strict JSON, core operations, CLI and subprocesses, library protection/migration, GUI menus and editing, session history, theme and metadata exclusion.

The first run (47 tests, default Xvfb display size) had two failures: an obsolete About-menu test label and a Modified red-cell visibility assertion when the cell was not fully visible. The test label was updated for the renamed interface. The full suite passed at 1920x1080. The inherited overlay implementation was deliberately left unchanged; small-display red-cell visibility is not certified by this run. No assertion was removed or weakened.

Additional checks: version reports `JSON_editor_CLI 1.0.0`; generated CLI help contains the same set of option names as the predecessor (including legacy aliases); model/library paths resolve to `models_lib` independently of cwd; bundled `device.json` validates; fixture subtree `/build` prints correctly. The bundled model, registry, relocated fixture, session module and model library module are byte-identical to the source archive. Current documentation links checked. ZIP is built without bytecode caches or temporary test files and checked by CRC readback.

## Limitations

No Windows or native PowerShell test was performed. Windows fonts, DPI, dialogs, Explorer integration and native clipboard remain to be verified; CLI clipboard dispatch is mocked in regression tests. No large-document performance benchmark. Library operations retain cooperative locking, individual atomic writes and ordinary rollback, not crash-proof multi-file transactions. Historical reports in `docs/history/` do not establish current acceptance. Existing custom library paths and per-user preference location are retained; personal library migration is manual and documented in README. No repository, license or remote was created. Complete Windows acceptance remains pending.
