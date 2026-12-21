"""Distribution identity and default-library regression tests."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BaselineTests(unittest.TestCase):
	def test_distribution_and_default_library(self):
		self.assertFalse((ROOT/'examples').exists())
		self.assertFalse((ROOT/'ModelsLib').exists())
		self.assertTrue((ROOT/'tests/fixtures/settings.json').is_file())
		settings = json.loads((ROOT/'json_editor_settings.json').read_text(encoding='utf-8'))
		self.assertEqual(settings['model_library']['directory'], 'models_lib')
		with tempfile.TemporaryDirectory() as temp:
			env = {**os.environ, 'JSON_EDITOR_SETTINGS': str(Path(temp)/'missing.json'), 'DISPLAY': '', 'PYTHONUTF8': '1'}
			def cli(*args):
				result = subprocess.run([sys.executable, str(ROOT/'json_editor.py'), *args], cwd=temp, env=env, capture_output=True, text=True, encoding='utf-8', timeout=15)
				self.assertEqual(result.returncode, 0, result.stderr)
				return result.stdout
			self.assertEqual(cli('--version').strip(), 'JSON_editor_CLI 1.2.0')
			info = json.loads(cli('--model-library-info'))
			self.assertEqual(Path(info['directory']), ROOT/'models_lib')
			self.assertEqual(Path(info['registry_file']), ROOT/'models_lib/models_library.json')
			self.assertIn('device.json', cli('--list-models'))
			cli('--validate-model-library')
			self.assertFalse(Path(env['JSON_EDITOR_SETTINGS']).exists())
