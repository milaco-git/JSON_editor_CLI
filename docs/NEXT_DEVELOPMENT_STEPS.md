# Next development steps

1. Review this phase 1–2 revision 3 checkpoint on `develop/v1.1.0`; preserve the local LICENSE, .gitignore, settings, models and stable v1.0.0 tag.
2. Test Editor Settings Apply/Cancel/Restore Defaults, View synchronization and startup; verify export-and-register including archive conflicts, auto-save confirmation, unsaved edits and CLI with PowerShell quoting. Check native Windows clipboard and small-window rendering.
3. Rerun the complete revision 3 suite on Windows, check for callback exceptions and manually verify Modified on direct receiving containers, Undo/Redo and restore; commit reviewed changes only after Windows acceptance.
4. Implement production MSI and Burn installer (013–041); WiX 5.0.2 lab tested by user with .NET SDK 10.0.405. Production prerequisite detection, upgrade, repair and user data protection still require development and real Windows validation. Review tool support/licensing before public release.
5. Implement/review GitHub Actions and release packaging (042–052), generate actual MSI, EXE, ZIP and SHA-256 checksums, then validate, merge and tag v1.1.0. No final release yet.

No Drag & Drop, sidecars, persistent provenance or nonstandard JSON types without an explicit new decision.
