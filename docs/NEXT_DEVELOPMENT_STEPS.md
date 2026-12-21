# Next development steps

1. Apply Phase 4 on `develop/v1.2.0`, preserving personal data and stable tags. Remove previous same-version test MSI/Burn using its own uninstall flow and keep data before installing a newly built Phase 4 package.
2. Run BuildAll.cmd with the pinned WiX 5.0.2 environment. Inspect native MSI validation and all logs. Confirm the three artifacts and SHA-256. Do not distribute unsigned or unvalidated artifacts as an accepted release.
3. Run 82 Windows tests, including the isolated PowerShell cleanup test, and complete native MSI/Burn acceptance. Test default keep, one checkbox only, both confirmations, cancel, silent default/explicit cleanup, repair, upgrade, custom/external libraries, locked and junction paths. Test a clean offline Windows VM without Python and retain Python on uninstall.
4. Review the signing decision and validation report; commit and push reviewed source, merge/tag and publish only after acceptance. GitHub Actions remain deferred.

No Drag & Drop, sidecars, persistent provenance or nonstandard JSON types without an explicit new decision.
