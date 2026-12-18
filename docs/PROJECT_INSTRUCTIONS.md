# JSON_editor_CLI — project instructions

Respond in Italian; use English for UI, tooltips, messages, code comments and technical documentation. Use Model and Model Library in new interfaces; `models_lib` is the directory name. Historical CLI aliases remain supported.

Keep the project standalone, independent of XF, IDEs, build systems and the current working directory. Preserve native JSON types, heterogeneous arrays and all CLI operations. Do not introduce document metadata, sidecars, persistent Model/Model Path/Modified tracking, active global models or Drag & Drop without a new explicit decision. Persist only the library and application preferences.

Before editing, inspect the actual supplied baseline archive or local sources. Follow [coding rules](CODING_RULES.md). Preserve unrelated formatting and behavior. Collect numbered requirements before modifying code; distinguish requested, proposed, approved, cancelled and implemented. The user must request implementation before sources are changed. Stable baseline is V1.0.0; this is the V1.1.0 development checkpoint; use `JSON-CLI-Vn-xxx` for new requirements. Preserve historical identifiers and decisions.

Maintain GUI/CLI parity for applicable operations, English help and documentation, standard library and Tkinter. Obtain approval before adding dependencies. Keep the VS Code-like UI, Light/Dark themes, adaptive controls, icons, contextual menus and check marks.

For each release preserve the previous baseline, produce a complete ZIP with sources, resources, library, documentation, tests, fixtures and validation report; verify archive integrity. Report exactly what was tested and limitations, including Windows tests not performed. Never overwrite user libraries or settings without safeguards. Git is preferred; repository, license and remote require agreement. Do not promise asynchronous work.
