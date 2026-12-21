"""Installed/portable isolation and first-use safety tests, using real CLI processes."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstalledTests(unittest.TestCase):
	def setUp(self):
		self.temp = tempfile.TemporaryDirectory()
		self.addCleanup(self.temp.cleanup)
		self.base = Path(self.temp.name).resolve()
		self.data = self.base/'local data'/'JSON_editor_CLI'
		self.settings = self.data/'json_editor_settings.json'
		self.library = self.data/'models_lib'
		self.registry = self.library/'models_library.json'
		self.env = {**os.environ, 'LOCALAPPDATA': str(self.data.parent), 'JSON_EDITOR_MODE': 'installed', 'PYTHONUTF8': '1', 'DISPLAY': ''}
		self.env.pop('JSON_EDITOR_SETTINGS', None)

	def cli(self, *args, code=0, env=None):
		r = subprocess.run([sys.executable, str(ROOT/'json_editor.py'), *map(str,args)], cwd=self.base, env=self.env if env is None else env, capture_output=True, text=True, encoding='utf-8', timeout=20)
		self.assertEqual(r.returncode, code, r.stderr)
		return r.stdout

	def test_help_version_are_side_effect_free(self):
		self.assertIn('1.2.0', self.cli('--version'))
		self.cli('--help')
		self.assertFalse(self.data.exists())

	def test_first_use_and_preservation(self):
		self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')), 'dark')
		self.assertTrue(self.settings.is_file())
		self.assertFalse(self.library.exists())
		self.cli('--set-setting','appearance.theme','light')
		self.assertIn('device.json', self.cli('--list-models'))
		self.cli('--validate-model-library')
		self.assertTrue(self.registry.is_file())
		self.cli('--delete-model','device.json','--force')
		model = self.base/'personal.json';model.write_text('{"own": true}',encoding='utf-8')
		self.cli('--register-model',model)
		before = {p.name:p.read_bytes() for p in self.library.iterdir()}
		self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')), 'light')
		self.assertIn('personal.json', self.cli('--list-models'))
		self.assertNotIn('device.json', self.cli('--list-models'))
		self.assertEqual(before,{p.name:p.read_bytes() for p in self.library.iterdir()})

	def test_existing_directory_and_invalid_settings_are_preserved(self):
		self.library.mkdir(parents=True)
		own = self.library/'own.json';own.write_text('{}',encoding='utf-8')
		self.assertEqual(json.loads(self.cli('--list-models')), [])
		self.assertFalse(self.registry.exists())
		self.assertEqual(own.read_text(), '{}')
		self.settings.write_text('{broken',encoding='utf-8')
		self.cli('--show-settings',code=4)
		self.assertEqual(self.settings.read_text(), '{broken')

	def test_overrides_and_custom_paths(self):
		override = self.base/'custom settings.json'
		registry = self.base/'custom library'/'reg.json'
		env = {**self.env,'JSON_EDITOR_SETTINGS':str(override)}
		info = json.loads(self.cli('--model-library',registry,'--model-library-info',env=env))
		self.assertEqual(Path(info['registry_file']).resolve(),registry.resolve())
		self.assertFalse(self.data.exists());self.assertFalse(override.exists());self.assertFalse(registry.exists())
		self.cli('--set-setting','model_library.directory','other',env=env)
		info = json.loads(self.cli('--model-library-info',env=env))
		self.assertEqual(Path(info['directory']).resolve(),(self.data/'other').resolve())
		self.assertFalse(self.library.exists());self.assertFalse(self.settings.exists())

	def test_portable_and_installed_preferences(self):
		for mode in ('portable','installed'):
			env={**self.env,'JSON_EDITOR_MODE':mode,'APPDATA':str(self.base/'roaming')}
			code='import sys,json; sys.path.insert(0,sys.argv[1]); import json_paths as p; print(json.dumps([str(p.DATA_ROOT),str(p.PREFERENCES)]))'
			r=subprocess.run([sys.executable,'-c',code,str(ROOT)],cwd=self.base,env=env,capture_output=True,text=True,timeout=20)
			self.assertEqual(r.returncode,0,r.stderr)
			data,prefs=map(Path,json.loads(r.stdout))
			self.assertEqual(data.resolve(),(ROOT if mode=='portable' else self.data).resolve())
			self.assertEqual(prefs.resolve(),((self.base/'roaming'/'standalone-json-editor'/'preferences.json') if mode=='portable' else (self.data/'preferences.json')).resolve())
		self.assertFalse(self.data.exists())

	def test_gui_launcher_selects_installed_mode(self):
		r=subprocess.run([sys.executable,str(ROOT/'launchers/json_editor_gui.pyw'),'--model-library-info'],cwd=self.base,env={**self.env,'JSON_EDITOR_MODE':'portable'},capture_output=True,text=True,timeout=20)
		self.assertEqual(r.returncode,0,r.stderr)
		self.assertEqual(Path(json.loads(r.stdout)['registry_file']).resolve(), self.registry.resolve())
		self.assertTrue(self.registry.is_file())
