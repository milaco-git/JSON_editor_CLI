"""GUI regression tests. Requires a desktop display or Xvfb."""
import sys
import traceback
import tempfile
import unittest
import tkinter as tk
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from json_core import Document
from json_gui import Editor,ValueDialog
ROOT=Path(__file__).resolve().parents[1]

class GuiTests(unittest.TestCase):
	def setUp(self):
		self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);settings_patch=patch('json_settings.SETTINGS',Path(self.tmp.name)/'editor.json');settings_patch.start();self.addCleanup(settings_patch.stop);self.root=tk.Tk();self.callback_errors=[];self.root.report_callback_exception=self.record_callback_error
		with patch('json_gui.load_preferences',return_value={}):self.app=Editor(self.root,Document.load(ROOT/'tests/fixtures/settings.json'),expand=True,library_override=str(Path(self.tmp.name)/"models_library.json"))
		self.root.update()
	def record_callback_error(self,exc_type,exc_value,exc_traceback):
		self.callback_errors.append(''.join(traceback.format_exception(exc_type,exc_value,exc_traceback)))
	def tearDown(self):
		try:self.root.destroy()
		finally:self.assertFalse(self.callback_errors,'Tkinter callback errors:\n'+'\n'.join(self.callback_errors))
	def focus_popup(self):
		# Synthetic key events require keyboard focus, especially on Windows.
		w=self.app.popup;self.assertTrue(w.winfo_viewable());w.focus_force();self.root.update();self.assertEqual(self.root.focus_get(),w)
	def interact_modal(self,title,action,interaction):
		# Schedule only once the real modal wait starts, not before a mouse click.
		wait=self.root.wait_window;completed=[]
		def wait_for_dialog(w):
			self.assertEqual(w.title(),title)
			def interact():
				try:
					interaction();completed.append(True)
				except Exception:
					self.record_callback_error(*sys.exc_info())
				finally:
					if w.winfo_exists():w.destroy()
			def timeout():
				self.callback_errors.append('Modal interaction timed out: '+title)
				if w.winfo_exists():w.destroy()
			def ready():
				if not w.winfo_exists():return
				if w.winfo_viewable():interact()
				else:pending[0]=self.root.after(20,ready)
			pending=[self.root.after_idle(ready)];watchdog=self.root.after(5000,timeout)
			try:wait(w)
			finally:
				self.root.after_cancel(pending[0]);self.root.after_cancel(watchdog)
		with patch.object(self.root,'wait_window',side_effect=wait_for_dialog):action()
		self.assertEqual(completed,[True],'Modal interaction did not complete: '+title)

	def test_tree_theme_resize(self):
		self.app.select('/paths/includes');self.assertEqual(self.app.selected(),'/paths/includes');self.assertIn('Type: array',self.app.details.get());self.app.set_theme('dark');self.root.update();self.app.set_theme('light');self.root.update();w=self.app.preview.winfo_width();self.root.geometry('1450x900');self.root.update();self.assertGreater(self.app.preview.winfo_width(),w)
	def test_editors(self):
		for p in ('/build/mode','/build/warnings','/paths/compiler','/paths/includes','/defines','/ports','/extra','/build/verbose','/build/optimization','/build/ratio','/project','/mixed','/mixed/3'):
			doc=self.app.doc;name=p.split('/')[-1];d=ValueDialog(self.app,'Edit',doc.get(p),doc.kind(p),name=name,path=p);self.root.update();self.assertIn(name,d.title());self.assertEqual(d.name.get(),name);self.assertEqual(d.read_value(doc.kind(p)),doc.get(p));d.apply();self.assertIsNotNone(d.result);self.root.update()
	def test_mutation(self):
		self.app.perform(lambda:self.app.doc.add('/ports','-',{'a':[1,False]}));self.assertIn('/ports/3/a/1',self.app.node_ids);self.app.undo();self.assertNotIn('/ports/3',self.app.node_ids);self.app.redo();self.assertIn('/ports/3',self.app.node_ids)
	def test_view_options_and_menu(self):
		for k in ('type','value','model','model_path','modified','preview','lines','syntax','wrap'):self.app.flags[k].set(False)
		self.app.apply_view();self.root.update();self.assertEqual(tuple(self.app.tree['displaycolumns']),('valid','actions'));self.assertNotIn(str(self.app.bottom),self.app.outer.panes());self.app.flags['preview'].set(True);self.app.apply_view();self.root.update();self.assertIn(str(self.app.bottom),self.app.outer.panes());self.app.show_popup(self.app.groups['View'],100,100);self.root.update();self.assertTrue(self.app.popup.winfo_exists());self.focus_popup();self.app.popup.event_generate('<Escape>');self.root.update();self.assertIsNone(self.app.popup)
		self.app.show_popup([('Word Wrap',self.app.apply_view,self.app.flags['wrap'],True)],100,100);self.root.update();self.focus_popup();self.app.popup.event_generate('<Down>');self.app.popup.event_generate('<Return>');self.root.update();self.assertTrue(self.app.flags['wrap'].get());self.assertEqual(self.app.preview['wrap'],'word')
		old=self.app.font_size;self.app.zoom(1);self.assertEqual(self.app.font_size,old+1)
	def test_models(self):
		with tempfile.TemporaryDirectory() as temp:
			p=Path(temp)/'model.json';p.write_text('{"name":"device","nested":[1,true]}');out=Path(temp)/'copy.json'
			with patch('json_gui.filedialog.askopenfilenames',return_value=(str(p),)):self.assertEqual(self.app.load_models(),1)
			self.app.select('/ports')
			with patch.object(self.app,'choose_model',return_value=self.app.library.directory/p.name):self.app.insert_model()
			self.assertEqual(self.app.doc.get('/ports/3/name'),'device');self.app.select('/ports/3');self.app.doc.replace('/ports/3/name','edited');self.assertEqual(self.app.models[self.app.library.directory/p.name]['name'],'device')
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(out)):self.app.export_model()
			self.assertEqual(Document.load(out).data['name'],'edited')

	def click(self,w,x=None,y=None):
		self.root.update();x=w.winfo_width()//2 if x is None else x;y=w.winfo_height()//2 if y is None else y
		w.event_generate('<ButtonPress-1>',x=x,y=y);self.root.update()
		if w.winfo_exists():w.event_generate('<ButtonRelease-1>',x=x,y=y)
		self.root.update()
	def click_menu(self,menu,label):
		self.click(self.app.menu_buttons[menu]);self.assertIsNotNone(self.app.popup);self.click_popup(label)
	def click_popup(self,label):
		for child in self.descendants(self.app.popup):
			if child.winfo_class()=='Label' and str(child.cget('text'))==label:
				self.click(child);return
		self.fail('Menu item missing: '+label)
	def test_mouse_file_actions(self):
		with tempfile.TemporaryDirectory() as tmp:
			p=Path(tmp)/'opened.json';p.write_text('{"name":"test"}');q=Path(tmp)/'saved.json'
			with patch('json_gui.filedialog.askopenfilename',return_value=str(p)):self.click_menu('File','Open…')
			self.assertEqual(self.app.doc.get('/name'),'test');self.app.perform(lambda:self.app.doc.replace('/name','updated'))
			self.click_menu('File','Save');self.assertEqual(Document.load(p).data['name'],'updated')
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(q)):self.click_menu('File','Save As…')
			self.assertEqual(Document.load(q).data['name'],'updated');self.click_menu('File','Close');self.assertFalse(self.app.document_open);self.assertEqual(self.app.tree.get_children(),());self.assertFalse(self.app.menu_enabled('Save'))
			with patch('json_gui.filedialog.askopenfilename',return_value=str(p)):self.click_menu('File','Open…')
			self.assertTrue(self.app.document_open)
			self.click_menu('View','Light theme');self.assertEqual(self.app.theme,'light');self.click_menu('View','Dark theme');self.assertEqual(self.app.theme,'dark')
			old=self.app.flags['type'].get();self.click_menu('View','Show Type Column');self.assertEqual(self.app.flags['type'].get(),not old)
	def test_mouse_node_actions(self):
		self.app.select('/project');self.root.update();tree=self.app.tree;box=tree.bbox(self.app.node_ids['/project'],'actions');self.assertTrue(box)
		self.click(tree,box[0]+box[2]//2,box[1]+box[3]//2);self.assertIsNotNone(self.app.popup)
		with patch.object(self.app,'ask_text',return_value='project_name'):self.click_popup('Rename')
		self.assertIn('/project_name',self.app.node_ids);self.assertNotIn('/project',self.app.node_ids)
		self.app.select('');self.root.update();self.assertFalse(self.app.menu_enabled('Delete'));self.assertFalse(self.app.menu_enabled('Rename'));self.assertTrue(self.app.menu_enabled('Add property'))
	def descendants(self,w):
		return [c for child in w.winfo_children() for c in [child,*self.descendants(child)]]
	def dialog(self,title):
		return next(w for w in self.root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()==title)
	def find_button(self,w,text):
		return next(c for c in self.descendants(w) if c.winfo_class()=='TButton' and c.cget('text')==text)
	def choose_row(self,title,n):
		# Scheduled from the event loop: exercises the actual modal chooser.
		w=self.dialog(title);tree=next(c for c in self.descendants(w) if c.winfo_class()=='Treeview');tree.selection_set(tree.get_children()[n]);self.root.update_idletasks();self.find_button(w,'Use Model').invoke()
	def test_mouse_models_and_about(self):
		with tempfile.TemporaryDirectory() as tmp:
			p=Path(tmp)/'a.json';q=Path(tmp)/'b.json';p.write_text('{"id":1}');q.write_text('{"id":2}')
			self.assertEqual([x[0] for x in self.app.groups['Models']],['Manage Models…'])
			self.click_menu('Models','Manage Models…');w=self.dialog('Manage JSON models')
			with patch('json_gui.filedialog.askopenfilenames',return_value=(str(p),str(q))):self.find_button(w,'Import Models…').invoke()
			self.assertEqual(len(self.app.models),2);self.assertEqual(self.app.model_label.get(),'2 models loaded');self.assertFalse(any(c.winfo_class()=='TButton' and c.cget('text')=='Select Model' for c in self.descendants(w)));w.destroy()
			self.app.select('/ports');self.interact_modal('Insert from model',self.app.insert_model,lambda:self.choose_row('Insert from model',1));self.assertEqual(self.app.doc.get('/ports/3/id'),2)
			self.app.select('/ports');self.interact_modal('Insert from model',self.app.insert_model,lambda:self.choose_row('Insert from model',0));self.assertEqual(self.app.doc.get('/ports/4/id'),1)
			with patch.object(self.app,'confirm_discard',return_value=True):
				self.interact_modal('New document from model',lambda:self.click_menu('File','New from Model…'),lambda:self.choose_row('New document from model',0))
			self.assertEqual(self.app.doc.data,{'id':1});self.assertTrue(self.app.new);self.assertIsNone(self.app.doc.path)
			self.click_menu('About','About JSON_editor_CLI');self.dialog('About JSON_editor_CLI').destroy()
	def test_no_models(self):
		before=self.app.doc.snapshot()
		with patch('json_gui.messagebox.askyesno',return_value=False) as error:self.click_menu('File','New from Model…')
		self.assertIn('Manage Models',error.call_args.args[1]);self.assertEqual(self.app.doc.data,before)
	def test_pointer_dialog_examples(self):
		self.assertTrue(self.app.pointer_examples());self.assertTrue(all(p in self.app.node_ids for p in self.app.pointer_examples()))
		def interact():
			w=self.dialog('Go to JSON Pointer');sample=self.app.pointer_examples()[-1];self.find_button(w,sample).invoke();entry=next(c for c in self.descendants(w) if c.winfo_class()=='TEntry');self.assertEqual(entry.get(),sample);entry.delete(0,'end');entry.insert(0,'/not-found');self.find_button(w,'Go to Property').invoke();self.assertTrue(w.winfo_exists());entry.delete(0,'end');entry.insert(0,'/build/mode');self.find_button(w,'Go to Property').invoke()
		self.interact_modal('Go to JSON Pointer',self.app.jump,interact);self.assertEqual(self.app.selected(),'/build/mode')
	def test_validation_and_toolbar(self):
		labels=[c.cget('text') for c in self.app.toolbar.winfo_children() if c.winfo_class()=='TButton'];self.assertFalse(set(labels)&{'New','Open…','Add','Edit','Delete','Save','Save As…'})
		def check():self.assertTrue(all(self.app.tree.set(i,'valid')=='✓' for i in self.app.node_ids.values()))
		check();self.app.perform(lambda:self.app.doc.add('/ports','-',{'a':[1,False]}));check();self.app.undo();check();self.app.redo();check()
		self.app.select('/ports/3/a/0');self.app.doc.get('/ports/3/a')[0]=float('nan');self.app.update_validation()
		for p in ('','/ports','/ports/3','/ports/3/a','/ports/3/a/0'):self.assertEqual(self.app.tree.set(self.app.node_ids[p],'valid'),'✗')
		self.assertEqual(self.app.tree.set(self.app.node_ids['/ports/3/a/1'],'valid'),'✓')
		self.app.doc.get('/ports/3/a')[0]=1
		with patch('json_gui.messagebox.showinfo') as info:self.app.validate_selected();self.assertTrue(info.called)
		check()

	def test_copy_controls(self):
		import json
		self.app.perform(lambda:self.app.doc.replace('/build/mode','unsaved'))
		self.app.copy_button.invoke();self.assertEqual(json.loads(self.root.clipboard_get())['build']['mode'],'unsaved')
		self.app.flags['preview'].set(False);self.app.apply_view();self.click_menu('Tools','Copy text');self.assertEqual(json.loads(self.root.clipboard_get()),self.app.doc.data)
		self.app.flags['preview'].set(True);self.app.apply_view();self.root.update();self.app.select('/build');self.app.copy_node();self.assertEqual(json.loads(self.root.clipboard_get()),{'build':self.app.doc.get('/build')})
		self.app.select('/ports/0');self.app.copy_node();self.assertEqual(json.loads(self.root.clipboard_get()),self.app.doc.get('/ports/0'))
		self.app.select('');self.app.copy_node();self.assertEqual(json.loads(self.root.clipboard_get()),self.app.doc.data)
		self.app.preview.tag_add('sel','1.0','1.1');self.app.preview.event_generate('<Button-3>',x=15,y=15);self.root.update();self.assertEqual(len(self.app.popup.winfo_children()),1);self.click_popup('Copy text');self.assertEqual(self.root.clipboard_get(),'{')
		with patch.object(self.app,'confirm_discard',return_value=True):self.app.close_document()
		self.assertFalse(self.app.menu_enabled('Copy text'));self.assertEqual(str(self.app.copy_button.cget('state')),'disabled')
	def test_saved_document_archive(self):
		with tempfile.TemporaryDirectory() as temp:
			p=Path(temp)/'test.json';p.write_text('{"a":1}');self.app.load(p);self.app.add_document_model();archive=self.app.library.directory/p.name;self.assertEqual(archive.read_bytes(),p.read_bytes())
			self.app.doc.replace('/a',2)
			with patch('json_gui.messagebox.askyesno',return_value=False):self.app.add_document_model()
			self.assertEqual(Document.load(archive).data,{'a':1});self.assertEqual(Document.load(p).data,{'a':1})
			with patch('json_gui.messagebox.askyesno',return_value=True),patch('json_gui.messagebox.askyesnocancel',return_value=True):self.app.add_document_model()
			self.assertEqual(Document.load(archive).data,{'a':2});self.assertEqual(Document.load(p).data,{'a':2})
			self.app.doc.replace('/a',3);p.write_text('{"a":9}')
			with patch('json_gui.messagebox.showerror') as error:self.app.add_document_model();self.assertTrue(error.called)
			self.assertEqual(Document.load(p).data,{'a':9});self.assertEqual(Document.load(archive).data,{'a':2});p.unlink();self.app.init_library();self.assertEqual(self.app.models[archive],{'a':2})

	def test_model_insertion_marks_direct_container(self):
		p=Path(self.tmp.name)/'inserted.json';p.write_text('{"v":3}');archive=self.app.library.import_file(p);self.app.refresh_models()
		for parent,child in [('/build','/build/inserted'),('/ports','/ports/3'),('','/inserted')]:
			with self.subTest(parent=parent):
				self.app.select(parent)
				with patch.object(self.app,'choose_model',return_value=archive),patch.object(self.app,'ask_text',return_value='inserted'):self.app.insert_model()
				self.root.update();self.assertEqual(self.app.tree.set(self.app.node_ids[parent],'modified'),'✓')
				self.assertEqual(self.app.tree.set(self.app.node_ids[child],'modified'),'');self.assertEqual(self.app.tree.set(self.app.node_ids[child],'model'),'✓')
				if parent:self.assertEqual(self.app.tree.set(self.app.node_ids[''],'modified'),'')
				self.app.undo();self.root.update();self.assertEqual(self.app.tree.set(self.app.node_ids[parent],'modified'),'')
				self.app.redo();self.root.update();self.assertEqual(self.app.tree.set(self.app.node_ids[parent],'modified'),'✓')
				self.app.undo()

	def test_model_columns_and_restore(self):
		p=Path(self.tmp.name)/'original.json';p.write_text('{"name":"New","address":0,"items":[1,true]}');archive=self.app.library.import_file(p);self.app.refresh_models();self.app.select('/ports')
		with patch.object(self.app,'choose_model',return_value=archive):self.app.insert_model()
		path='/ports/3/address';self.app.select(path);self.root.update();i=self.app.node_ids[path];self.assertEqual(self.app.tree.set(i,'model'),'✓');self.assertEqual(self.app.tree.set(i,'model_path'),str(archive));self.assertEqual(self.app.tree.set(i,'modified'),'')
		self.app.perform(lambda:self.app.doc.replace(path,128));self.app.select(path);self.root.update();i=self.app.node_ids[path];self.assertEqual(self.app.tree.set(i,'modified'),'✓');self.assertEqual(self.app.tree.set(i,'valid'),'✓')
		red=[w for w in self.app._modified_cells if w.winfo_ismapped() and w.node==i];self.assertEqual(len(red),1);self.assertEqual(red[0].cget('fg'),'#F44747')
		self.app.copy_model_path();self.assertEqual(self.root.clipboard_get(),str(archive));self.app.show_original();w=self.dialog('Original value — '+path);text=next(c for c in self.descendants(w) if c.winfo_class()=='Text');self.assertEqual(text.get('1.0','end-1c').strip(),'0');w.destroy()
		self.app.restore_original();self.assertEqual(self.app.doc.get(path),0);self.assertFalse(self.app.doc.modified(path));self.app.undo();self.assertTrue(self.app.doc.modified(path));self.app.redo();self.assertFalse(self.app.doc.modified(path))
		self.app.clear_model_reference();self.assertIsNone(self.app.doc.model_path(path));self.app.undo();self.assertEqual(self.app.doc.model_path(path),str(archive));self.app.flags['modified'].set(False);self.app.apply_view();self.root.update();self.assertNotIn('modified',self.app.tree['displaycolumns']);self.assertFalse(any(w.winfo_ismapped() for w in self.app._modified_cells))

	def test_library_paths_and_import_path(self):
		p=Path(self.tmp.name)/'from source.json';p.write_text('{"value":42}');self.app.library.import_file(p);self.app.refresh_models();w=self.app.manage_models();self.root.update()
		entries=[c.get() for c in self.descendants(w) if c.winfo_class()=='TEntry'];self.assertIn(str(self.app.library.directory),entries);self.assertIn(str(self.app.library.registry),entries)
		tree=next(c for c in self.descendants(w) if c.winfo_class()=='Treeview');self.assertEqual(tree.set(tree.get_children()[0],'import_path'),str(p.resolve()));w.destroy()

	def test_theme_persistence_and_override(self):
		from json_settings import load_settings
		self.app.set_theme('light');self.assertEqual(load_settings()['appearance']['theme'],'light');self.root.update()
		with patch('json_gui.load_preferences',return_value={'theme':'dark'}):
			w=tk.Toplevel(self.root);other=Editor(w,Document({}),library_override=str(self.app.library.registry));self.root.update();self.assertEqual(other.theme,'light');w.destroy()
			w=tk.Toplevel(self.root);other=Editor(w,Document({}),theme='dark',library_override=str(self.app.library.registry));self.root.update();self.assertEqual(other.theme,'dark');self.assertEqual(load_settings()['appearance']['theme'],'light');w.destroy()

	def test_session_lifetime_and_small_menu(self):
		p=Path(self.tmp.name)/'saved.json';self.app.perform(lambda:self.app.doc.replace('/build/mode','updated'));self.assertTrue(self.app.doc.modified('/build/mode'));self.assertTrue(self.app.write(p));self.assertFalse(self.app.doc.dirty);self.assertTrue(self.app.doc.modified('/build/mode'))
		self.app.reload();self.assertFalse(self.app.doc.modified('/build/mode'));self.assertIsNone(self.app.doc.model_path('/build/mode'));self.root.geometry('800x500');self.root.update();self.app.select('/build/mode');self.app.show_popup(self.app.node_menu(),100,100);self.root.update();self.assertLessEqual(self.app.popup.winfo_height(),self.root.winfo_height());self.app.close_popup()


	def test_settings_theme_apply_cancel_defaults(self):
		from json_settings import load_settings
		current=self.app.library.registry
		self.app.edit_settings();w=self.dialog('JSON_editor_CLI Settings');combo=next(c for c in self.descendants(w) if c.winfo_class()=='TCombobox');self.assertEqual(combo.get(),'Dark');combo.set('Light');self.find_button(w,'Cancel').invoke();self.assertEqual(self.app.theme,'dark');self.assertEqual(load_settings()['appearance']['theme'],'dark')
		self.app.edit_settings();w=self.dialog('JSON_editor_CLI Settings');combo=next(c for c in self.descendants(w) if c.winfo_class()=='TCombobox');combo.set('Light');self.find_button(w,'Apply').invoke();self.assertEqual(self.app.theme,'light');self.assertEqual(self.app.theme_var.get(),'light');self.assertEqual(load_settings()['appearance']['theme'],'light');self.assertEqual(self.app.library.registry,current)
		self.app.edit_settings();w=self.dialog('JSON_editor_CLI Settings');combo=next(c for c in self.descendants(w) if c.winfo_class()=='TCombobox');self.assertEqual(combo.get(),'Light');self.find_button(w,'Restore Defaults').invoke();self.assertEqual(combo.get(),'Dark');self.find_button(w,'Apply').invoke();self.assertEqual(self.app.theme,'dark');self.assertEqual(load_settings()['appearance']['theme'],'dark')

	def test_export_and_register_selection(self):
		self.app.select('/build');self.app.doc.replace('/build/mode','changed');before=self.app.doc.snapshot();dirty=self.app.doc.dirty;history=len(self.app.doc.undo_stack)
		with tempfile.TemporaryDirectory() as temp:
			out=Path(temp)/'selected.json';label='Save Selected as Model and Add to Library…';self.assertIn(label,[x[0] for x in self.app.node_menu() if x]);self.assertTrue(self.app.menu_enabled(label))
			with patch('json_gui.filedialog.asksaveasfilename',return_value=''):self.app.export_and_register_model()
			self.assertFalse(out.exists());self.assertFalse(self.app.library.entries)
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(out)):
				self.app.show_popup(self.app.node_menu(),100,100);self.root.update();self.click_popup(label)
			archived=self.app.library.directory/out.name;self.assertEqual(Document.load(out).data,before['build']);self.assertEqual(out.read_bytes(),archived.read_bytes());self.assertIn(archived,self.app.models);self.assertEqual(self.app.doc.snapshot(),before);self.assertEqual(self.app.doc.dirty,dirty);self.assertEqual(len(self.app.doc.undo_stack),history);self.assertTrue(self.app.doc.modified('/build/mode'))
			self.app.readonly=True;self.assertFalse(self.app.menu_enabled(label))

	def test_export_registration_conflicts_and_errors(self):
		self.app.select('/build');library=self.app.library
		with tempfile.TemporaryDirectory() as temp:
			out=Path(temp)/'selected.json';archive=library.directory/out.name
			library.import_bytes(b'{"old":true}',out.name);self.app.refresh_models();old=archive.read_bytes();registry=library.registry.read_bytes()
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(out)),patch('json_gui.messagebox.askyesnocancel',return_value=None):self.app.export_and_register_model()
			self.assertTrue(out.exists());self.assertEqual(archive.read_bytes(),old);self.assertEqual(library.registry.read_bytes(),registry)
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(out)),patch('json_gui.messagebox.askyesnocancel',return_value=False),patch('tkinter.simpledialog.askstring',return_value='renamed.json'):self.app.export_and_register_model()
			self.assertIn(library.directory/'renamed.json',self.app.models);self.assertEqual(archive.read_bytes(),old)
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(out)),patch('json_gui.messagebox.askyesnocancel',return_value=True):self.app.export_and_register_model()
			self.assertEqual(archive.read_bytes(),out.read_bytes());registry=library.registry.read_bytes()
			self.app.settings['model_library']['auto_save']=False;new=Path(temp)/'declined.json'
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(new)),patch('json_gui.messagebox.askyesno',return_value=False):self.app.export_and_register_model()
			self.assertTrue(new.exists());self.assertFalse((library.directory/new.name).exists());self.assertEqual(library.registry.read_bytes(),registry)
			self.app.settings['model_library']['auto_save']=True
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(new)),patch.object(library,'import_bytes',side_effect=OSError('simulated archive failure')),patch('json_gui.messagebox.showerror') as error:self.app.export_and_register_model()
			self.assertTrue(new.exists());self.assertIn('Model exported',error.call_args.args[1]);self.assertEqual(library.registry.read_bytes(),registry)
			with patch('json_gui.filedialog.asksaveasfilename',return_value=str(Path(temp)/'missing'/'failed.json')),patch('json_gui.messagebox.showerror') as error:self.app.export_and_register_model()
			self.assertEqual(error.call_args.args[0],'Export failed');self.assertEqual(library.registry.read_bytes(),registry)
			self.app.library=None
			with patch('json_gui.filedialog.asksaveasfilename') as dialog,patch('json_gui.messagebox.showerror') as error:self.app.export_and_register_model()
			self.assertFalse(dialog.called);self.assertEqual(error.call_args.args[0],'Model Library unavailable');self.app.library=library

if __name__=='__main__':unittest.main()
