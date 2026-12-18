"""Command line interface for JSON_editor_CLI."""
import argparse
import copy
import json
import sys
from pathlib import Path
from json_core import VERSION, Document, default_value, strict_load, encode, TYPES, node_text, walk, duplicate_node, native_type
from json_model_library import ModelLibrary
from json_settings import load_settings, save_settings, registry_path, DEFAULTS
from json_clipboard import copy_text


def read_json_arg(value):
	return strict_load(Path(value[1:]).read_text(encoding='utf-8-sig')) if value.startswith('@') else strict_load(value)


def parser_for_cli():
	p=argparse.ArgumentParser(description=__doc__)
	p.add_argument('--version',action='version',version=f'JSON_editor_CLI {VERSION}')
	s=p.add_mutually_exclusive_group();s.add_argument('--file',help='Open an existing JSON file.');s.add_argument('--new',help='Create a new document at this path.')
	p.add_argument('--root',choices=TYPES,default='object');p.add_argument('--model','--template',dest='model',help='Initialize from JSON file or registered model (model:NAME).')
	p.add_argument('--readonly',action='store_true');p.add_argument('--theme',choices=['light','dark']);p.add_argument('--expand-all',action='store_true');p.add_argument('--select',help='Select a JSON Pointer in the GUI.');p.add_argument('--no-gui',action='store_true');p.add_argument('--force',action='store_true',help='Explicitly allow replacement or destructive model deletion.');p.add_argument('--output',help='Save document to another path.');p.add_argument('--root-pointer',action='store_true',help='Use an empty root pointer instead of the supplied pointer.')
	p.add_argument('--model-library','--template-library',dest='model_library',help='Override the library registry file path for this run.');p.add_argument('--no-model-library','--no-template-library',dest='no_model_library',action='store_true',help='Disable automatic library loading in GUI mode.')
	ops=p.add_mutually_exclusive_group()
	for name,help in [('validate','Validate JSON file.'),('format','Format JSON file.'),('get','Print node value.'),('delete','Delete node.'),('duplicate','Duplicate node.'),('move-up','Move node up.'),('move-down','Move node down.'),('get-type','Print native type.'),('validate-node','Validate subtree.'),('list-properties','List subtree pointers and types.'),('search','Find matching names, paths, types or values.'),('print-node','Print named node as valid JSON.'),('copy-node','Copy named node to clipboard.'),('copy-pointer','Copy JSON Pointer.'),('session-info','Show current invocation node reference, model and modified state.'),('register-model','Archive a JSON file in the library.'),('unregister-model','Remove registry entry only.'),('delete-model','Delete archived model (requires --force).'),('validate-model','Validate archived model.'),('model-info','Show archived model information.'),('get-setting','Read a setting by dotted key.')]:ops.add_argument('--'+name,help=help)
	for name,n,help in [('set',2,'Replace node with JSON.'),('set-string',2,'Replace node with a literal string.'),('add',3,'Add to parent: POINTER NAME_OR_INDEX JSON.'),('add-root',2,'Add to root: NAME_OR_INDEX JSON.'),('rename',2,'Rename object property: POINTER NAME.'),('type',2,'Check native type: POINTER TYPE.'),('append-model',2,'Append to array: POINTER MODEL.'),('insert-model',3,'Insert: PARENT NAME_OR_INDEX MODEL.'),('replace-model',2,'Replace: POINTER MODEL.'),('export-model',2,'Export node value: POINTER FILE.'),('export-and-register-model',2,'Export node value and archive a copy: POINTER FILE.'),('rename-model',2,'Rename archive: NAME NEW_NAME.'),('duplicate-model',2,'Duplicate archive: NAME NEW_NAME.'),('export-library-model',2,'Export archived model: NAME FILE.'),('set-setting',2,'Set a setting: KEY JSON_OR_STRING.')]:
		aliases=['--'+name]+(['--'+name.replace('-model','-template')] if name in ('append-model','insert-model','replace-model','export-model') else []);ops.add_argument(*aliases,nargs=n,help=help)
	for name,help in [('print','Print whole document.'),('copy-text','Copy whole document to clipboard.'),('list-models','List registered models as JSON.'),('validate-model-library','Validate all registered models.'),('reload-model-library','Reload registry and list status.'),('model-library-info','Print effective library directory and registry path.'),('show-settings','Print editor settings.'),('reset-settings','Restore settings defaults (requires --force).'),('add-to-model-library','Archive the current saved document.')]:ops.add_argument('--'+name,action='store_true',help=help)
	p.add_argument('--name',help='Optional archive filename for import or property name for duplication.')
	return p


class CliError(Exception):
	def __init__(self,code,message):super().__init__(message);self.code=code


def main(argv=None):
	p=parser_for_cli();a=p.parse_args(argv)
	def ptr(v):return '' if a.root_pointer else v
	def protect(dest,current=None):
		if Path(dest).exists() and (current is None or Path(dest).resolve()!=Path(current).resolve()) and not a.force:raise FileExistsError(f'Output exists: {dest}; use --force to replace it.')
	def emit(v):print(encode(v),end='')
	def guard_write():
		if a.readonly:raise CliError(9,'Read-only mode.')
	def lib():
		try:return ModelLibrary(registry_path(load_settings(),a.model_library))
		except (OSError,ValueError,TypeError,KeyError) as exc:raise CliError(8,str(exc)) from exc
	def model_source(v):
		if v.startswith('model:'):
			l=lib();return l.archive(l.entry(v[6:])['path'])
		return Path(v).resolve()
	def model(v):return Document.load(model_source(v)).data
	def save(doc,dest=None):
		try:doc.save(dest)
		except OSError as exc:raise CliError(6,str(exc)) from exc
	try:
		settings_op=a.show_settings or a.get_setting is not None or a.set_setting or a.reset_settings
		if settings_op:
			if a.file or a.new:raise CliError(2,'Settings commands do not take a document.')
			s=load_settings()
			if a.show_settings:emit(s)
			elif a.get_setting is not None:
				v=s
				for k in a.get_setting.split('.'):v=v[k]
				emit(v)
			elif a.set_setting:
				guard_write();key,value=a.set_setting;parts=key.split('.')
				if len(parts)!=2 or parts[0] not in DEFAULTS or parts[1] not in DEFAULTS[parts[0]]:raise CliError(2,'Unknown setting: '+key)
				try:value=strict_load(value)
				except ValueError:pass
				s[parts[0]][parts[1]]=value;save_settings(s)
			else:
				guard_write()
				if not a.force:raise CliError(9,'Reset settings requires --force.')
				save_settings(copy.deepcopy(DEFAULTS))
			return 0
		library_op=any((a.list_models,a.model_library_info,a.register_model,a.unregister_model,a.delete_model,a.rename_model,a.duplicate_model,a.validate_model,a.validate_model_library,a.reload_model_library,a.model_info,a.export_library_model,a.add_to_model_library))
		if library_op:
			if (a.file or a.new) and not a.add_to_model_library:raise CliError(2,'Library command does not take a document.')
			if a.add_to_model_library and (not a.file or a.new):raise CliError(2,'Specify --file for Add to Model Library.')
			l=lib()
			try:
				if a.model_library_info:emit({'directory':str(l.directory),'registry_file':str(l.registry)});return 0
				if a.list_models or a.reload_model_library or a.validate_model_library:
					r=[l.info(e) for e in l.entries];emit(r);return 8 if (a.validate_model_library or a.reload_model_library) and any(not e['valid'] for e in r) else 0
				if a.model_info or a.validate_model:
					r=l.info(l.entry(a.model_info or a.validate_model));emit(r);return 8 if a.validate_model and not r['valid'] else 0
				guard_write()
				if a.register_model or a.add_to_model_library:print(l.import_file(a.register_model or a.file,a.name,replace=a.force))
				elif a.unregister_model:l.remove(a.unregister_model)
				elif a.delete_model:
					if not a.force:raise CliError(9,'Deletion requires --force.')
					l.remove(a.delete_model,delete=True)
				elif a.rename_model:print(l.rename(*a.rename_model))
				elif a.duplicate_model:print(l.duplicate(*a.duplicate_model))
				elif a.export_library_model:l.export(*a.export_library_model,force=a.force)
				return 0
			except FileExistsError:raise
			except (OSError,ValueError,TypeError,KeyError) as exc:raise CliError(8,str(exc)) from exc
		if a.model and (a.file or a.validate or a.format):raise CliError(2,'--model is for a new document only.')
		if a.validate or a.format:
			if a.file or a.new:raise CliError(2,'Specify --validate or --format without --file/--new.')
			doc=Document.load(a.validate or a.format)
			if a.format:
				guard_write()
				if a.output:protect(a.output,doc.path)
				save(doc,a.output)
			print('Valid JSON.');return 0
		source=model_source(a.model) if a.model else None
		doc=Document.load(a.file) if a.file else Document(Document.load(source).data if source else default_value(a.root),path=a.new,model_path=source)
		readops=('get','type','get_type','validate_node','list_properties','search','print_node','copy_node','copy_pointer','session_info')
		writeops=('set','set_string','add','add_root','delete','rename','duplicate','move_up','move_down','append_model','insert_model','replace_model','export_model','export_and_register_model')
		operation=any(getattr(a,k) is not None for k in readops+writeops) or a.print or a.copy_text
		if operation or a.no_gui or a.output:
			if not (a.file or a.new):raise CliError(2,'Specify --file or --new.')
			if a.print:emit(doc.data);return 0
			if a.copy_text:copy_text(encode(doc.data));return 0
			if a.get is not None:emit(doc.get(ptr(a.get)));return 0
			if a.get_type is not None:print(doc.kind(ptr(a.get_type)));return 0
			if a.type:
				q,k=a.type
				if k not in TYPES:raise CliError(2,'Unknown native type: '+k)
				if doc.kind(ptr(q))!=k:raise CliError(4,'Native type mismatch.')
				print(k);return 0
			if a.validate_node is not None:
				r=doc.validation_report(ptr(a.validate_node));emit(r);return 4 if any(v is not None for v in r.values()) else 0
			if a.list_properties is not None:emit([{'pointer':q,'type':native_type(v)} for q,v in walk(doc,ptr(a.list_properties))]);return 0
			if a.search is not None:emit([{'pointer':q,'type':native_type(v)} for q,v in walk(doc) if a.search.casefold() in (q+' '+native_type(v)+' '+encode(v)).casefold()]);return 0
			if a.print_node is not None:print(node_text(doc,ptr(a.print_node)),end='');return 0
			if a.copy_node is not None:copy_text(node_text(doc,ptr(a.copy_node)));return 0
			if a.copy_pointer is not None:q=ptr(a.copy_pointer);doc.get(q);copy_text(q);return 0
			if a.session_info is not None:
				q=ptr(a.session_info);doc.get(q);emit({'pointer':q,'model_path':doc.model_path(q),'modified':doc.modified(q),'original_value':doc.original_value(q)});return 0
			if not operation and not a.new and not a.output:print('Valid JSON.');return 0
			guard_write()
			if a.export_and_register_model:
				q,dest=a.export_and_register_model;l=lib()
				try:out=l.export_selected(doc,ptr(q),dest,replace=a.force)
				except FileExistsError:raise
				except OSError as exc:raise CliError(6,str(exc)) from exc
				print(f'Model saved: {out}')
				try:
					l.check_selected_archive(a.name or out.name,doc.path)
					archived=l.import_file(out,a.name,replace=a.force)
				except FileExistsError:raise
				except (OSError,ValueError,TypeError,KeyError) as exc:raise CliError(8,f'Model exported; registration failed: {exc}') from exc
				print(f'Model registered: {archived}');return 0
			if a.export_model:
				q,dest=a.export_model;protect(dest);doc.export_model(ptr(q),dest);print(f'Model saved: {dest}');return 0
			if a.set:doc.replace(ptr(a.set[0]),read_json_arg(a.set[1]))
			if a.set_string:doc.replace(ptr(a.set_string[0]),a.set_string[1])
			if a.add:doc.add(a.add[0],a.add[1],read_json_arg(a.add[2]))
			if a.add_root:doc.add('',a.add_root[0],read_json_arg(a.add_root[1]))
			if a.delete is not None:doc.delete(a.delete)
			if a.rename:doc.rename(*a.rename)
			if a.duplicate is not None:duplicate_node(doc,a.duplicate,a.name)
			if a.move_up is not None:doc.move(a.move_up,-1)
			if a.move_down is not None:doc.move(a.move_down,1)
			if a.append_model:
				q,m=a.append_model
				if doc.kind(q)!='array':raise CliError(4,'Select an array.')
				doc.insert_model(q,'-',model(m),model_path=model_source(m))
			if a.insert_model:q,n,m=a.insert_model;doc.insert_model(q,n,model(m),model_path=model_source(m))
			if a.replace_model:q,m=a.replace_model;doc.replace(ptr(q),model(m),model_path=model_source(m))
			protect(a.output or a.new or a.file,a.file);save(doc,a.output);print(f'Saved: {doc.path}');return 0
		from json_gui import run
		return run(doc,readonly=a.readonly,theme=a.theme,expand=a.expand_all,selected=a.select,new=bool(a.new or a.model),library_override=a.model_library,no_library=a.no_model_library)
	except CliError as exc:print(f'Error: {exc}',file=sys.stderr);return exc.code
	except FileExistsError as exc:print(f'Error: {exc}',file=sys.stderr);return 7
	except FileNotFoundError as exc:print(f'Error: {exc}',file=sys.stderr);return 3
	except (KeyError,IndexError) as exc:print(f'Error: {exc}',file=sys.stderr);return 5
	except ValueError as exc:
		print(f'Error: {exc}',file=sys.stderr);return 5 if any(x in str(exc) for x in ('JSON Pointer','array index','descend into scalar')) else 4
	except (OSError,TypeError,ImportError,RuntimeError) as exc:print(f'Error: {exc}',file=sys.stderr);return 1
