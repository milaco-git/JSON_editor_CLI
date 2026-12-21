# CLI reference — 1.2.0 (phase 1 development checkpoint)

Run `python json_editor.py --help` for authoritative argument syntax. Each invocation accepts one primary operation; options select source, destination, model registry and behavior. Operations run headless automatically; `--no-gui` forces headless for open/new without an operation. Headless results use stdout; errors use stderr. Use `--force` to explicitly replace an existing new/output/export/model file, or confirm destructive model deletion/reset. Mutations of a document opened with `--file` save in place unless `--output FILE` is supplied. Parent output directory must already exist. Read-only mode blocks mutations. `--root-pointer` permits a placeholder instead of empty pointer for commands that accept root, such as get/set/print-node; useful with Windows PowerShell. Use RFC 6901 paths. For JSON arguments, `@FILE` reads the value from a UTF-8 JSON file, avoiding Windows shell quote issues. Use `--set-string POINTER TEXT` for literal strings.

## Global options

| Option | Meaning |
|---|---|
| `--help`, `--version` | Help/version |
| `--file FILE`, `--new FILE` | Existing/new document (mutually exclusive) |
| `--root TYPE` | Root object,array,string,int,float,boolean,null |
| `--model MODEL` | Initialize new document from file or `model:NAME` |
| `--no-gui`, `--readonly` | Headless/read-only |
| `--output FILE`, `--force` | Output destination/explicit overwrite |
| `--root-pointer` | Use root for supported pointer operations |
| `--theme light\|dark`, `--expand-all`, `--select POINTER` | GUI launch options |
| `--model-library PATH` | Override registry path for this run |
| `--no-model-library` | Do not automatically populate GUI model list |
| `--name NAME` | Optional archive filename on import or new object key on duplicate |

## Document commands

| Operation | Arguments |
|---|---|
| `--validate`, `--format` | FILE (without --file) |
| `--print`, `--copy-text` | None |
| `--get`, `--get-type`, `--validate-node`, `--list-properties`, `--print-node`, `--copy-node`, `--copy-pointer` | POINTER |
| `--search` | TEXT (matches path, type or serialized value) |
| `--set`, `--set-string` | POINTER JSON_OR_TEXT |
| `--add` | PARENT NAME_OR_INDEX JSON (`-` appends to array) |
| `--add-root` | NAME_OR_INDEX JSON |
| `--delete`, `--duplicate`, `--move-up`, `--move-down` | POINTER |
| `--rename` | POINTER NAME |
| `--type` | POINTER TYPE (check, not change) |
| `--append-model` | ARRAY MODEL |
| `--insert-model` | PARENT NAME_OR_INDEX MODEL |
| `--replace-model` | POINTER MODEL |
| `--export-model` | POINTER FILE (exports selected value) |
| `--export-and-register-model` | POINTER FILE (exports selected value and registers a physical copy) |

`--get` prints raw value; `--print-node` and `--copy-node` include named property key and all descendants as valid JSON. `--validate-node` prints pointer-to-error map, null means valid. `--list-properties` lists pointers and types. `--search` prints matching pointers/types. Models can be file paths or `model:NAME` to use registered copies. Old `--template`, `--append-template`, `--insert-template`, `--replace-template`, `--export-template` aliases remain accepted.

## Library commands

| Operation | Arguments |
|---|---|
| `--list-models`, `--reload-model-library`, `--validate-model-library` | None; JSON status array |
| `--register-model` | FILE; optional `--name NAME` and `--force` |
| `--add-to-model-library` | Requires `--file FILE`; optional name/force |
| `--unregister-model`, `--delete-model` | NAME (delete requires --force) |
| `--rename-model`, `--duplicate-model` | NAME NEW_NAME |
| `--validate-model`, `--model-info` | NAME |
| `--export-library-model` | NAME FILE |

## Settings commands

`--show-settings`, `--get-setting KEY`, `--set-setting KEY JSON_OR_STRING`, `--reset-settings --force`. Keys: `appearance.theme`, `model_library.directory`, `model_library.registry_file`, `model_library.auto_load`, `model_library.auto_save`. Boolean values true/false. A bare path string is accepted. `JSON_EDITOR_SETTINGS` environment variable can isolate settings for tests/automation.

## PowerShell examples

```powershell
python json_editor.py --new config.json --root object --no-gui
python json_editor.py --file config.json --add-root timeout 1000
python json_editor.py --file config.json --set /timeout 2000
python json_editor.py --file config.json --print
python json_editor.py --register-model "E:/Test/device.json"
python json_editor.py --list-models
python json_editor.py --new new_device.json --model model:device.json --no-gui
python json_editor.py --file new_device.json --print-node /name
python json_editor.py --file new_device.json --add-to-model-library
python json_editor.py --model-library "E:/Test/Models/models_library.json" --register-model "E:/Test/device.json"
python json_editor.py --set-setting model_library.directory "E:/MyModels"
python json_editor.py --validate-model-library
$LASTEXITCODE
```

## Exit codes

0 success; 1 general/system/clipboard error; 2 CLI argument or setting/type name error; 3 missing document/input file; 4 invalid JSON/value/type mismatch; 5 bad/missing document pointer; 6 save I/O failure; 7 output/archive filename conflict; 8 library failure or invalid model validation; 9 prohibited operation (read-only, destructive command lacking --force). Library-specific input failures are grouped as 8. `--list-models`/`--model-info` can return 0 with invalid rows because listing itself succeeds; validate commands return 8 for invalid rows. Clipboard requires platform service; use --print or --print-node in headless environments. Undo/redo is in-memory GUI history only, not a persistent CLI transaction. GUI-only navigation/layout/file explorer has no headless equivalent.


## Session, library paths and appearance

| Command | Behavior |
|---|---|
| `--model-library-info` | JSON object with the effective absolute `directory` and `registry_file` paths. Honors `--model-library PATH`. |
| `--session-info POINTER` | Prints `pointer`, `model_path`, `modified`, `original_value` for the node in this invocation. With `--new FILE --model model:NAME`, reports the model used, without writing FILE. On `--file FILE` the session starts fresh, so model path is null and modified is false. Use `--root-pointer` with a placeholder pointer for root. |
| `--get-setting appearance.theme` | Read the saved theme. |
| `--set-setting appearance.theme dark` | Persist dark (or light) theme; invalid value is rejected. |
| `--theme light` | Temporary GUI launch override; does not change settings. |

`--model-info` / `--list-models` use `import_path` instead of `source_path` when the import source is known. Legacy registry entries are migrated automatically. The shared core marks the direct container Modified during `--insert-model` and `--append-model`, with inserted nodes initially unmodified. The CLI saves JSON only; a subsequent `--session-info` invocation starts a fresh session. Session-only history and original-value restoration apply to an open document, not across separate CLI invocations. No metadata files are created. To change a saved value from CLI use the existing `--set` or `--set-string` commands.

## Export and register in one invocation

```powershell
python json_editor.py --file config.json --export-and-register-model /build "build model.json"
python json_editor.py --file config.json --model-library "E:/Test/models_library.json" --export-and-register-model /build "build model.json" --name build.json --force
```

The command writes the selected raw JSON value to a separate external file, then registers an independent physical copy. `--name` selects the archive filename; the default is the export filename. `--force` permits both export and archive replacement; without it, conflicts return 7. The source document, registry and settings cannot be used as export destinations; export directly in the archive directory is rejected, so archive writes use the registry service. The archive destination must not replace the open document or settings. `--root-pointer` works as for the original export. `--readonly` returns 9. Missing/unavailable library returns 8 before exporting; save I/O failure returns 6; invalid pointer returns 5; a later registration failure returns 8 (or 7 for a filename conflict), and the exported file remains. Stdout identifies successful export and registration separately; errors go to stderr. Explicit CLI library mutations commit immediately even when GUI auto_save is disabled. No GUI is initialized. Existing options and aliases remain unchanged.

## Deployment modes

The original Python entry point defaults to portable mode. `launchers\json_editor_cli.cmd` selects installed mode (or explicitly set `JSON_EDITOR_MODE=installed` before invoking Python). Installed relative library settings resolve under `%LOCALAPPDATA%\JSON_editor_CLI`; portable relative library settings resolve under the application root. Explicit CLI document/model/output/registry paths retain their existing working-directory semantics. `JSON_EDITOR_SETTINGS` remains an override. The CMD launcher currently requires Python on PATH or `JSON_EDITOR_PYTHON` pointing to a compatible interpreter; user PATH registration is deferred to MSI. See [Windows installer development](../installers/windows/README.md).
