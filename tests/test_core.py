"""Core and headless CLI regression tests for standard JSON and models."""
import sys
import tempfile
import unittest
import subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from json_core import Document, strict_load, pointer, parts
ROOT=Path(__file__).resolve().parents[1]

class CoreTests(unittest.TestCase):
	def test_types_and_mixed_arrays(self):
		d=Document.load(ROOT/'tests/fixtures/settings.json')
		for p,k in [('/build/mode','string'),('/build/warnings','array'),('/paths/compiler','string'),('/paths/includes','array'),('/ports/0','int'),('/extra','null'),('/build/verbose','boolean'),('/build/ratio','float'),('/mixed/3','object')]:self.assertEqual(d.kind(p),k)
		for v in [True,None,{'x':[1,'a']},[],2.5,'str']:d.add('/ports','-',v)
		self.assertEqual(d.get('/ports')[-6:],[True,None,{'x':[1,'a']},[],2.5,'str'])
	def test_pointer_editing(self):
		d=Document({'a/b~c':[{'p':'x'},{'p':'y'}]});p='/a~1b~0c'
		self.assertEqual(parts(pointer(('a/b~c','0'))),('a/b~c','0'));d.add(p,'0',{'p':'new'});d.move(p+'/2',-1);d.delete(p+'/0');d.rename(p,'other');self.assertEqual(d.get('/other/0/p'),'y')
		d.add('/other','-',d.get('/other/1'));d.undo();self.assertEqual(len(d.get('/other')),2);d.redo();self.assertEqual(len(d.get('/other')),3)
		with self.assertRaises(KeyError):d.replace('/absent',4)
	def test_models(self):
		d=Document({'devices':[]});t={'name':'new','settings':[1,True]};d.insert_model('/devices','-',t);d.insert_model('/devices','-',t);d.replace('/devices/0/settings/0',99);self.assertEqual(d.get('/devices/1'),t);self.assertEqual(t['settings'][0],1)
		with tempfile.TemporaryDirectory() as temp:
			p=Path(temp)/'device.json';d.export_model('/devices/0',p);self.assertEqual(Document.load(p).data['settings'][0],99)
	def test_sidecar_ignored(self):
		with tempfile.TemporaryDirectory() as temp:
			p=Path(temp)/'unicode test è.json';m=Path(str(p)+'.meta.json');m.write_text('invalid obsolete metadata');d=Document({'é':'x'},p);d.save();self.assertEqual(Document.load(p).data,{'é':'x'});self.assertEqual(m.read_text(),'invalid obsolete metadata');d.save(Path(temp)/'copy.json');self.assertFalse((Path(temp)/'copy.json.meta.json').exists())
	def test_invalid(self):
		for text in ['{"x":1,"x":2}','NaN','Infinity','1e999','[1,]']:
			with self.assertRaises(ValueError):strict_load(text)
		with self.assertRaises(ValueError):Document({1:'bad'})
	def test_validation_report(self):
		d=Document({'a/b':[1,{'value':True}], 'other':None});self.assertTrue(all(v is None for v in d.validation_report().values()))
		d.data['a/b'][1]['value']=float('nan');report=d.validation_report()
		for p in ('','/a~1b','/a~1b/1','/a~1b/1/value'):self.assertIsNotNone(report[p])
		self.assertIsNone(report['/other']);self.assertIsNone(report['/a~1b/0']);self.assertEqual(d.validation_report('/other'),{'/other':None})
		with self.assertRaises(ValueError):d.validate()
		d.data['a/b'][1]['value']=True
		with self.assertRaises(ValueError):d.replace('/other',float('inf'))
		self.assertIsNone(d.get('/other'));d.validate()
	def test_cli(self):
		with tempfile.TemporaryDirectory() as temp:
			p=Path(temp)/'test with spaces.json';t=Path(temp)/'model.json';t.write_text('{"name":"New","array":[1,true,null]}');out=Path(temp)/'export.json'
			def cli(*args,code=0):
				r=subprocess.run([sys.executable,str(ROOT/'json_editor.py'),*map(str,args)],capture_output=True,text=True,cwd=temp);self.assertEqual(r.returncode,code,r.stderr);return r.stdout
			cli('--new',p,'--model',t,'--no-gui');cli('--file',p,'--add-root','devices','[]');cli('--file',p,'--append-model','/devices',t);cli('--file',p,'--insert-model','/devices','-',t);cli('--file',p,'--set-string','/devices/0/name','Edited');self.assertEqual(cli('--file',p,'--get','/devices/1/name').strip(),'"New"');cli('--file',p,'--export-model','/devices/0',out);self.assertEqual(Document.load(out).data['name'],'Edited');cli('--file',p,'--replace-model','/devices/0',t);cli('--file',p,'--rename','/devices','items');cli('--file',p,'--type','/items','array');cli('--file',p,'--type','/items','array_path',code=2);cli('--validate',p);cli('--format',p);cli('--new',p,'--no-gui',code=7);cli('--file',p,'--delete','/items');self.assertNotIn('items',Document.load(p).data);self.assertFalse(Path(str(p)+'.meta.json').exists())

if __name__=='__main__':unittest.main()
