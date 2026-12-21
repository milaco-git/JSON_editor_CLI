"""Phase 4 static authoring checks and isolated native cleanup regression."""
import os
import subprocess
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT/'installers/windows'
NS = {'w': 'http://wixtoolset.org/schemas/v4/wxs', 'bal': 'http://wixtoolset.org/schemas/v4/wxs/bal', 't': 'http://wixtoolset.org/schemas/v4/thmutil'}


class Phase4SourcesTests(unittest.TestCase):
	def test_cleanup_double_consent_and_commit_only(self):
		product = ET.parse(WINDOWS/'sources/Product.wxs').getroot()
		properties = {p.get('Id'): p for p in product.findall('.//w:Property', NS)}
		for name in ('REMOVEEDITORPERSONALDATA', 'CONFIRMEDITORPERSONALDATA'):
			self.assertEqual(properties[name].get('Secure'), 'yes')
			self.assertIsNone(properties[name].get('Value'))
		actions = {a.get('Id'): a for a in product.findall('.//w:CustomAction', NS)}
		commit = actions['RemovePersonalDataCommit']
		self.assertEqual(commit.get('Execute'), 'commit')
		self.assertEqual(commit.get('Impersonate'), 'yes')
		self.assertEqual(commit.get('Return'), 'ignore')
		self.assertEqual(actions['PreparePersonalDataRemoval'].get('Property'), 'RemovePersonalDataCommit')
		self.assertIn('-EncodedCommand [CleanupCommand]', actions['PreparePersonalDataRemoval'].get('Value'))
		sequence = {a.get('Action'): a for a in product.findall('.//w:InstallExecuteSequence/w:Custom', NS)}
		condition = sequence['RemovePersonalDataCommit'].get('Condition')
		self.assertEqual(sequence['PreparePersonalDataRemoval'].get('Condition'), condition)
		self.assertEqual(sequence['RemovePersonalDataCommit'].get('Before'), 'InstallFinalize')
		for guard in ('Installed', 'REMOVE = "ALL"', 'REMOVEEDITORPERSONALDATA = "1"', 'CONFIRMEDITORPERSONALDATA = "1"', 'NOT UPGRADINGPRODUCTCODE', 'NOT WIX_UPGRADE_DETECTED', 'NOT REINSTALL', 'NOT MSIPATCHREMOVE', 'NOT DISABLEROLLBACK'):
			self.assertIn(guard, condition)
		self.assertFalse(any(a.get('Action') == 'RemovePersonalDataCommit' for a in product.findall('.//w:InstallUISequence/w:Custom', NS)))

	def test_uninstall_ui_and_burn_properties(self):
		ui = ET.parse(WINDOWS/'sources/UI.wxs').getroot()
		dialog = ui.find('.//w:Dialog[@Id="EditorRemoveDataDlg"]', NS)
		self.assertEqual({c.get('Property') for c in dialog.findall('w:Control[@Type="CheckBox"]', NS)}, {'REMOVEEDITORPERSONALDATA', 'CONFIRMEDITORPERSONALDATA'})
		self.assertTrue(any(p.get('Control') == 'RemoveButton' and p.get('Value') == 'EditorRemoveDataDlg' for p in ui.findall('.//w:Publish', NS)))
		bundle = ET.parse(WINDOWS/'sources/Bundle.wxs').getroot()
		variables = {v.get('Name'): v for v in bundle.findall('.//w:Variable', NS)}
		for name in ('RemovePersonalData', 'ConfirmPersonalData'):
			self.assertEqual(variables[name].get('Value'), '0')
			self.assertIsNone(variables[name].get('Persisted'))
		props = bundle.findall('.//w:MsiProperty', NS)
		self.assertEqual({p.get('Name') for p in props}, {'REMOVEEDITORPERSONALDATA', 'CONFIRMEDITORPERSONALDATA'})
		for prop in props:
			self.assertEqual(prop.get('Condition'), 'WixBundleAction = 4 AND RemovePersonalData = 1 AND ConfirmPersonalData = 1')
		theme = ET.parse(WINDOWS/'resources/BundleTheme.xml').getroot()
		page = theme.find('.//t:Page[@Name="Modify"]', NS)
		self.assertEqual({c.get('Name') for c in page.findall('t:Checkbox', NS)}, {'RemovePersonalData', 'ConfirmPersonalData'})
		self.assertIn('BundleTheme.xml', bundle.find('.//bal:WixStandardBootstrapperApplication', NS).get('ThemeFile'))

	def test_cleanup_is_fixed_scope_and_embedded(self):
		cleanup = (WINDOWS/'scripts/remove_personal_data.ps1').read_text(encoding='utf-8')
		for guard in ("'JSON_editor_CLI'", "'json_editor_settings.json', 'preferences.json', 'models_lib'", 'ReparsePoint', 'Assert-PlainPath', '[IO.Directory]::Delete($item.FullName, $false)', '[IO.File]::Delete($item.FullName)', 'LocalApplicationData', 'S-1-5-18', '.*.lock'):
			self.assertIn(guard, cleanup)
		self.assertNotIn('Remove-Item -Recurse', cleanup)
		self.assertNotIn('Remove-Item -LiteralPath', cleanup)
		build = (WINDOWS/'scripts/build_installer.ps1').read_text(encoding='utf-8')
		self.assertIn('remove_personal_data.ps1', build)
		self.assertIn('Invoke-EditorPersonalDataRemoval', build)
		self.assertIn('ToBase64String([Text.Encoding]::Unicode.GetBytes($cleanup))', build)
		self.assertIn('CleanupCommand=$encodedCleanup', build)

	def test_buildall_stages_and_validates_before_publication(self):
		build = (WINDOWS/'scripts/build_all.ps1').read_text(encoding='utf-8')
		self.assertIn('-OutputDirectory $stage', build)
		self.assertLess(build.index('& $wix msi validate'), build.index("'build_release.py'"))
		self.assertIn('if ($code -ne 0)', build)
		self.assertIn('build_all.ps1', (WINDOWS/'BuildAll.cmd').read_text())

	@unittest.skipUnless(os.name == 'nt', 'Native Windows PowerShell cleanup test')
	def test_native_cleanup_in_temporary_directory(self):
		ps = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
		result = subprocess.run([str(ps), '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(WINDOWS/'tests/test_remove_personal_data.ps1')], capture_output=True, text=True, errors='replace', timeout=60)
		self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
		self.assertIn('Personal-data removal tests passed.', result.stdout)
