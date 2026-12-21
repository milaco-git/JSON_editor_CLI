"""Static MSI authoring checks; these are not substitutes for WiX/Windows validation."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT/'installers/windows'
NS = {'w': 'http://wixtoolset.org/schemas/v4/wxs'}


class InstallerSourcesTests(unittest.TestCase):
	def setUp(self):
		self.product = ET.parse(WINDOWS/'sources/Product.wxs').getroot()
		self.ui = ET.parse(WINDOWS/'sources/UI.wxs').getroot()

	def test_payload_allowlist_and_versions(self):
		package = self.product.find('w:Package', NS)
		self.assertEqual(package.get('Scope'), 'perUser')
		self.assertEqual(package.get('Version'), re.search(r"^VERSION = '([^']+)'", (ROOT/'json_core.py').read_text(encoding='utf-8'), re.M).group(1))
		payload = [f.get('Source').removeprefix('$(var.SourceRoot)\\').replace('\\','/') for f in self.product.findall('.//w:File', NS)]
		expected = {f.name for f in ROOT.glob('json_*.py')} | {'launchers/json_editor_cli.cmd','launchers/json_editor_gui.pyw','installers/windows/resources/License.rtf'}
		expected |= {p.relative_to(ROOT).as_posix() for p in (ROOT/'icons').glob('*.png')}
		expected |= {'installers/windows/resources/defaults/'+p for p in ('json_editor_settings.json','models_lib/device.json','models_lib/models_library.json')}
		self.assertEqual(set(payload), expected)
		self.assertEqual(len(payload),len(expected))
		for path in payload: self.assertTrue((ROOT/path).is_file(),path)
		self.assertNotIn('json_editor_settings.json',payload)
		self.assertFalse(any(p.startswith('models_lib/') for p in payload))

	def test_component_ownership_and_no_data_deletion(self):
		components = self.product.findall('.//w:Component',NS)
		ids = {c.get('Id') for c in components}
		guids = {uuid.UUID(c.get('Guid')) for c in components}
		self.assertEqual(len(ids),len(components));self.assertEqual(len(guids),len(components))
		refs = [r.get('Id') for r in self.product.findall('.//w:ComponentRef',NS)]
		self.assertEqual(set(refs),ids);self.assertEqual(len(refs),len(ids))
		for c in components:
			keys = [k for k in c.findall('w:RegistryValue',NS) if k.get('KeyPath')=='yes']
			self.assertEqual(len(keys),1,c.get('Id'));self.assertEqual(keys[0].get('Root'),'HKCU')
		self.assertEqual(self.product.findall('.//w:RemoveFile',NS),[])
		self.assertEqual(self.product.findall('.//w:RemoveRegistryKey',NS),[])
		for folder in self.product.findall('.//w:RemoveFolder',NS): self.assertEqual(folder.get('On'),'uninstall')

	def test_runtime_probe_and_maintenance_conditions(self):
		actions = {a.get('Id'):a for a in self.product.findall('.//w:CustomAction',NS)}
		command = actions['PrepareRuntimeProbe'].get('Value')
		self.assertTrue(command.startswith('"[PYTHONDIR]\\python.exe" -I -c "'))
		self.assertIn('[RuntimeProbeCode]', command)
		code = self.product.find('.//w:Property[@Id="RuntimeProbeCode"]', NS).get('Value')
		compile(code,'<MSI prerequisite probe>','exec')
		self.assertIn('tkinter.Tk()',code);self.assertIn('pythonw.exe',code)
		self.assertIn('target.is_relative_to(data)',code)
		sequence = {a.get('Action'):a for a in self.product.findall('.//w:InstallExecuteSequence/w:Custom',NS)}
		self.assertEqual(sequence['VerifyRuntime'].get('Condition'),'NOT Installed')
		self.assertEqual(sequence['VerifyRuntime'].get('After'),'PrepareRuntimeProbe')
		self.assertEqual(actions['VerifyRuntime'].get('Return'),'check')
		self.assertEqual(actions['VerifyRuntime'].get('Execute'),'immediate')
		for version in range(10,16):
			for scope in ('HKCU','HKLM'):
				self.assertIn('ChoosePY'+str(version)+scope,actions)

	def test_ui_features_shortcuts_and_user_path(self):
		features = {f.get('Id'):f for f in self.product.findall('.//w:Feature',NS)}
		self.assertEqual(features['MainFeature'].get('AllowAbsent'),'no')
		self.assertEqual(features['DesktopFeature'].get('Level'),'2')
		self.assertEqual(features['PathFeature'].get('Level'),'1')
		for shortcut in self.product.findall('.//w:Shortcut',NS):
			self.assertEqual(shortcut.get('Target'),'[PYTHONDIR]\\pythonw.exe')
			self.assertEqual(shortcut.get('Arguments'), '-B "[INSTALLFOLDER]launchers\\json_editor_gui.pyw"')
		path = self.product.find('.//w:Environment',NS)
		self.assertEqual(path.get('Name'),'PATH');self.assertEqual(path.get('System'),'no');self.assertEqual(path.get('Permanent'),'no');self.assertEqual(path.get('Part'),'last')
		self.assertEqual({r.get('Value') for r in self.ui.findall('.//w:RadioButton',NS)},{'dark','light'})
		self.assertEqual(self.product.find('.//w:UIRef',NS).get('Id'),self.ui.find('.//w:UI',NS).get('Id'))

	def test_initial_theme_only_seeds_absent_settings(self):
		with tempfile.TemporaryDirectory() as temp:
			env = {**os.environ,'LOCALAPPDATA':temp,'JSON_EDITOR_MODE':'installed','PYTHONUTF8':'1'}
			env.pop('JSON_EDITOR_SETTINGS',None)
			code = "import sys,json; sys.path.insert(0,sys.argv[1]); import json_paths as p; from unittest.mock import patch; from json_settings import load_settings,save_settings\nwith patch.object(p,'installed_initial_theme',return_value='light'):\n s=load_settings(); assert s['appearance']['theme']=='light'; s['appearance']['theme']='dark'; save_settings(s); assert load_settings()['appearance']['theme']=='dark'\nprint('ok')"
			r = subprocess.run([sys.executable,'-c',code,str(ROOT)],cwd=temp,env=env,capture_output=True,text=True,encoding='utf-8',timeout=20)
			self.assertEqual(r.returncode,0,r.stderr)
			self.assertEqual(json.loads((Path(temp)/'JSON_editor_CLI/json_editor_settings.json').read_text(encoding='utf-8'))['appearance']['theme'],'dark')
