"""Shared persistent application settings, independent of edited documents."""
import copy
from pathlib import Path
from json_core import strict_load, encode, atomic_write
from json_paths import ROOT, DATA_ROOT, SETTINGS, initialize_settings, initialize_library
DEFAULTS = {'appearance': {'theme': 'dark'}, 'model_library': {'directory': 'models_lib', 'registry_file': 'models_library.json', 'auto_load': True, 'auto_save': True}}


def load_settings():
	initialize_settings(SETTINGS)
	if not SETTINGS.exists(): return copy.deepcopy(DEFAULTS)
	v = strict_load(SETTINGS.read_text(encoding='utf-8-sig'))
	if not isinstance(v,dict): raise ValueError('Settings must be an object.')
	# Migrate settings keys in memory; do not overwrite old files automatically.
	lib = v.get('model_library', v.get('template_library', {}))
	if not isinstance(lib,dict): raise ValueError('Invalid model_library settings.')
	appearance = v.get('appearance', {})
	theme = appearance.get('theme') if isinstance(appearance,dict) else None
	result = {**v, 'model_library': {**DEFAULTS['model_library'], **lib}, 'appearance': {'theme': theme if theme in ('light','dark') else DEFAULTS['appearance']['theme']}}
	result.pop('template_library',None)
	validate_settings(result)
	return result


def validate_settings(v):
	if not isinstance(v.get('appearance'),dict) or v['appearance'].get('theme') not in ('light','dark'): raise ValueError('Theme must be dark or light.')
	lib = v['model_library']
	if type(lib['directory']) is not str or not lib['directory'].strip(): raise ValueError('Library directory must be a nonempty string.')
	name = lib['registry_file']
	if not isinstance(name,str) or not name or Path(name).name != name or '/' in name or '\\' in name or ':' in name or name in ('.','..'): raise ValueError('Registry file must be a simple filename.')
	for key in ('auto_load','auto_save'):
		if type(lib[key]) is not bool: raise ValueError(key+' must be boolean.')


def save_settings(v):
	validate_settings(v); SETTINGS.parent.mkdir(parents=True,exist_ok=True); atomic_write(SETTINGS,encode(v))


def registry_path(settings, override=None):
	if override: return Path(override).resolve()
	lib=settings['model_library']; path=(DATA_ROOT/Path(lib['directory'])/lib['registry_file']).resolve()
	initialize_library(path)
	return path
