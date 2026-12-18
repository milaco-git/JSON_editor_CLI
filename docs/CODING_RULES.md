# Coding rules — JSON_editor_CLI V1.1.0 (development checkpoint)

Preserve formatting of unchanged code. For new Python code prefer tabs of width 4 where compatible with the existing file; avoid indiscriminate reindentation. Keep definitions and calls on one line where reasonable. Document modules, APIs, invariants, parameters and errors in English. Use generic names, not XF-specific prefixes. C/C++ Doxygen header rules do not automatically apply to this Python project.

Prefer Python standard library and Tkinter; import GUI only when requested. Share core behavior between CLI and GUI. Use installed fonts with fallbacks, not bundled font files. Keep CLI help and reference synchronized. Preserve legacy aliases. Test strict parsing, pointer escaping, mixed arrays, I/O errors, output, path independence, PowerShell quoting, data protection, library and session history. Exercise GUI menu clicks when a display is available.

Git is the preferred permanent VCS. The user confirmed the dedicated public GitHub repository, MIT license, SSH remote and initial v1.0.0 tag. Use `develop/v1.1.0` for this revision, focused commits and tests before merge. Do not publish unreviewed user files. Exclude caches, virtual environments and personal preferences; do not indiscriminately ignore `models_lib` if the bundled library is to be tracked. Do not distribute personal models without consent.

Maintain the requirements register during review. Modify sources only on explicit implementation request. Each ZIP includes sources, resources, library, README, documentation, tests, fixtures and actual validation report; no separate examples directory. Report untested platforms and any implementation choices. Preserve the prior release.
