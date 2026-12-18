"""Headless CLI integration tests; every advertised command exercised or adapter mocked."""
import json
import io
from contextlib import redirect_stdout, redirect_stderr
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from json_core import Document
from json_cli import main, parser_for_cli

class CliTests(unittest.TestCase):
	def setUp(self):
		self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name).resolve();self.registry=self.base/'library space'/'models_library.json';self.settings=self.base/'editor.json';self.file=self.base/'document é.json';self.file.write_text('{"a":{"nested":[1,true,null]},"items":[{"id":1},{"id":2}],"b":"text"}',encoding='utf-8');self.env={**os.environ,'JSON_EDITOR_SETTINGS':str(self.settings),'DISPLAY':'','PYTHONUTF8':'1'}
	def cli(self,*args,code=0):
		# Exercise parser and dispatcher directly for exhaustive coverage; subprocess smoke tests below.
		out=io.StringIO();err=io.StringIO();cwd=Path.cwd()
		try:
			os.chdir(self.base)
			with patch.dict(os.environ,self.env),patch('json_settings.SETTINGS',self.settings),redirect_stdout(out),redirect_stderr(err):
				try:rc=main(list(map(str,args)))
				except SystemExit as exc:rc=exc.code
		finally:os.chdir(cwd)
		self.assertEqual(rc,code,(args,out.getvalue(),err.getvalue()));return out.getvalue()
	def doc(self,*args,code=0):return self.cli('--file',self.file,*args,code=code)
	def lib(self,*args,code=0):return self.cli('--model-library',self.registry,*args,code=code)
	def test_model_insertion_session_before_save(self):
		model=self.base/'insertion.json';model.write_text('{"v":3}')
		original_save=Document.save
		for args,parent,child in [(('--insert-model','/a','model',model),'/a','/a/model'),(('--append-model','/items',model),'/items','/items/2')]:
			with self.subTest(parent=parent):
				def check_save(doc,*a,**kw):
					self.assertTrue(doc.modified(parent));self.assertFalse(doc.modified(''))
					self.assertFalse(doc.modified(child));self.assertEqual(doc.model_path(child),str(model.resolve()))
					return original_save(doc,*a,**kw)
				with patch.object(Document,'save',autospec=True,side_effect=check_save) as save:
					self.doc(*args);self.assertEqual(save.call_count,1)
				self.assertEqual(Document.load(self.file).get(child),{'v':3})
				self.assertFalse(json.loads(self.doc('--session-info',parent))['modified'])

	def test_real_headless_process(self):
		for args,expected in [(['--file',str(self.file),'--print'],0),(['--file',str(self.file),'--get','/missing'],5),(['--model-library',str(self.registry),'--register-model',str(self.file)],0),(['--model-library',str(self.registry),'--list-models'],0)]:
			r=subprocess.run([sys.executable,str(ROOT/'json_editor.py'),*args],cwd=self.base,env=self.env,capture_output=True,text=True,encoding='utf-8',timeout=15);self.assertEqual(r.returncode,expected,r.stderr)
		self.assertTrue((self.registry.parent/self.file.name).exists())
	def test_info_and_creation(self):
		self.assertIn('1.1.0',self.cli('--version'));self.assertIn('--append-model',self.cli('--help'));p=self.base/'new.json';self.cli('--new',p,'--root','array','--no-gui');self.assertEqual(Document.load(p).data,[]);self.cli('--new',p,'--no-gui',code=7);self.cli('--new',p,'--force','--no-gui');self.assertEqual(Document.load(p).data,{});self.doc('--no-gui');self.cli('--validate',p);self.cli('--format',p);out=self.base/'out.json';self.doc('--output',out);self.assertEqual(Document.load(out).data,Document.load(self.file).data)
	def test_read_operations(self):
		self.assertEqual(json.loads(self.doc('--print')),Document.load(self.file).data);self.assertEqual(json.loads(self.doc('--get','/a/nested/1')),True);self.assertEqual(self.doc('--get-type','/items').strip(),'array');self.assertEqual(self.doc('--type','/a','object').strip(),'object');self.assertEqual(json.loads(self.doc('--print-node','/a')),{'a':{'nested':[1,True,None]}});self.assertEqual(json.loads(self.doc('--print-node','/items/0')),{'id':1});self.assertEqual(json.loads(self.doc('--get','ignored','--root-pointer')),Document.load(self.file).data);self.assertIn('/a/nested/1',json.loads(self.doc('--validate-node','/a')));self.assertIn({'pointer':'/a/nested/1','type':'boolean'},json.loads(self.doc('--list-properties','/a')));self.assertIn({'pointer':'/b','type':'string'},json.loads(self.doc('--search','text')));self.doc('--readonly','--print')
	def test_write_operations(self):
		self.doc('--set','/a/nested/0','3');self.doc('--set-string','/b','literal é');self.doc('--add','/items','-','{"id":3}');self.doc('--add-root','x','false');self.doc('--rename','/x','flag');self.doc('--duplicate','/flag','--name','flag2');self.doc('--duplicate','/items/0');self.doc('--move-down','/items/1');self.doc('--move-up','/items/2');self.doc('--delete','/flag');d=Document.load(self.file);self.assertEqual(d.get('/items'),[{'id':1},{'id':1},{'id':2},{'id':3}]);self.assertEqual(d.get('/b'),'literal é');self.assertFalse(d.get('/flag2'));self.assertEqual(d.get('/a/nested/0'),3)
	def test_failure_codes_and_no_mutation(self):
		old=self.file.read_bytes();self.doc('--set','/a','NaN',code=4);self.doc('--set','/missing','1',code=5);self.doc('--get','invalid',code=5);self.doc('--readonly','--delete','/a',code=9);self.doc('--type','/a','array',code=4);self.doc('--type','/a','nonsense',code=2);self.doc('--output',self.base/'missing'/'x.json',code=6);self.cli('--validate',self.base/'absent.json',code=3);self.cli('--file',self.file,'--new','x',code=2);self.assertEqual(self.file.read_bytes(),old)
	def test_model_document_operations(self):
		m=self.base/'model.json';m.write_text('{"id":9}');self.lib('--register-model',m);self.lib('--new',self.base/'new.json','--model','model:model.json','--no-gui');self.assertEqual(Document.load(self.base/'new.json').data,{'id':9});self.lib('--file',self.file,'--append-model','/items','model:model.json');self.doc('--insert-model','/a','child',m);self.doc('--replace-model','/items/0',m);self.doc('--export-model','/items/0',self.base/'export.json');self.assertEqual(Document.load(self.base/'export.json').data,{'id':9});self.lib('--file',self.file,'--add-to-model-library');self.assertEqual(len(json.loads(self.lib('--list-models'))),2)
	def test_library_operations(self):
		m=self.base/'model.json';m.write_bytes(b'{"id":9}\r\n');self.lib('--register-model','model.json');archive=self.registry.parent/'model.json';self.assertEqual(archive.read_bytes(),m.read_bytes());m.write_text('{"id":7}');self.lib('--register-model',m,code=7);self.lib('--register-model',m,'--name','other.json');self.assertEqual(Document.load(archive).data,{'id':9});self.lib('--register-model',m,'--force');self.assertEqual(Document.load(archive).data,{'id':7});self.lib('--validate-model','model.json');self.lib('--validate-model-library');self.lib('--reload-model-library');self.assertTrue(json.loads(self.lib('--model-info','model.json'))['valid']);self.lib('--duplicate-model','model.json','copy.json');self.lib('--rename-model','copy.json','renamed.json');self.lib('--export-library-model','renamed.json',self.base/'export.json');self.lib('--delete-model','renamed.json',code=9);self.lib('--delete-model','renamed.json','--force');self.assertFalse((archive.parent/'renamed.json').exists());self.lib('--unregister-model','other.json');self.assertTrue((archive.parent/'other.json').exists());m.unlink();self.assertEqual(len(json.loads(self.lib('--list-models'))),1);archive.unlink();self.lib('--validate-model-library',code=8)
	def test_settings(self):
		self.assertEqual(json.loads(self.cli('--get-setting','model_library.directory')),'models_lib');self.cli('--set-setting','model_library.directory',str(self.registry.parent));self.assertEqual(json.loads(self.cli('--show-settings'))['model_library']['directory'],str(self.registry.parent));self.cli('--set-setting','model_library.auto_load','false');self.assertFalse(json.loads(self.cli('--get-setting','model_library.auto_load')));self.cli('--set-setting','model_library.auto_save','7',code=4);self.cli('--reset-settings',code=9);self.cli('--reset-settings','--force');self.assertTrue(json.loads(self.cli('--get-setting','model_library.auto_load')))
	def test_clipboard_dispatch(self):
		with patch('json_cli.copy_text') as cb:
			self.assertEqual(main(['--file',str(self.file),'--copy-text']),0);self.assertEqual(json.loads(cb.call_args.args[0]),Document.load(self.file).data)
			self.assertEqual(main(['--file',str(self.file),'--copy-node','/a']),0);self.assertIn('a',json.loads(cb.call_args.args[0]));self.assertEqual(main(['--file',str(self.file),'--copy-pointer','/a']),0);self.assertEqual(cb.call_args.args[0],'/a')
	def test_gui_dispatch_flags(self):
		with patch('json_gui.run',return_value=0) as run:
			self.assertEqual(main(['--file',str(self.file),'--theme','light','--expand-all','--select','/a','--no-model-library','--readonly','--model-library',str(self.registry)]),0);self.assertEqual(run.call_args.kwargs,{'readonly':True,'theme':'light','expand':True,'selected':'/a','new':False,'library_override':str(self.registry),'no_library':True})

	def test_settings_and_session_commands(self):
		self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')),'dark');self.cli('--set-setting','appearance.theme','light');self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')),'light');self.cli('--set-setting','appearance.theme','bad',code=4);self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')),'light')
		self.settings.write_text('{"appearance":{"theme":"broken"}}');self.assertEqual(json.loads(self.cli('--get-setting','appearance.theme')),'dark')
		m=self.base/'test model.json';m.write_text('{"a":10}');self.lib('--register-model',m);r=json.loads(self.lib('--model-info',m.name));self.assertEqual(r['import_path'],str(m));self.assertNotIn('source_path',r)
		self.assertEqual(json.loads(self.lib('--model-library-info')),{'directory':str(self.registry.parent),'registry_file':str(self.registry)})
		dest=self.base/'new.json';r=json.loads(self.lib('--new',dest,'--model','model:'+m.name,'--session-info','/a'));self.assertEqual(r['model_path'],str(self.registry.parent/m.name));self.assertEqual(r['original_value'],10);self.assertFalse(r['modified']);self.assertFalse(dest.exists())
		self.lib('--new',dest,'--model','model:'+m.name,'--no-gui');r=json.loads(self.cli('--file',dest,'--session-info','/a'));self.assertIsNone(r['model_path']);self.assertEqual(r['original_value'],10)


	def test_export_and_register_model(self):
		old=self.file.read_bytes();out=self.base/'selected.json';archive=self.registry.parent/out.name
		args=('--file',self.file,'--export-and-register-model','/a',out)
		self.lib(*args);self.assertEqual(Document.load(out).data,{'nested':[1,True,None]});self.assertEqual(out.read_bytes(),archive.read_bytes());self.assertEqual(self.file.read_bytes(),old)
		self.lib(*args,code=7);out.unlink();self.lib(*args,code=7);self.assertTrue(out.exists());self.lib(*args,'--force');self.lib(*args,'--readonly',code=9)
		self.lib('--file',self.file,'--export-and-register-model','/a',self.registry,'--force',code=4)
		self.lib('--file',self.file,'--export-and-register-model','/a',self.file,'--force',code=4);self.assertEqual(self.file.read_bytes(),old)
		self.lib('--file',self.file,'--export-and-register-model','/a',self.base/'renamed.json','--name','second.json');self.assertTrue((self.registry.parent/'second.json').exists())
		self.lib('--file',self.file,'--export-and-register-model','ignored',self.base/'root.json','--root-pointer');self.assertEqual(Document.load(self.base/'root.json').data,Document.load(self.file).data)

	def test_export_and_register_failures(self):
		out=self.base/'selected.json';self.registry.parent.mkdir();self.registry.write_text('broken');self.lib('--file',self.file,'--export-and-register-model','/a',out,code=8);self.assertFalse(out.exists())
		self.registry.unlink();self.lib('--file',self.file,'--export-and-register-model','/a',self.base/'missing'/'out.json',code=6);self.assertFalse(self.registry.exists())
		self.lib('--file',self.file,'--export-and-register-model','/missing',out,code=5);self.assertFalse(out.exists());self.assertFalse(self.registry.exists())
		self.lib('--file',self.file,'--export-and-register-model','/a',out,'--name','../invalid.json',code=8);self.assertTrue(out.exists());self.assertFalse(self.registry.exists())
		self.lib('--file',self.file,'--export-and-register-model','/a',self.settings,'--force',code=4);self.assertFalse(self.settings.exists())
		out.unlink();env={**self.env,'DISPLAY':''};r=subprocess.run([sys.executable,str(ROOT/'json_editor.py'),'--file',str(self.file),'--model-library',str(self.registry),'--export-and-register-model','/items/0',str(out)],env=env,cwd=self.base,capture_output=True,text=True,encoding='utf-8',timeout=15);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(Document.load(out).data,{'id':1})

if __name__=='__main__':unittest.main()
