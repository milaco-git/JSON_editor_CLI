"""Regression checks for the native MSI validation failures reported in Phase 4."""
import os
import subprocess
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT/'installers/windows'
NS = {'w': 'http://wixtoolset.org/schemas/v4/wxs'}


class Phase4Rev2Tests(unittest.TestCase):
	def setUp(self):
		self.product = ET.parse(WINDOWS/'sources/Product.wxs').getroot()
		self.ui = ET.parse(WINDOWS/'sources/UI.wxs').getroot()
		self.properties = {p.get('Id'): p for p in self.product.findall('.//w:Property', NS)}
		self.actions = {a.get('Id'): a for a in self.product.findall('.//w:CustomAction', NS)}

	def test_radio_default_and_theme_precedence(self):
		control = self.ui.find('.//w:Control[@Type="RadioButtonGroup"]', NS)
		name = control.get('Property')
		self.assertEqual(name, 'EditorTheme')
		self.assertIn(self.properties[name].get('Value'), {r.get('Value') for r in control.findall('.//w:RadioButton', NS)})
		self.assertIsNone(self.properties['INITIALTHEME'].get('Value'))
		self.assertEqual(self.actions['InitializeThemeControl'].get('Value'), '[INITIALTHEME]')
		for sequence in ('InstallUISequence', 'InstallExecuteSequence'):
			rows = {r.get('Action'): r for r in self.product.findall(f'.//w:{sequence}/w:Custom', NS)}
			self.assertEqual(rows['RestoreTheme'].get('Condition'), 'NOT INITIALTHEME AND SAVEDTHEME')
			self.assertEqual(rows['DefaultTheme'].get('Condition'), 'NOT INITIALTHEME')
			self.assertEqual('InitializeThemeControl' in rows, sequence == 'InstallUISequence')
		publish = self.ui.find('.//w:Publish[@Dialog="EditorOptionsDlg"][@Control="Next"][@Property="INITIALTHEME"]', NS)
		self.assertEqual(publish.get('Value'), '[EditorTheme]')

	def test_short_custom_action_targets_and_private_payloads(self):
		for name in ('PrepareRuntimeProbe', 'PreparePersonalDataRemoval'):
			self.assertLessEqual(len(self.actions[name].get('Value')), 255)
		self.assertIn('[RuntimeProbeCode]', self.actions['PrepareRuntimeProbe'].get('Value'))
		self.assertIn('[CleanupCommand]', self.actions['PreparePersonalDataRemoval'].get('Value'))
		self.assertEqual(self.properties['CleanupCommand'].get('Value'), '$(var.CleanupCommand)')
		self.assertNotIn('CleanupCommand', self.actions['PreparePersonalDataRemoval'].get('Value').replace('[CleanupCommand]', ''))
		compile(self.properties['RuntimeProbeCode'].get('Value'), '<runtime probe>', 'exec')
		self.assertFalse(self.properties['CleanupCommand'].get('Secure'))

	def test_shortcuts_and_per_user_scope(self):
		package = self.product.find('w:Package', NS)
		self.assertEqual(package.get('Scope'), 'perUser')
		self.assertTrue(any(x.get('Condition') == 'NOT ALLUSERS' for x in package.findall('w:Launch', NS)))
		for shortcut in package.findall('.//w:Shortcut', NS):
			self.assertNotIn('[#', shortcut.get('Arguments'))
			self.assertIn('[INSTALLFOLDER]launchers\\json_editor_gui.pyw', shortcut.get('Arguments'))
		self.assertEqual(package.find('.//w:Feature[@Id="DesktopFeature"]', NS).get('Level'), '2')

	def test_build_python_discovery_source(self):
		build = (WINDOWS/'scripts/build_all.ps1').read_text(encoding='utf-8')
		selector = (WINDOWS/'scripts/select_build_python.ps1').read_text(encoding='utf-8')
		self.assertIn('Select-EditorBuildPython -PythonExe $PythonExe', build)
		self.assertIn('-All', selector)
		self.assertIn("'*\\Microsoft\\WindowsApps\\*'", selector)
		self.assertIn('Select-Object -First 1 -ExpandProperty Source', selector)
		self.assertIn('if ($PythonExe)', selector)
		self.assertIn('if ($code -ne 0)', build)

	@unittest.skipUnless(os.name == 'nt', 'Native Windows PowerShell selection test')
	def test_native_python_selection(self):
		ps = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
		result = subprocess.run([str(ps), '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(WINDOWS/'tests/test_select_build_python.ps1')], capture_output=True, text=True, errors='replace', timeout=30)
		self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
		self.assertIn('Build Python selection tests passed.', result.stdout)
