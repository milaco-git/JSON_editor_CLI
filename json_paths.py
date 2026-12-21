"""Application paths and non-destructive first-use initialization."""
import json
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from json_core import atomic_write, encode

ROOT = Path(__file__).resolve().parent
SEED_ROOT = ROOT/'installers/windows/resources/defaults'
MODE = os.environ.get('JSON_EDITOR_MODE', 'portable').lower()
if MODE not in ('portable', 'installed'):
	raise ValueError('JSON_EDITOR_MODE must be portable or installed.')
if MODE == 'installed':
	local = os.environ.get('LOCALAPPDATA')
	if not local or not Path(local).is_absolute():
		raise ValueError('Installed mode requires an absolute LOCALAPPDATA directory.')
	DATA_ROOT = Path(local)/'JSON_editor_CLI'
else:
	DATA_ROOT = ROOT
SETTINGS_OVERRIDE = os.environ.get('JSON_EDITOR_SETTINGS')
SETTINGS = Path(SETTINGS_OVERRIDE or str(DATA_ROOT/'json_editor_settings.json')).absolute()
PREFERENCES = DATA_ROOT/'preferences.json' if MODE == 'installed' else Path(os.environ.get('APPDATA') or os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'standalone-json-editor'/'preferences.json'


@contextmanager
def initialization_lock(target):
	"""Serialize first-use initialization; never remove a lock owned by another process."""
	DATA_ROOT.mkdir(parents=True, exist_ok=True)
	lock = DATA_ROOT/('.'+target+'.init.lock')
	try:
		fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
	except FileExistsError as exc:
		raise OSError('User data initialization is busy. Close other editor instances and retry.') from exc
	try:
		with os.fdopen(fd, 'w') as stream: stream.write(str(os.getpid()))
		yield
	finally:
		lock.unlink(missing_ok=True)


def installed_initial_theme():
	"""Read the MSI's first-use theme only for the registered application directory."""
	if MODE != 'installed' or os.name != 'nt': return None
	import winreg
	try:
		with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\JSON_editor_CLI\Installer', 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
			install_dir, _ = winreg.QueryValueEx(key, 'InstallDir')
			theme, _ = winreg.QueryValueEx(key, 'InitialTheme')
			if isinstance(install_dir, str) and install_dir and Path(install_dir).resolve() == ROOT and theme in ('dark', 'light'): return theme
	except (OSError, ValueError, RuntimeError):
		pass
	return None


def initialize_settings(path):
	"""Seed only the default installed settings; an explicit override is never seeded."""
	if MODE != 'installed' or SETTINGS_OVERRIDE or path != SETTINGS or path.exists() or path.is_symlink(): return
	with initialization_lock('settings'):
		if not path.exists() and not path.is_symlink():
			text = (SEED_ROOT/'json_editor_settings.json').read_text(encoding='utf-8-sig')
			theme = installed_initial_theme()
			if theme in ('dark', 'light'):
				seed = json.loads(text)
				seed['appearance']['theme'] = theme
				text = encode(seed)
			atomic_write(path, text)


def initialize_library(registry):
	"""Publish the bundled library once, without merging into existing user directories."""
	if MODE != 'installed': return
	library = DATA_ROOT/'models_lib'
	if registry != (library/'models_library.json').resolve() or library.exists() or library.is_symlink(): return
	with initialization_lock('library'):
		if library.exists() or library.is_symlink(): return
		# Stage the whole seed before publishing so readers cannot see a partial registry.
		with tempfile.TemporaryDirectory(prefix='.library-seed-', dir=DATA_ROOT) as temp:
			seed = Path(temp)/'models_lib'
			shutil.copytree(SEED_ROOT/'models_lib', seed)
			if not library.exists() and not library.is_symlink(): seed.rename(library)
