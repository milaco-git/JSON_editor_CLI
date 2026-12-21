# Next development steps

1. Review phase 2 on `develop/v1.2.0`. Preserve LICENSE, .gitignore, local settings, models and stable tags.
2. Build the MSI with WiX 5.0.2 on Windows and run `wix msi validate`. Resolve native compiler and ICE diagnostics before installation.
3. Run full Windows regression suite and the native install/repair/uninstall matrix in the installer guide, with user-data backups or disposable account. Verify a separate higher-version major upgrade. Commit reviewed changes only after acceptance.
4. Implement Burn prerequisite flow (missing Python/Tkinter, consent and errors), optional explicitly confirmed user-data deletion, complete MSI/EXE/portable packaging, signing decision and checksums.
5. Publish reviewed release via GitHub; automated GitHub Actions remain deferred pending scope review.

No Drag & Drop, sidecars, persistent provenance or nonstandard JSON types without an explicit new decision.
