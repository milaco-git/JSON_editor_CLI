"""Portable archive and release publication tests, using disposable files only."""
import importlib.util
import os
import shutil
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('build_release', ROOT/'installers/windows/scripts/build_release.py')
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class ReleasePackagingTests(unittest.TestCase):
	def setUp(self):
		self.temp = tempfile.TemporaryDirectory()
		self.addCleanup(self.temp.cleanup)
		self.base = Path(self.temp.name).resolve()
		self.root = self.base/'source'
		for entry in release.manifest_paths(ROOT):
			target = self.root/entry
			target.parent.mkdir(parents=True, exist_ok=True)
			shutil.copyfile(ROOT/entry, target)
		(self.root/'models_lib').mkdir()
		(self.root/'models_lib/private.json').write_text('private model', encoding='utf-8')
		(self.root/'json_editor_settings.json').write_text('private settings', encoding='utf-8')
		(self.root/'personal.json').write_text('private document', encoding='utf-8')
		(self.root/'installers/windows/output').mkdir()
		(self.root/'installers/windows/output/old.exe').write_bytes(b'old')
		self.stage, self.output = self.base/'stage', self.base/'output'
		self.stage.mkdir(); self.output.mkdir()
		self.names = release.release_names('1.2.0')

	def fake_binaries(self):
		# Only the container-format checks are exercised; these are not real packages.
		(self.stage/self.names[1]).write_bytes(bytes.fromhex('D0CF11E0A1B11AE1') + b'test')
		header = bytearray(64); header[:2] = b'MZ'; struct.pack_into('<I', header, 60, 64)
		(self.stage/self.names[2]).write_bytes(header + b'PE\0\0test')
		for name in release.LOGS: (self.stage/name).write_text('test log', encoding='utf-8')

	def test_clean_portable_archive(self):
		archive = self.stage/self.names[0]
		release.create_portable(self.root, archive)
		with zipfile.ZipFile(archive) as z:
			self.assertIsNone(z.testzip())
			self.assertNotIn('JSON_editor_CLI/models_lib/private.json', z.namelist())
			self.assertNotIn('JSON_editor_CLI/personal.json', z.namelist())
			self.assertFalse(any('/output/' in name for name in z.namelist()))
			for seed in release.SEED_FILES:
				self.assertEqual(z.read('JSON_editor_CLI/'+seed), (self.root/(release.SEEDS+seed)).read_bytes())
		self.assertEqual((self.root/'json_editor_settings.json').read_text(), 'private settings')
		self.assertTrue((self.root/'models_lib/private.json').exists())

	def test_reject_unsafe_manifest_entries(self):
		manifest = self.root/release.MANIFEST
		original = manifest.read_text(encoding='utf-8')
		for entry in ('../outside.json', 'models_lib/private.json', 'json_editor_settings.json', 'installers/windows/output/old.exe', 'README.md', 'C:/outside.json'):
			with self.subTest(entry=entry):
				manifest.write_text(original+'\n'+entry+'\n', encoding='utf-8')
				with self.assertRaises(ValueError): release.manifest_paths(self.root)

	def test_publish_and_verify_all_artifacts(self):
		self.fake_binaries()
		(self.output/'unrelated.txt').write_text('keep', encoding='utf-8')
		release.build_release(self.root, self.stage, self.output, '1.2.0')
		release.verify_checksums(self.output, self.names)
		self.assertTrue((self.output/'logs/msi-validation.log').exists())
		self.assertEqual((self.output/'unrelated.txt').read_text(), 'keep')
		(self.output/self.names[2]).write_bytes(b'tampered')
		with self.assertRaises(ValueError): release.verify_checksums(self.output, self.names)

	def test_bad_binaries_do_not_replace_previous_output(self):
		self.fake_binaries()
		(self.stage/self.names[2]).write_bytes(b'invalid executable')
		previous = self.output/self.names[2]; previous.write_bytes(b'previous')
		with self.assertRaises(ValueError): release.build_release(self.root, self.stage, self.output, '1.2.0')
		self.assertEqual(previous.read_bytes(), b'previous')

	def test_publish_rolls_back_replaced_files_on_error(self):
		self.fake_binaries()
		for name in self.names: (self.output/name).write_bytes(b'previous-'+name.encode())
		(self.output/release.CHECKSUMS).write_text('previous manifest', encoding='ascii')
		original = os.replace
		failed = False
		def fail_once(src, dst):
			nonlocal failed
			if Path(dst).name == self.names[1] and not failed:
				failed = True
				raise OSError('simulated publish failure')
			return original(src, dst)
		with patch.object(release.os, 'replace', side_effect=fail_once):
			with self.assertRaises(OSError): release.build_release(self.root, self.stage, self.output, '1.2.0')
		for name in self.names: self.assertEqual((self.output/name).read_bytes(), b'previous-'+name.encode())
		self.assertEqual((self.output/release.CHECKSUMS).read_text(), 'previous manifest')
