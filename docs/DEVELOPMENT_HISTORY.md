# Development history — JSON_editor_CLI

## Current project

V1.0.0: first baseline under the JSON_editor_CLI identity. Derived from the actual JSON Editor Standalone V6.0.0 archive, retaining its GUI, headless CLI, standard JSON core, library, session and preferences. Renamed the distribution root and default library directory, reset application version, moved regression data out of examples, and reorganized documentation. This is a migration, not a rewrite. Validation of this release is reported separately.

## Predecessor project (historical numbering)

| Release | Contribution |
|---|---|
| V1 | Standalone Python/Tkinter GUI and CLI; original proprietary types and sidecars later rejected. |
| V2 | Standard JSON, mixed arrays, VS Code-like UI, templates, preview and line numbers. |
| V3 | Internal menus after user-reported popup problems, node actions and About. |
| V4 | Select model at point of use; validation per node; pointer examples. |
| V5 | Permanent physical Model Library, copy operations, CLI expansion, Model terminology; user confirmed working. |
| V6 | Session provenance and original values, Modified, theme persistence; delivered for testing. Drag & Drop cancelled. |

Historical release reports and the original requirements and decisions are preserved under `history/`. They are not evidence of current platform acceptance. Original source ZIP remains separate and unchanged. No previous release numbering is reused as current project history.

V1.1.0 phase 1–2 (development checkpoint): implemented Editor Settings color theme and selected-model export-and-register, including CLI and regressions. Stable V1.0.0 remains unchanged. User-confirmed WiX_lab tests established MSI/Burn compilation, install/uninstall and simulated Python registry prerequisite detection on Windows; the production installer, executable interpreter checks, prerequisite installation and release workflows are not implemented here.

V1.1.0 phase 1–2 revision 2: corrected cross-platform test path comparisons, synthetic key focus, modal scheduling and callback failure reporting after user-reported Windows regression failures. User confirmed manual GUI checks passed. Application source unchanged; user subsequently confirmed all 53 Windows tests passed.

V1.1.0 phase 1–2 revision 3: approved 057–063 supersede the model-only insertion exception. Direct receiving containers are marked Modified by shared core insertion, new model nodes remain unmodified. Added GUI, CLI and Session coverage; Windows revision 3 validation pending.

## V1.2.0 phase 1

User confirmed V1.1.0 Rev3 Windows regression and manual acceptance, main aligned, tags v1.0.0/v1.1.0 and new tracked develop/v1.2.0 branch. Rev3 archive was renamed Alpha without content changes. Phase 1 adds installed runtime paths, clean first-use seeds and Windows launcher sources; MSI and Burn pending.

## V1.2.0 phase 2

User reported Phase 1 functional checks successful on Windows. Phase 2 includes Product.wxs, UI.wxs, pinned build scripts, MIT RTF license, registry-bound launchers, initial-theme first-use support and five installer-source tests. Linux regression passed 68/68. Windows WiX build, native MSI behavior and Burn remain pending.
