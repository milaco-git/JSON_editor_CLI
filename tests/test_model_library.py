"""Archive persistence, safety and failure rollback tests."""
import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from json_model_library import ModelLibrary
from json_core import Document

class LibraryTests(unittest.TestCase):
	def setUp(self):
		self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.registry=self.root/'models_lib'/'models_library.json';self.source=self.root/'device.json';self.source.write_bytes(b'{"a":[1,true,null]}\r\n');self.lib=ModelLibrary(self.registry)
	def test_archive_restart_independence(self):
		p=self.lib.import_file(self.source);self.assertEqual(p.read_bytes(),self.source.read_bytes());self.source.unlink();lib=ModelLibrary(self.registry);self.assertEqual(lib.read(p.name),{'a':[1,True,None]});self.assertEqual(lib.entries[0]['path'],p.name);self.assertEqual(lib.import_file(p),p)
	def test_corrupt_registry_preserved(self):
		self.registry.parent.mkdir();self.registry.write_text('broken');with_error=self.registry.read_bytes()
		with self.assertRaises(ValueError):ModelLibrary(self.registry)
		self.assertEqual(self.registry.read_bytes(),with_error)
	def test_import_and_delete_rollback(self):
		with patch.object(self.lib,'commit',side_effect=OSError('disk error')):
			with self.assertRaises(OSError):self.lib.import_file(self.source)
		self.assertFalse((self.registry.parent/self.source.name).exists());p=self.lib.import_file(self.source);old=p.read_bytes();self.source.write_text('{"a":2}')
		with patch.object(self.lib,'commit',side_effect=OSError('disk error')):
			with self.assertRaises(OSError):self.lib.import_file(self.source,replace=True)
			with self.assertRaises(OSError):self.lib.remove(p.name,delete=True)
			with self.assertRaises(OSError):self.lib.rename(p.name,'renamed.json')
		self.assertEqual(p.read_bytes(),old);self.assertEqual(self.lib.read(p.name),{'a':[1,True,None]})
	def test_conflict_invalid_missing(self):
		p=self.lib.import_file(self.source);old=self.registry.read_bytes();self.source.write_text('NaN')
		with self.assertRaises(ValueError):self.lib.import_file(self.source,replace=True)
		self.assertEqual(self.registry.read_bytes(),old)
		for name in ['../bad.json','models_library.json','MODELS_LIBRARY.JSON','C:\\bad.json']:
			with self.assertRaises(ValueError):self.lib.archive(name)
		p.unlink();self.assertFalse(self.lib.info(self.lib.entries[0])['valid']);self.assertEqual(ModelLibrary(self.registry).entries,self.lib.entries)
	def test_external_registry_conflict(self):
		p=self.lib.import_file(self.source);second=ModelLibrary(self.registry);second.duplicate(p.name,'copy.json')
		with self.assertRaises(ValueError):self.lib.remove(p.name,delete=True)
		self.assertTrue(p.exists());self.lib.reload();self.assertEqual(len(self.lib.entries),2)

	def test_import_path_migration(self):
		from json_core import strict_load,encode
		p=self.lib.import_file(self.source);r=strict_load(self.registry.read_text());e=r['models'][0];self.assertEqual(e['import_path'],str(self.source));e['source_path']=e.pop('import_path');e['custom']='preserve';self.registry.write_text(encode(r))
		l=ModelLibrary(self.registry);e=l.entries[0];self.assertEqual(e['import_path'],str(self.source));self.assertNotIn('source_path',e);self.assertEqual(e['custom'],'preserve');self.assertNotIn('source_path',strict_load(self.registry.read_text())['models'][0]);self.assertEqual(l.read(p.name),{'a':[1,True,None]})
		l.import_file(p);self.assertEqual(l.entries[0]['import_path'],str(self.source))

if __name__=='__main__':unittest.main()
