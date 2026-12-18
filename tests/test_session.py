"""Tests for session-only node references, original values and history."""
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from json_core import Document, duplicate_node, node_text


class SessionTests(unittest.TestCase):
	def test_open_and_typed_original(self):
		d=Document({'a':1,'b':{'x':True}})
		self.assertFalse(d.modified('/a'));self.assertIsNone(d.model_path('/a'))
		for v in [True,1.0,'1',None,[]]:
			d.replace('/a',v);self.assertTrue(d.modified('/a'));self.assertEqual(d.original_value('/a'),1);self.assertFalse(d.modified(''))
		d.replace('/a',1);self.assertFalse(d.modified('/a'))
		d.replace('/b/x',False);self.assertTrue(d.modified('/b/x'));self.assertFalse(d.modified('/b'));self.assertFalse(d.modified(''))

	def test_import_and_restore(self):
		model=Path('models/device.json').resolve();d=Document({'devices':[]})
		d.insert_model('/devices','-',{'id':0,'items':[True,1]},model_path=model)
		for p in ('/devices/0','/devices/0/id','/devices/0/items','/devices/0/items/1'):
			self.assertEqual(d.model_path(p),str(model));self.assertFalse(d.modified(p))
		self.assertTrue(d.modified('/devices'))
		d.replace('/devices/0/id',128);self.assertTrue(d.modified('/devices/0/id'));self.assertEqual(d.model_path('/devices/0/id'),str(model));self.assertFalse(d.modified('/devices/0'))
		d.add('/devices/0','manual',1);self.assertIsNone(d.model_path('/devices/0/manual'));self.assertFalse(d.modified('/devices/0/manual'));self.assertTrue(d.modified('/devices/0'))
		d.restore_original('/devices/0/id');self.assertEqual(d.get('/devices/0/id'),0);self.assertFalse(d.modified('/devices/0/id'))
		d.restore_original('/devices/0');self.assertNotIn('manual',d.get('/devices/0'));self.assertFalse(d.modified('/devices/0'));self.assertEqual(d.model_path('/devices/0/items/0'),str(model))
		d.undo();self.assertIn('manual',d.get('/devices/0'));self.assertTrue(d.modified('/devices/0'));d.redo();self.assertNotIn('manual',d.get('/devices/0'))

	def test_model_insertion_structure_history(self):
		model=Path('device.json').resolve()
		for data,parent,name,child in [({'obj':{'old':1}},'/obj','new','/obj/new'),({'arr':[1]},'/arr','0','/arr/0'),({},'','new','/new'),([], '', '-', '/0')]:
			with self.subTest(parent=parent,data=data):
				d=Document(data);original=d.original_value(parent)
				self.assertEqual(d.insert_model(parent,name,{'v':[True]},model_path=model),child)
				self.assertTrue(d.modified(parent));self.assertTrue(d.dirty)
				if parent:self.assertFalse(d.modified(''))
				for suffix in ('','/v','/v/0'):
					self.assertFalse(d.modified(child+suffix));self.assertEqual(d.model_path(child+suffix),str(model))
				d.undo();self.assertFalse(d.modified(parent));self.assertEqual(d.get(parent),original)
				d.redo();self.assertTrue(d.modified(parent));self.assertEqual(d.model_path(child),str(model))
				d.restore_original(parent);self.assertFalse(d.modified(parent));self.assertEqual(d.get(parent),original)
				d.undo();self.assertTrue(d.modified(parent));self.assertEqual(d.model_path(child),str(model))
				d.redo();self.assertFalse(d.modified(parent))
				d.insert_model(parent,name,{'v':[True]},model_path=model);d.delete(child);self.assertFalse(d.modified(parent))

	def test_model_insertion_preserves_other_changes(self):
		d=Document({'obj':{'x':1},'arr':[1]},model_path='base.json')
		for parent,name,other,child in [('/obj','model','manual','/obj/model'),('/arr','-','-','/arr/2')]:
			d.add(parent,other,2);d.insert_model(parent,name,{'v':3},model_path='new.json');d.delete(child)
			self.assertTrue(d.modified(parent));self.assertFalse(d.modified(''))
		with tempfile.TemporaryDirectory() as tmp:
			d.insert_model('/obj','model',{'v':3},model_path='new.json')
			p=Path(tmp)/'data.json';q=Path(tmp)/'copy.json';d.save(p);d.save(q)
			self.assertTrue(d.modified('/obj'));self.assertFalse(d.modified('/obj/model'));self.assertFalse(d.dirty)
			self.assertEqual(set(Path(tmp).iterdir()),{p,q});self.assertFalse(Document.load(q).modified('/obj'))

	def test_array_paths_rename_duplicate_and_delete(self):
		d=Document({'a/b~c':[]});base='/a~1b~0c';m=Path('a.json').resolve();n=Path('b.json').resolve()
		d.insert_model(base,'-',{'v':0},model_path=m);d.insert_model(base,'0',{'v':2},model_path=n)
		d.replace(base+'/1/v',4);d.move(base+'/1',-1);self.assertEqual(d.model_path(base+'/0/v'),str(m));self.assertTrue(d.modified(base+'/0/v'));self.assertEqual(d.model_path(base+'/1/v'),str(n))
		d.rename(base,'renamed');self.assertEqual(d.model_path('/renamed/0/v'),str(m))
		duplicate_node(d,'/renamed/0');self.assertEqual(d.model_path('/renamed/1/v'),str(m));self.assertTrue(d.modified('/renamed/1/v'));self.assertEqual(d.model_path('/renamed/2/v'),str(n))
		d.delete('/renamed/0');self.assertEqual(d.model_path('/renamed/0/v'),str(m));self.assertEqual(d.model_path('/renamed/1/v'),str(n));d.undo();self.assertEqual(d.model_path('/renamed/2/v'),str(n));d.redo();self.assertEqual(d.model_path('/renamed/1/v'),str(n))

	def test_model_replacement_and_clear_undo(self):
		d=Document({'a':1},model_path='first.json');d.replace('/a',2);self.assertTrue(d.modified('/a'))
		d.replace('/a',2,model_path='second.json');self.assertFalse(d.modified('/a'));self.assertEqual(d.original_value('/a'),2)
		d.undo();self.assertTrue(d.modified('/a'));self.assertTrue(d.model_path('/a').endswith('first.json'));d.redo();self.assertTrue(d.model_path('/a').endswith('second.json'))
		d.clear_model_reference('');self.assertIsNone(d.model_path('/a'));self.assertIsNone(d.model_path(''));d.undo();self.assertTrue(d.model_path('/a').endswith('second.json'))

	def test_save_no_metadata_and_reopen(self):
		with tempfile.TemporaryDirectory() as tmp:
			p=Path(tmp)/'data.json';q=Path(tmp)/'copy.json';d=Document({'value':0},model_path='device.json');d.replace('/value',99);d.save(p);d.save(q)
			self.assertTrue(d.modified('/value'));self.assertFalse(d.dirty);self.assertTrue(d.model_path('/value'));self.assertEqual(set(Path(tmp).iterdir()),{p,q});self.assertEqual(node_text(d,''),q.read_text())
			reopened=Document.load(q);self.assertFalse(reopened.modified('/value'));self.assertIsNone(reopened.model_path('/value'));self.assertEqual(reopened.original_value('/value'),99)

	def test_structure_and_failed_edit(self):
		d=Document({'a':[1,2],'b':{'x':1}});d.move('/a/0',1);self.assertTrue(d.modified('/a'));self.assertFalse(d.modified('/a/0'));d.move('/a/1',-1);self.assertFalse(d.modified('/a'))
		d.rename('/b/x','y');self.assertTrue(d.modified('/b'));d.rename('/b/y','x');self.assertFalse(d.modified('/b'));d.replace('/b',{'x':3,'z':1});self.assertTrue(d.modified('/b'));self.assertTrue(d.modified('/b/x'));self.assertFalse(d.modified('/b/z'));d.restore_original('/b');self.assertEqual(d.get('/b'),{'x':1});self.assertFalse(d.modified('/b'))
		with self.assertRaises(ValueError):d.replace('/b/x',float('inf'))
		self.assertEqual(d.get('/b/x'),1);self.assertFalse(d.modified('/b/x'))

if __name__=='__main__':unittest.main()
