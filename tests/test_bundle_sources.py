"""Static Burn source checks, not native bundle execution."""
import unittest
import uuid
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT/'installers/windows'
NS = {'w':'http://wixtoolset.org/schemas/v4/wxs','bal':'http://wixtoolset.org/schemas/v4/wxs/bal','util':'http://wixtoolset.org/schemas/v4/wxs/util'}


class BundleSourcesTests(unittest.TestCase):
	def setUp(self):
		self.bundle = ET.parse(WINDOWS/'sources/Bundle.wxs').getroot().find('w:Bundle',NS)
		self.product = ET.parse(WINDOWS/'sources/Product.wxs').getroot().find('w:Package',NS)

	def test_bundle_identity_and_chain(self):
		self.assertEqual(self.bundle.get('Version'),self.product.get('Version'))
		self.assertNotEqual(uuid.UUID(self.bundle.get('UpgradeCode')),uuid.UUID(self.product.get('UpgradeCode')))
		chain = list(self.bundle.find('w:Chain',NS))
		self.assertEqual([p.get('Id') for p in chain],['PythonRuntime','EditorMsi'])
		self.assertTrue(all(p.get('Compressed')=='yes' and p.get('Vital')=='yes' for p in chain))
		self.assertEqual(chain[1].get('SourceFile'),'$(var.EditorMsi)')
		self.assertIn('WixBundleAction = 6',chain[1].get('{'+NS['bal']+'}DisplayInternalUICondition'))

	def test_prerequisite_preservation_and_detection(self):
		package = self.bundle.find('w:Chain/w:ExePackage',NS)
		self.assertEqual(package.get('Permanent'),'yes')
		self.assertEqual(package.get('PerMachine'),'no')
		self.assertIsNone(package.get('UninstallArguments'))
		searches = self.bundle.findall('util:RegistrySearch',NS)
		self.assertEqual(len(searches),12)
		self.assertEqual(set(package.get('DetectCondition').split(' OR ')),{s.get('Variable') for s in searches})
		for s in searches:
			self.assertEqual(s.get('Result'),'exists');self.assertEqual(s.get('Bitness'),'always64')
		for option in ('InstallAllUsers=0','Include_tcltk=1','PrependPath=0','AssociateFiles=0'):
			self.assertIn(option,package.get('InstallArguments'))

	def test_pinned_payload_and_consent(self):
		script = (WINDOWS/'scripts/build_setup.ps1').read_text()
		self.assertIn('https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe',script)
		self.assertIn('6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae',script)
		self.assertLess(script.index('Get-FileHash'),script.index("'build',"))
		self.assertIn('Get-AuthenticodeSignature',script)
		license = (WINDOWS/'resources/BundleLicense.rtf').read_text()
		self.assertIn('consent',license);self.assertIn('retained',license)
		self.assertIn('cancel Setup',license)

	def test_bundle_log_exists_before_quiet_build(self):
		# A successful WiX build may produce no output.
		script = (WINDOWS/'scripts/build_setup.ps1').read_text()
		create = 'New-Item -ItemType File -Path $log -Force | Out-Null'
		self.assertLess(script.index("$log = Join-Path $work 'bundle-build.log'"),script.index(create))
		self.assertLess(script.index(create),script.index('& $wix @arguments 2>&1 | Tee-Object -FilePath $log'))
		self.assertLess(script.index(create),script.index('Copy-Item -LiteralPath $log -Destination'))
