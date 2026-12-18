"""Tkinter desktop front end for the generic JSON editor."""
import json
import re
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont
from json_core import VERSION, Document, TYPES, native_type, default_value, strict_load, encode, pointer, parts, atomic_write, node_text, duplicate_node
from json_model_library import ModelLibrary
from json_settings import load_settings, save_settings, registry_path, DEFAULTS
import copy

# VS Code-inspired Light/Dark palettes. Native OS title bars and file dialogs are not themed.
PALETTES = {
	'light': dict(bg='#ffffff', panel='#fafafd', text='#202020', muted='#616161', header='#f3f3f3', select='#dbe7f3', selected='#202020', border='#e4e5e6', accent='#0069cc', entry='#ffffff', preview='#ffffff', menu='#fafafd', key='#0451a5', string='#a31515', number='#098658', literal='#0000ff', punct='#333333'),
	'dark': dict(bg='#121314', panel='#191a1b', text='#cccccc', muted='#969696', header='#202122', select='#373d43', selected='#ffffff', border='#303133', accent='#297aa0', entry='#202122', preview='#121314', menu='#202122', key='#9cdcfe', string='#ce9178', number='#b5cea8', literal='#569cd6', punct='#d4d4d4')}

PREFS = Path(os.environ.get('APPDATA') or os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'standalone-json-editor'/'preferences.json'


def load_preferences():
	try:
		v=strict_load(PREFS.read_text(encoding='utf-8'))
		return v if isinstance(v,dict) else {}
	except (OSError,ValueError): return {}


def save_preferences(value):
	try:
		PREFS.parent.mkdir(parents=True,exist_ok=True)
		atomic_write(PREFS,encode(value))
	except (OSError,ValueError): pass


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\b(?:true|false|null)\b|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?|[{}\[\],:]')


def highlight(widget,palette,text,enabled=True):
	for k in ('key','string','number','literal','punct'):
		widget.tag_remove(k,'1.0','end');widget.tag_configure(k,foreground=palette[k])
	if not enabled:return
	for match in TOKEN.finditer(text):
		t=match.group();kind=('key' if re.match(r'\s*:',text[match.end():]) else 'string') if t.startswith('"') else 'literal' if t in ('true','false','null') else 'punct' if t in '{}[],:' else 'number'
		widget.tag_add(kind,f'1.0+{match.start()}c',f'1.0+{match.end()}c')


class Tooltip:
	def __init__(self, widget, text):
		self.w, self.text, self.job, self.tip = widget,text,None,None
		widget.bind('<Enter>',self.enter,add='+'); widget.bind('<Leave>',self.leave,add='+'); widget.bind('<ButtonPress>',self.leave,add='+');widget.bind('<Destroy>',self.leave,add='+')
	def enter(self,event=None):
		self.leave(); self.job = self.w.after(500,self.show)
	def show(self):
		self.job = None
		if not self.w.winfo_exists(): return
		self.tip = tk.Toplevel(self.w); self.tip.overrideredirect(True)
		p=getattr(self.w._root(),'json_palette',PALETTES['dark']);tk.Label(self.tip,text=self.text,bg=p['menu'],fg=p['text'],padx=8,pady=5,wraplength=360,justify='left',highlightbackground=p['border'],highlightthickness=1).pack();self.tip.update_idletasks();x=min(self.w.winfo_rootx()+8,self.w.winfo_screenwidth()-self.tip.winfo_reqwidth());y=min(self.w.winfo_rooty()+self.w.winfo_height()+5,self.w.winfo_screenheight()-self.tip.winfo_reqheight());self.tip.geometry(f'+{max(0,x)}+{max(0,y)}')
	def leave(self,event=None):
		if self.job is not None:
			try:self.w.after_cancel(self.job)
			except tk.TclError:pass
			self.job=None
		if self.tip is not None:
			try:self.tip.destroy()
			except tk.TclError:pass
			self.tip=None


def icon_for(label):
	text=label.lower().lstrip('＋↶↷ ')
	for prefix,name in [('new from model','model'),('add to model','model'),('import','open'),('export','save_as'),('editor settings','settings'),('new document from','model'),('new','new'),('add','new'),('open','open'),('close','close'),('exit','exit'),('save as','save_as'),('save selected','model'),('save','save'),('edit','edit'),('rename','edit'),('delete','delete'),('undo','undo'),('redo','redo'),('duplicate','duplicate'),('copy','duplicate'),('restore','undo'),('clear model','close'),('format','code'),('unregister','close'),('use model','model'),('move up','up'),('move down','down'),('expand','down'),('collapse','up'),('validate','validate'),('browse','open'),('reload','reload'),('load','open'),('insert','model'),('replace','replace'),('manage','settings'),('unload','close'),('select model','model'),('go to','search'),('find','search'),('light','sun'),('dark','moon'),('zoom in','zoom_in'),('zoom out','zoom_out'),('reset','reload'),('show','view'),('syntax','code'),('word wrap','wrap'),('about','info'),('clear','delete'),('apply','validate'),('cancel','close')]:
		if text.startswith(prefix):return name
	return None


def button(parent,text,command,help_text=None,**kwargs):
	icons=getattr(parent._root(),'json_icons',{}); im=icons.get(icon_for(text))
	if im is not None:kwargs.update(image=im,compound='left')
	kwargs.setdefault('width',0)
	w=ttk.Button(parent,text=text.lstrip('＋↶↷ '),command=command,**kwargs)
	if help_text: Tooltip(w,help_text)
	return w


class ValueDialog(tk.Toplevel):
	"""Edit a native JSON value. Always show the property name and pointer."""
	def __init__(self, app, title, value, kind=None, name=None, name_edit=False, allowed=None, path=''):
		super().__init__(app.root)
		self.app=app;self.result=None;self.geometry('820x540');self.minsize(480,300);self.transient(app.root);self.configure(bg=app.p['bg'])
		self.columnconfigure(1,weight=1);self.rowconfigure(4,weight=1)
		self.name=tk.StringVar(value=name if name is not None else '(root)');self.title(f'{title} — {self.name.get()}');self.kind=tk.StringVar(value=kind or native_type(value));self.last_kind=self.kind.get();self.initial=value;self.scalar=tk.StringVar();self.editor=None
		self.name.trace_add('write',lambda *_:self.title(f'{title} — {self.name.get()}'))
		ttk.Label(self,text='Property name').grid(row=0,column=0,sticky='w',padx=6,pady=4)
		entry=ttk.Entry(self,textvariable=self.name,state='normal' if name_edit else 'readonly');entry.grid(row=0,column=1,sticky='ew',padx=6,pady=4);Tooltip(entry,'Name of the JSON property or array index.')
		ttk.Label(self,text='JSON Pointer').grid(row=1,column=0,sticky='w',padx=6,pady=4)
		pe=ttk.Entry(self,state='normal');pe.insert(0,path or '(root)');pe.configure(state='readonly');pe.grid(row=1,column=1,sticky='ew',padx=6,pady=4);Tooltip(pe,'Location of the selected node or its parent in the JSON document.')
		ttk.Label(self,text='Type').grid(row=2,column=0,sticky='w',padx=6,pady=4)
		combo=ttk.Combobox(self,textvariable=self.kind,values=allowed or TYPES,state='readonly');combo.grid(row=2,column=1,sticky='ew',padx=6,pady=4);combo.bind('<<ComboboxSelected>>',self.change_type);Tooltip(combo,'Choose a standard JSON value type. Changing type resets incompatible values.')
		ttk.Label(self,text='Value').grid(row=3,column=0,columnspan=2,sticky='w',padx=6,pady=2)
		self.area=ttk.Frame(self);self.area.grid(row=4,column=0,columnspan=2,sticky='nsew',padx=6,pady=3);self.area.columnconfigure(0,weight=1)
		bar=ttk.Frame(self);bar.grid(row=5,column=0,columnspan=2,sticky='ew',padx=6,pady=6)
		button(bar,'Cancel',self.destroy,'Discard changes.').pack(side='right',padx=3);button(bar,'Apply',self.apply,'Validate and apply the new value.',style='Primary.TButton').pack(side='right',padx=3)
		self.render(value);self.bind('<Escape>',lambda e:self.destroy());self.grab_set()
	def change_type(self,event=None):
		kind=self.kind.get()
		if kind==self.last_kind:return
		try:v=self.read_value(self.last_kind)
		except Exception:v=self.initial
		if native_type(v)!=kind:v=default_value(kind)
		self.last_kind=kind;self.render(v)
	def render(self,value):
		for w in self.area.winfo_children():w.destroy()
		self.editor=None;kind=self.kind.get();self.area.rowconfigure(0,weight=int(kind in ('object','array','string')))
		if kind=='boolean':
			self.scalar.set('true' if value else 'false');self.editor=ttk.Combobox(self.area,textvariable=self.scalar,values=('true','false'),state='readonly');self.editor.grid(row=0,column=0,sticky='ew');Tooltip(self.editor,'Select true or false.')
		elif kind in ('int','float'):
			self.scalar.set(str(value));self.editor=ttk.Entry(self.area,textvariable=self.scalar);self.editor.grid(row=0,column=0,sticky='ew');Tooltip(self.editor,'Enter a valid JSON number.')
		elif kind=='null':ttk.Label(self.area,text='null').grid(row=0,column=0,sticky='nw')
		else:
			self.editor=tk.Text(self.area,wrap='none',undo=True,font=self.app.mono,bg=self.app.p['entry'],fg=self.app.p['text'],insertbackground=self.app.p['text'],selectbackground=self.app.p['select'],relief='flat',highlightthickness=1,highlightbackground=self.app.p['border'],highlightcolor=self.app.p['accent'],padx=5,pady=5)
			self.editor.grid(row=0,column=0,sticky='nsew');self.editor.insert('1.0',value if kind=='string' else encode(value).rstrip('\n'))
			sy=ttk.Scrollbar(self.area,command=self.editor.yview);sy.grid(row=0,column=1,sticky='ns');sx=ttk.Scrollbar(self.area,orient='horizontal',command=self.editor.xview);sx.grid(row=1,column=0,sticky='ew');self.editor.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
			if kind!='string':
				highlight(self.editor,self.app.p,self.editor.get('1.0','end-1c'),self.app.flags['syntax'].get());self.editor.bind('<KeyRelease>',lambda e:highlight(self.editor,self.app.p,self.editor.get('1.0','end-1c'),self.app.flags['syntax'].get()))
			Tooltip(self.editor,'Edit text directly.' if kind=='string' else 'Edit valid JSON, including nested objects and mixed arrays.')
	def read_value(self,kind):
		if kind=='null':return None
		if kind=='boolean':return self.scalar.get()=='true'
		if kind in ('int','float'):
			v=strict_load(self.scalar.get())
			if kind=='int' and type(v) is not int:raise ValueError('Enter an integer.')
			if kind=='float' and type(v) not in (int,float):raise ValueError('Enter a number.')
			if kind=='float':v=float(v);encode(v)
			return v
		text=self.editor.get('1.0','end-1c')
		if kind=='string':return text
		v=strict_load(text)
		if native_type(v)!=kind:raise ValueError(f'Expected {kind}.')
		return v
	def apply(self):
		try:
			self.result=(self.name.get(),self.read_value(self.kind.get()));self.destroy()
		except Exception as exc:messagebox.showerror('Invalid value',str(exc),parent=self)


class Editor:
	def __init__(self,root,doc,readonly=False,theme=None,expand=False,selected=None,new=False,library_override=None,no_library=False):
		self.root=root;self.doc=doc;self.document_open=True;self.readonly=readonly;self.new=new;self.prefs=load_preferences();
		try:initial_theme=load_settings()['appearance']['theme']
		except (OSError,ValueError,TypeError,KeyError):initial_theme=DEFAULTS['appearance']['theme']
		self.theme=theme or initial_theme;self.theme=self.theme if self.theme in PALETTES else 'dark';self.p=PALETTES[self.theme];self.status=tk.StringVar(value='Ready');self.search=tk.StringVar();self.path_label=tk.StringVar();self.details=tk.StringVar();self.node_ids={};self.paths={};self.counter=0
		root.geometry(self.prefs.get('geometry','1180x800') if re.fullmatch(r'\d+x\d+(?:[+-]\d+[+-]\d+)?',str(self.prefs.get('geometry',''))) else f'{min(1440,max(720,root.winfo_screenwidth()-80))}x{min(850,max(500,root.winfo_screenheight()-100))}');root.minsize(720,500);root.protocol('WM_DELETE_WINDOW',self.close);self.mono=tkfont.Font(root=root,family='Consolas',size=10) if root.tk.call('tk','windowingsystem')=='win32' else tkfont.nametofont('TkFixedFont',root=root)
		root.json_icons={p.stem:tk.PhotoImage(master=root,file=str(p)) for p in (Path(__file__).parent/'icons').glob('*.png')}
		self.font_size=10
		try:self.font_size=max(8,min(22,int(self.prefs.get('font_size',10))))
		except (ValueError,TypeError):pass
		self.mono.configure(size=self.font_size);self.style=ttk.Style(root);self.style.theme_use('clam');self.menu_specs=[];self.popup=None;self.models={};self.validation={};self.model_label=tk.StringVar(value="0 models loaded");self.theme_var=tk.StringVar(value=self.theme);self.flags={k:tk.BooleanVar(value=self.prefs.get(k,default)) for k,default in [('type',True),('value',True),('model',True),('model_path',True),('modified',True),('valid',True),('preview',True),('lines',True),('syntax',True),('wrap',False)]};self.library_override=library_override;self.no_library=no_library;self.library=None;self.library_error=None;self.make_menu()
		self.toolbar=ttk.Frame(root,style='Header.TFrame');self.toolbar.pack(fill='x',padx=0,pady=0)
		for text,func,tip in [('↶ Undo',self.undo,'Undo the last document change.'),('↷ Redo',self.redo,'Redo the last undone change.'),('Validate Document',self.validate,'Validate all JSON properties.')]:
			button(self.toolbar,text,func,tip).pack(side='left',padx=2,pady=4)
		self.outer=ttk.Panedwindow(root,orient='vertical');self.outer.pack(fill='both',expand=True,padx=4,pady=4)
		self.top=ttk.Panedwindow(self.outer,orient='horizontal');self.outer.add(self.top,weight=3)
		left=ttk.Frame(self.top);right=ttk.Frame(self.top);self.top.add(left,weight=3);self.top.add(right,weight=2)
		left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1);right.columnconfigure(0,weight=1);right.rowconfigure(3,weight=1)
		ttk.Label(left,text='JSON STRUCTURE',style='Header.TLabel').grid(row=0,column=0,columnspan=2,sticky='ew')
		searchbar=ttk.Frame(left);searchbar.grid(row=1,column=0,columnspan=2,sticky='ew',pady=3);searchbar.columnconfigure(0,weight=1)
		e=ttk.Entry(searchbar,textvariable=self.search);Tooltip(e,'Search property names, JSON Pointers, types and values.');e.grid(row=0,column=0,sticky='ew');e.bind('<Return>',lambda e:self.find())
		button(searchbar,'Find next',self.find,'Find the next matching property, path or value.').grid(row=0,column=1,padx=2);button(searchbar,'Expand',lambda:self.expand(True),'Expand all nodes.').grid(row=0,column=2,padx=2);button(searchbar,'Collapse',lambda:self.expand(False),'Collapse all child nodes.').grid(row=0,column=3,padx=2)
		self.tree=ttk.Treeview(left,columns=('type','value','model','model_path','modified','valid','actions'),show='tree headings',selectmode='browse');self.tree.heading('#0',text='Property / index');self.tree.heading('type',text='Type');self.tree.heading('value',text='Value');self.tree.heading('valid',text='Valid');self.tree.column('valid',width=52,minwidth=46,stretch=False,anchor='center');self.tree.heading('actions',text='Actions');self.tree.column('actions',width=64,minwidth=52,stretch=False,anchor='center');self.tree.column('#0',width=190,minwidth=110,stretch=True);self.tree.column('type',width=76,minwidth=65,stretch=False);self.tree.column('value',width=145,minwidth=80,stretch=True);
		for k,label,width in [('model','Model',60),('model_path','Model Path',220),('modified','Modified',82)]:
			self.tree.heading(k,text=label);self.tree.column(k,width=width,minwidth=width if k!='model_path' else 100,stretch=k=='model_path',anchor='w' if k=='model_path' else 'center')
		self.tree.grid(row=2,column=0,sticky='nsew');sy=ttk.Scrollbar(left,command=self.tree.yview);sy.grid(row=2,column=1,sticky='ns');sx=ttk.Scrollbar(left,orient='horizontal',command=self.tree.xview);sx.grid(row=3,column=0,sticky='ew');self._modified_cells=[];self._modified_job=None;self.tree.configure(yscrollcommand=lambda a,b:(sy.set(a,b),self.schedule_modified_cells()),xscrollcommand=lambda a,b:(sx.set(a,b),self.schedule_modified_cells()))
		for event in ('<Configure>','<<TreeviewOpen>>','<<TreeviewClose>>','<ButtonRelease-1>','<KeyRelease>'):
			self.tree.bind(event,lambda e:self.schedule_modified_cells(),add='+')
		self.tree.bind('<Destroy>',self.cancel_modified_cells,add='+');self.tree.bind('<<TreeviewSelect>>',self.selection);self.tree.bind('<Double-1>',self.tree_double);self.tree.bind('<Button-1>',self.tree_click);self.tree.bind('<Button-3>',self.context);self.tree.bind('<Shift-F10>',self.keyboard_context);Tooltip(self.tree,'Select a JSON node. Model: imported this session. Modified: red check for a manual change from its original value. Valid: ✓ valid, ✗ invalid. Click Actions (…) or right-click for commands.')
		ttk.Label(right,text='PROPERTY EDITOR',style='Header.TLabel').grid(row=0,column=0,sticky='ew');detail=ttk.Label(right,textvariable=self.details,justify='left',wraplength=400);detail.grid(row=1,column=0,sticky='ew',padx=7,pady=8);right.bind('<Configure>',lambda e:detail.configure(wraplength=max(100,e.width-16)))

		self.value_view=self.textpane(right,3)
		bottom=self.bottom=ttk.Frame(self.outer);bottom.columnconfigure(0,weight=1);bottom.rowconfigure(1,weight=1);self.outer.add(bottom,weight=2)
		header=ttk.Frame(bottom,style='Header.TFrame');header.grid(row=0,column=0,sticky='ew');ttk.Label(header,text='JSON PREVIEW  •  read-only',style='Header.TLabel').pack(side='left');self.copy_button=button(header,'Copy',self.copy_document,'Copy the entire formatted JSON document to the clipboard.');self.copy_button.pack(side='right',padx=3,pady=2);self.preview=self.textpane(bottom,1);self.preview.bind('<Button-3>',self.preview_context);self.preview.bind('<Control-c>',lambda e:(self.copy_preview(), 'break')[1])
		status=ttk.Frame(root,style='Header.TFrame');status.pack(side='bottom',fill='x',before=self.outer);ttk.Label(status,textvariable=self.status,style='Header.TLabel').pack(side='left',padx=5);ttk.Label(status,textvariable=self.path_label,style='Header.TLabel').pack(side='right',padx=5);model_status=ttk.Label(status,textvariable=self.model_label,style='Header.TLabel');model_status.pack(side='right',padx=5);Tooltip(model_status,'Number of loaded models. Click to manage the model library.');model_status.bind('<Button-1>',lambda e:self.manage_models())
		for key,func in [('<Control-n>',self.new_doc),('<Control-o>',self.open),('<Control-s>',self.save),('<Control-Shift-S>',self.save_as),('<Control-w>',self.close_document),('<Control-z>',self.undo),('<Control-y>',self.redo)]:root.bind(key,lambda e,f=func:f())
		self.init_library();self.apply_theme();self.refresh(selected or '',all_open=expand);self.apply_view()
		root.after_idle(lambda:self.set_initial_sashes())
	def set_initial_sashes(self):
		try:self.top.sashpos(0,int(self.root.winfo_width()*.76));self.outer.sashpos(0,int(self.root.winfo_height()*.57))
		except tk.TclError:pass
	def textpane(self,parent,row):
		f=ttk.Frame(parent);f.grid(row=row,column=0,sticky='nsew',padx=3,pady=3);f.columnconfigure(1,weight=1);f.rowconfigure(0,weight=1)
		g=tk.Canvas(f,width=46,highlightthickness=0,bd=0);g.grid(row=0,column=0,sticky='ns')
		t=tk.Text(f,wrap='none',font=self.mono,relief='flat',highlightthickness=0,bd=0,padx=6,pady=5,state='disabled');t.grid(row=0,column=1,sticky='nsew');t.gutter=g
		sy=ttk.Scrollbar(f,command=t.yview);sy.grid(row=0,column=2,sticky='ns');sx=ttk.Scrollbar(f,orient='horizontal',command=t.xview);sx.grid(row=1,column=1,sticky='ew')
		t.configure(yscrollcommand=lambda a,b:(sy.set(a,b),self.draw_lines(t)),xscrollcommand=sx.set);t.bind('<Configure>',lambda e:self.draw_lines(t));return t
	def draw_lines(self,t):
		g=t.gutter;g.delete('all')
		if not self.flags['lines'].get():return
		i=t.index('@0,0')
		while True:
			d=t.dlineinfo(i)
			if d is None:break
			if int(i.split('.')[1])==0:g.create_text(40,d[1]+d[3]/2,anchor='e',text=i.split('.')[0],font=self.mono,fill=self.p['muted'])
			n=t.index(i+' +1 display lines')
			if n==i or t.compare(n,'>=','end'):break
			i=n
	def apply_view(self):
		self.tree.configure(displaycolumns=tuple(k for k in ('type','value','model','model_path','modified','valid') if self.flags[k].get())+('actions',))
		if self.flags['preview'].get() and str(self.bottom) not in self.outer.panes():self.outer.add(self.bottom,weight=2)
		elif not self.flags['preview'].get() and str(self.bottom) in self.outer.panes():self.outer.forget(self.bottom)
		for t in (self.value_view,self.preview):
			t.configure(wrap='word' if self.flags['wrap'].get() else 'none')
			if self.flags['lines'].get():t.gutter.grid()
			else:t.gutter.grid_remove()
			highlight(t,self.p,t.get('1.0','end-1c'),self.flags['syntax'].get());self.draw_lines(t)
		self.schedule_modified_cells()
	def apply_theme(self):
		p=self.p=PALETTES[self.theme];self.root.json_palette=p;self.root.configure(bg=p['bg']);self.theme_var.set(self.theme)
		family='Segoe UI' if self.root.tk.call('tk','windowingsystem')=='win32' else tkfont.nametofont('TkDefaultFont',root=self.root).actual('family')
		self.style.configure('.',background=p['bg'],foreground=p['text'],font=(family,self.font_size),bordercolor=p['border'],lightcolor=p['border'],darkcolor=p['border'],troughcolor=p['panel'],arrowcolor=p['text'],focuscolor=p['accent'])
		self.style.configure('TFrame',background=p['bg']);self.style.configure('Header.TFrame',background=p['header']);self.style.configure('Header.TLabel',background=p['header'],foreground=p['text'],padding=5)
		self.style.configure('Menu.TButton',padding=(9,4),background=p['header'],borderwidth=0,relief='flat');self.style.configure('TButton',padding=(7,4),background=p['header'],foreground=p['text'],borderwidth=1);self.style.map('TButton',background=[('active',p['select'])],foreground=[('disabled',p['muted'])]);self.style.configure('Primary.TButton',background=p['accent'],foreground='#ffffff');self.style.map('Primary.TButton',background=[('active',p['accent'])],foreground=[('active','#ffffff')])
		for kind in ('TEntry','TCombobox'):
			self.style.configure(kind,fieldbackground=p['entry'],foreground=p['text'],insertcolor=p['text'],selectbackground=p['select'],selectforeground=p['selected']);self.style.map(kind,fieldbackground=[('readonly',p['entry'])],foreground=[('readonly',p['text'])],bordercolor=[('focus',p['accent'])])
		self.style.configure('Treeview',background=p['panel'],fieldbackground=p['panel'],foreground=p['text'],rowheight=max(24,int(self.font_size*2.4)));self.style.configure('Treeview.Heading',background=p['header'],foreground=p['text']);self.style.map('Treeview',background=[('selected',p['select'])],foreground=[('selected',p['selected'])]);self.style.configure('TPanedwindow',background=p['border']);self.style.configure('TScrollbar',background='#4b4d4f' if self.theme=='dark' else '#c2c3c4',troughcolor=p['panel'],bordercolor=p['border'],lightcolor=p['border'],darkcolor=p['border'],arrowcolor=p['muted'],gripcount=0,arrowsize=12);self.style.map('TScrollbar',background=[('active','#66686a' if self.theme=='dark' else '#a7a9ab')]);self.root.option_add('*TCombobox*Listbox.background',p['entry']);self.root.option_add('*TCombobox*Listbox.foreground',p['text']);self.root.option_add('*TCombobox*Listbox.selectBackground',p['select']);self.root.option_add('*TCombobox*Listbox.selectForeground',p['selected'])
		for t in (self.value_view,self.preview):
			t.configure(bg=p['preview'],fg=p['text'],insertbackground=p['text'],selectbackground=p['select'],selectforeground=p['selected']);t.gutter.configure(bg=p['preview']);highlight(t,p,t.get('1.0','end-1c'),self.flags['syntax'].get());self.draw_lines(t)
		for m in self.menu_specs:m.configure(bg=p['menu'],fg=p['text'],activebackground=p['select'],activeforeground=p['selected'],selectcolor=p['accent'])
	def make_menu(self):
		# In-client overlays avoid focus/grab conflicts with separate popup windows.
		bar=ttk.Frame(self.root,style='Header.TFrame');bar.pack(fill='x')
		groups=[('File',[('New…',self.new_doc),('New from Model…',self.new_from_model),('Open…',self.open),('Close',self.close_document),None,('Save',self.save),('Save As…',self.save_as),None,('Add to Model Library…',self.add_document_model),('Reload',self.reload),None,('Exit',self.close)]),('Edit',[('Undo',self.undo),('Redo',self.redo),None,('Copy JSON Pointer',self.copy_pointer)]),('View',[('Expand all',lambda:self.expand(True)),('Collapse all',lambda:self.expand(False)),None,*[(label,self.apply_view,self.flags[key],True) for key,label in [('type','Show Type Column'),('value','Show Value Column'),('model','Show Model Column'),('model_path','Show Model Path Column'),('modified','Show Modified Column'),('valid','Show Valid Column'),('preview','Show JSON Preview'),('lines','Show Line Numbers'),('syntax','Syntax Highlighting'),('wrap','Word Wrap')]],None,('Light theme',lambda:self.set_theme('light'),self.theme_var,'light'),('Dark theme',lambda:self.set_theme('dark'),self.theme_var,'dark'),None,('Zoom In',lambda:self.zoom(1)),('Zoom Out',lambda:self.zoom(-1)),('Reset Zoom',lambda:self.zoom(0))]),('Models',[('Manage Models…',self.manage_models)]),('Tools',[('Validate Document',self.validate),('Validate Selected Property',self.validate_selected),('Format JSON',self.format_document),('Copy text',self.copy_document),('Go to JSON Pointer…',self.jump)]),('Settings',[('Editor Settings…',self.edit_settings)]),('About',[('About JSON_editor_CLI',self.about)])]
		self.groups=dict(groups);self.menu_buttons={}
		for name,items in groups:
			b=ttk.Button(bar,text=name,width=0,style='Menu.TButton');b.configure(command=lambda w=b,it=items:self.show_popup(it,w.winfo_rootx(),w.winfo_rooty()+w.winfo_height()));b.pack(side='left');self.menu_buttons[name]=b;Tooltip(b,f'Open the {name.lower()} menu.')
		self.root.bind('<ButtonPress-1>',self.dismiss_outside,add='+');self.root.bind('<ButtonPress-3>',self.dismiss_outside,add='+');self.root.bind('<Escape>',lambda e:self.close_popup(),add='+')
	def close_popup(self,restore_focus=True):
		w=self.popup;self.popup=None
		if w is not None and w.winfo_exists():
			w.destroy()
			if restore_focus and hasattr(self,'tree'):self.tree.focus_set()
	def dismiss_outside(self,event):
		if self.popup is not None and not str(event.widget).startswith(str(self.popup)+'.') and event.widget!=self.popup:self.close_popup(False)
	def menu_enabled(self,label):
		file_actions=('Close','Save','Save As…','Reload','Validate Document','Validate Selected Property','Go to JSON Pointer…','Copy JSON Pointer','Copy text','Format JSON','Add to Model Library…','Save Selected as Model…','Save Selected as Model and Add to Library…','Show Original Value…','Show Model Information…','Copy Model Path','Show Model in File Explorer')
		edits=('Add child','Add property','Add array item','Edit value / type','Rename','Duplicate','Delete','Move up','Move down','Undo','Redo','Insert from Model…','Replace from Model…','Restore Original Value','Clear Model Reference')
		if label in file_actions+edits and not self.document_open:return False
		if self.readonly and label in edits+('Save','Save As…','New…','New from Model…','Save Selected as Model…','Save Selected as Model and Add to Library…'):return False
		if label in ('Show Model Information…','Copy Model Path','Show Model in File Explorer','Clear Model Reference'):
			return bool(self.doc.model_path(self.selected()))
		if label=='Restore Original Value':return self.doc.modified(self.selected()) or any(self.doc.modified(p) for p in self.node_ids if p.startswith(self.selected()+'/')) or not self.doc.session.equal(self.doc.original_value(self.selected()),self.doc.get(self.selected()))
		if label=='Reload':return bool(self.doc.path and self.doc.path.exists())
		if label=='Undo':return bool(self.doc.undo_stack)
		if label=='Redo':return bool(self.doc.redo_stack)
		if label in ('Rename','Duplicate','Delete','Move up','Move down','Insert from Model…','Add property','Add array item','Add child'):
			p=self.selected();v=self.doc.get(p);parent=self.doc.get(pointer(parts(p)[:-1])) if p else None
			if label=='Rename':return bool(p and isinstance(parent,dict))
			if label in ('Duplicate','Delete'):return bool(p)
			if label in ('Move up','Move down'):
				if not p:return False
				pos=list(parent).index(parts(p)[-1]) if isinstance(parent,dict) else int(parts(p)[-1]);return pos>0 if label=='Move up' else pos<len(parent)-1
			if label=='Insert from Model…':return isinstance(v,(dict,list))
			if label=='Add property':return isinstance(v,dict)
			if label=='Add array item':return isinstance(v,list)
			if label=='Add child':return isinstance(v,(dict,list)) or isinstance(parent,(dict,list))
		return True
	def menu_description(self,label):
		return {'Show Original Value…':'Display the value captured at the start of this node’s editing session.','Restore Original Value':'Restore the original value or subtree; this is undoable.','Show Model Information…':'Show the model used to initialize this node.','Copy Model Path':'Copy the archived model path.','Show Model in File Explorer':'Open the model directory.','Clear Model Reference':'Clear the model reference for the selected subtree without changing JSON.','Show Model Column':'Toggle the session model indicator.','Show Model Path Column':'Toggle the archived model path.','Show Modified Column':'Toggle the manual modification indicator.','Show Valid Column':'Toggle the validation indicator.','Close':'Close the current JSON document without exiting the editor.','About JSON_editor_CLI':'Show package version, runtime and platform information.','Add property':'Add a named property to this object.','Add array item':'Append a value to this array.','Delete':'Remove the selected node after confirmation.','Save':'Write the current JSON document.','Reload':'Reload the document from disk.','Validate Document':'Validate all JSON values and update the Valid column.','Validate Selected Property':'Validate the selected subtree and update ancestor status.','Add child':'Insert a property or an array item.','Edit value / type':'Modify the selected node.','Copy text':'Copy formatted JSON text to the clipboard.','Add to Model Library…':'Archive the current saved and validated document.','Editor Settings…':'Configure the color theme, model library location and startup behavior.','Copy JSON Pointer':'Copy the unambiguous node path.','New…':'Create a new document.','Open…':'Open an existing JSON file.','Save As…':'Save to a different file.','Exit':'Close the editor after checking unsaved changes.','Rename':'Rename the selected object key.','Duplicate':'Create an independent copy of the selected node.','Move up':'Move the selected node before its sibling.','Move down':'Move the selected node after its sibling.','Undo':'Reverse the last document change.','Redo':'Restore the last undone change.','Expand all':'Expand every node.','Collapse all':'Collapse all child nodes.','Light theme':'Switch to the light appearance.','Dark theme':'Switch to the dark appearance.','Go to JSON Pointer…':'Navigate to a node by its JSON Pointer.','Show Type Column':'Show or hide JSON value types.','Show Value Column':'Show or hide value previews.','Show JSON Preview':'Show or hide the JSON source panel.','Show Line Numbers':'Toggle source line numbers.','Syntax Highlighting':'Toggle JSON syntax colours.','Word Wrap':'Wrap long lines in the source panels.','Load Model…':'Load a reusable JSON value from disk.','New from Model…':'Choose a loaded model and create an independent document.','Insert from Model…':'Insert a copy as an object property or array item.','Replace from Model…':'Replace the selected node with a model copy.','Save Selected as Model…':'Export the selected value to a JSON file.','Save Selected as Model and Add to Library…':'Export the selected value and archive an independent copy in the current Model Library.','Manage Models…':'Load or unload reusable JSON models; choose a model only when using it.','Zoom In':'Increase the interface and JSON font size.','Zoom Out':'Decrease the interface and JSON font size.','Reset Zoom':'Restore the default font size.'}.get(label,label)
	def show_popup(self,items,x,y):
		self.close_popup();w=tk.Frame(self.root,bg=self.p['menu'],highlightthickness=1,highlightbackground=self.p['border'],takefocus=True);self.popup=w;rows=[];content=w;canvas=None;
		if len(items)*max(31,self.font_size+21)>self.root.winfo_height()-12:
			canvas=tk.Canvas(w,bg=self.p['menu'],highlightthickness=0,bd=0);canvas.pack(side='left',fill='both',expand=True);scroll=ttk.Scrollbar(w,command=canvas.yview);scroll.pack(side='right',fill='y');canvas.configure(yscrollcommand=scroll.set);content=tk.Frame(canvas,bg=self.p['menu']);canvas.create_window(0,0,anchor='nw',window=content)
		active=[-1];pressed=[None];menu_font=(('Segoe UI' if self.root.tk.call('tk','windowingsystem')=='win32' else tkfont.nametofont('TkDefaultFont',root=self.root).actual('family')),min(self.font_size,12))
		def choose(i):
			item=rows[i][1]
			if not rows[i][2]:return 'break'
			self.close_popup()
			if len(item)>2:item[2].set(not item[2].get() if type(item[3]) is bool else item[3])
			# Dispatch after the mouse event ends; modal dialogs receive a clean input state.
			self.root.after_idle(item[1]);return 'break'
		def press(i):
			pressed[0]=i;mark(i);return 'break'
		def release(i):
			if pressed[0]==i:return choose(i)
			pressed[0]=None;return 'break'
		def mark(i):
			active[0]=i
			for j,(frame,item,enabled) in enumerate(rows):
				bg=self.p['select'] if j==i and enabled else self.p['menu'];fg=self.p['selected'] if j==i and enabled else self.p['text'] if enabled else self.p['muted'];frame.configure(bg=bg)
				for child in frame.winfo_children():child.configure(bg=bg,fg=fg)
			self.status.set(self.menu_description(rows[i][1][0]))
			if canvas is not None:
				canvas.update_idletasks();f=rows[i][0];top=canvas.canvasy(0);bottom=top+canvas.winfo_height();y=f.winfo_y();h=f.winfo_height();total=max(1,content.winfo_height())
				if y<top:canvas.yview_moveto(y/total)
				elif y+h>bottom:canvas.yview_moveto((y+h-canvas.winfo_height())/total)
		def step(delta):
			for n in range(1,len(rows)+1):
				i=((active[0] if active[0]>=0 else (-1 if delta>0 else 0))+delta*n)%len(rows)
				if rows[i][2]:mark(i);break
			return 'break'
		shortcuts={'New…':'Ctrl+N','Open…':'Ctrl+O','Close':'Ctrl+W','Save':'Ctrl+S','Save As…':'Ctrl+Shift+S','Undo':'Ctrl+Z','Redo':'Ctrl+Y'}
		for item in items:
			if item is None:tk.Frame(content,bg=self.p['border'],height=1).pack(fill='x',padx=5,pady=2);continue
			label=item[0];enabled=self.menu_enabled(label);checked=len(item)>2 and item[2].get()==item[3];im=self.root.json_icons.get(icon_for(label));row=tk.Frame(content,bg=self.p['menu']);row.pack(fill='x');i=len(rows);rows.append((row,item,enabled));fg=self.p['text'] if enabled else self.p['muted']
			tk.Label(row,text='✓' if checked else '',width=2,bg=self.p['menu'],fg=fg).pack(side='left',padx=(4,0));tk.Label(row,image=im if im else '',text='' if im else ' ',width=18 if im else 2,bg=self.p['menu'],fg=fg).pack(side='left',padx=(2,4));tk.Label(row,text=label,anchor='w',bg=self.p['menu'],fg=fg,font=menu_font,padx=2,pady=4).pack(side='left',fill='x',expand=True);tk.Label(row,text=shortcuts.get(label,''),bg=self.p['menu'],fg=fg,padx=8).pack(side='right')
			for widget in (row,*row.winfo_children()):
				widget.bind('<Enter>',lambda e,j=i:mark(j));widget.bind('<ButtonPress-1>',lambda e,j=i:press(j));widget.bind('<ButtonRelease-1>',lambda e,j=i:release(j))
		self.root.update_idletasks()
		if canvas is not None:
			canvas.configure(scrollregion=canvas.bbox('all'),width=content.winfo_reqwidth(),height=min(content.winfo_reqheight(),max(80,self.root.winfo_height()-12)))
			for frame,_,_ in rows:
				for widget in (frame,*frame.winfo_children()):
					widget.bind('<MouseWheel>',lambda e:canvas.yview_scroll(-1 if e.delta>0 else 1,'units'));widget.bind('<Button-4>',lambda e:canvas.yview_scroll(-1,'units'));widget.bind('<Button-5>',lambda e:canvas.yview_scroll(1,'units'))
			self.root.update_idletasks()
		width=w.winfo_reqwidth();height=w.winfo_reqheight();rx=x-self.root.winfo_rootx();ry=y-self.root.winfo_rooty();rw=self.root.winfo_width();rh=self.root.winfo_height()
		w.place(x=max(0,min(rx,rw-width)),y=max(0,min(ry,rh-height)));w.lift();w.bind('<Escape>',lambda e:self.close_popup());w.bind('<Down>',lambda e:step(1));w.bind('<Up>',lambda e:step(-1));w.bind('<Return>',lambda e:choose(active[0]) if active[0]>=0 else step(1));w.focus_set()
	def set_theme(self,theme):
		if theme not in PALETTES:return
		self.theme=theme;self.apply_theme();self.schedule_modified_cells()
		try:
			settings=load_settings();settings['appearance']['theme']=theme;save_settings(settings);self.settings['appearance']['theme']=theme
			self.status.set('Theme preference saved')
		except (OSError,ValueError,TypeError,KeyError) as exc:messagebox.showerror('Settings error',str(exc),parent=self.root)
	def zoom(self,delta):
		self.font_size=max(8,min(22,self.font_size+delta)) if delta else 10;self.mono.configure(size=self.font_size);self.apply_theme();self.schedule_modified_cells()
	def selected(self):
		s=self.tree.selection();return self.paths.get(s[0],'') if s else ''
	def set_text(self,w,text):
		w.configure(state='normal');w.delete('1.0','end');w.insert('1.0',text);highlight(w,self.p,text,self.flags['syntax'].get());w.configure(state='disabled');self.draw_lines(w)
	def refresh(self,selected=None,all_open=False):
		old_open={p for i,p in self.paths.items() if self.tree.exists(i) and self.tree.item(i,'open')};selected=self.selected() if selected is None else selected
		self.copy_button.configure(state='normal' if self.document_open else 'disabled');self.tree.delete(*self.tree.get_children());self.paths={};self.node_ids={};self.counter=0;self.validation=self.doc.validation_report() if self.document_open else {}
		def add_node(parent,name,p,value):
			self.counter+=1;i='n'+str(self.counter);kind=self.doc.kind(p);short=('{'+str(len(value))+' properties}') if isinstance(value,dict) else ('['+str(len(value))+' items]') if isinstance(value,list) else json.dumps(value,ensure_ascii=False);short=short[:180]+'…' if len(short)>180 else short
			self.tree.insert(parent,'end',iid=i,text=name,image=self.root.json_icons.get('object' if isinstance(value,dict) else 'array' if isinstance(value,list) else 'scalar',''),values=(kind,short,'✓' if self.doc.model_path(p) else '',self.doc.model_path(p) or '', '✓' if self.doc.modified(p) else '',self.validation_mark(p),'⋯'),open=all_open or p=='' or p in old_open);self.paths[i]=p;self.node_ids[p]=i
			if isinstance(value,dict):
				for k,v in value.items():add_node(i,k,pointer(parts(p)+(k,)),v)
			elif isinstance(value,list):
				for j,v in enumerate(value):add_node(i,f'[{j}]',pointer(parts(p)+(str(j),)),v)
		if not self.document_open:
			self.details.set('No document open. Use File → Open or New.');self.set_text(self.value_view,'');self.set_text(self.preview,'');self.update_title();self.schedule_modified_cells();return
		add_node('','(root)','',self.doc.data);self.select(selected if selected in self.node_ids else '');self.set_text(self.preview,encode(self.doc.data));self.update_title();self.schedule_modified_cells()
	def cancel_modified_cells(self,event=None):
		if self._modified_job is not None:
			try:self.root.after_cancel(self._modified_job)
			except tk.TclError:pass
			self._modified_job=None
	def schedule_modified_cells(self):
		if self._modified_job is None:self._modified_job=self.root.after_idle(self.paint_modified_cells)
	def paint_modified_cells(self):
		"""ttk supports row, not cell, foreground. Overlay only visible Modified cells."""
		self._modified_job=None
		for w in self._modified_cells:w.place_forget()
		if not self.flags['modified'].get() or not self.document_open:return
		selected=set(self.tree.selection());n=0
		for i in self.node_ids.values():
			if self.tree.set(i,'modified')!='✓':continue
			box=self.tree.bbox(i,'modified')
			if not box:continue
			x,y,width,height=box
			if x<0 or x+width>self.tree.winfo_width() or y<0 or y+height>self.tree.winfo_height():continue
			if n==len(self._modified_cells):
				w=tk.Label(self.tree,text='✓',fg='#F44747',bd=0,highlightthickness=0,padx=0,pady=0);self._modified_cells.append(w)
				w.bind('<Button-1>',lambda e,w=w:(self.select(self.paths[w.node]),self.tree.focus_set()) if w.node in self.paths else None)
				w.bind('<Double-1>',lambda e:self.edit())
				w.bind('<Button-3>',lambda e,w=w:self.modified_context(e,w))
				for event in ('<MouseWheel>','<Button-4>','<Button-5>'):
					w.bind(event,lambda e:self.tree.yview_scroll(-1 if getattr(e,'num',0)==4 or getattr(e,'delta',0)>0 else 1,'units'))
			w=self._modified_cells[n];n+=1;w.node=i;w.configure(bg=self.p['select'] if i in selected else self.p['panel'],fg='#F44747',font=(self.mono.actual('family'),self.font_size,'bold'));w.place(x=x,y=y,width=width,height=height);w.lift()
	def modified_context(self,e,w):
		self.select(self.paths[w.node]);self.show_popup(self.node_menu(),e.x_root,e.y_root);return 'break'
	def select(self,path):
		i=self.node_ids[path];self.tree.selection_set(i);self.tree.focus(i);self.tree.see(i);self.selection()
	def selection(self,event=None):
		if not self.document_open or not self.node_ids:return
		p=self.selected();v=self.doc.get(p);name=self.tree.item(self.node_ids[p],'text');self.details.set(self.detail_text(p,name));self.set_text(self.value_view,encode(v));self.schedule_modified_cells()
	def detail_text(self,p,name):
		return f'Property: {name}\nJSON Pointer: {p or "(root)"}\nType: {self.doc.kind(p)}\nModel Path: {self.doc.model_path(p) or "—"}\nModified: {"Yes" if self.doc.modified(p) else "No"}\nValidation: {self.validation_text(p)}'
	def update_title(self):
		if not self.document_open:self.root.title('JSON_editor_CLI — No document');self.path_label.set('No document');return
		self.root.title('JSON_editor_CLI — '+(str(self.doc.path) if self.doc.path else 'Untitled')+(' *' if self.doc.dirty or self.new else '')+(' [Read only]' if self.readonly else ''));self.path_label.set(str(self.doc.path or 'Untitled'))
	def writable(self,require_document=True):
		if require_document and not self.document_open:messagebox.showinfo('No document','Open or create a JSON document first.',parent=self.root);return False
		if self.readonly:messagebox.showinfo('Read only','This document is read-only.',parent=self.root);return False
		return True
	def perform(self,fn):
		try:
			p=fn();self.refresh(p if isinstance(p,str) else None);self.status.set('Document updated')
		except Exception as exc:messagebox.showerror('Operation failed',str(exc),parent=self.root)
	def edit(self):
		if not self.writable():return
		p=self.selected();v=self.doc.get(p);d=ValueDialog(self,'Edit property',v,self.doc.kind(p),name=self.tree.item(self.node_ids[p],'text'),path=p);self.root.wait_window(d)
		if d.result is None:return
		_,value=d.result;self.perform(lambda:self.doc.replace(p,value))
	def add(self):
		if not self.writable():return
		p=self.selected();v=self.doc.get(p)
		if not isinstance(v,(dict,list)):
			if not p:return
			p=pointer(parts(p)[:-1]);v=self.doc.get(p)
		if not isinstance(v,(dict,list)):return
		name='new_property' if isinstance(v,dict) else f'[{len(v)}]'
		d=ValueDialog(self,'Add property / item','','string',name=name,name_edit=isinstance(v,dict),path=p);self.root.wait_window(d)
		if d.result:
			name,value=d.result;self.perform(lambda:self.doc.add(p,name if isinstance(v,dict) else '-',value))
	def delete(self):
		if not self.writable():return
		p=self.selected()
		if not p:return
		if messagebox.askyesno('Delete node',f'Delete {p} and its children?',parent=self.root):self.perform(lambda:self.doc.delete(p))
	def ask_text(self,title,label,initial=''):
		w=tk.Toplevel(self.root);w.title(title);w.geometry('740x165');w.minsize(360,125);w.transient(self.root);w.configure(bg=self.p['bg']);w.columnconfigure(0,weight=1);w.rowconfigure(1,weight=1);result=[];v=tk.StringVar(value=initial)
		ttk.Label(w,text=label).grid(row=0,column=0,sticky='w',padx=6,pady=5);entry=ttk.Entry(w,textvariable=v);entry.grid(row=1,column=0,sticky='ew',padx=6);bar=ttk.Frame(w);bar.grid(row=2,column=0,sticky='ew',padx=6,pady=6)
		def accept():result.append(v.get());w.destroy()
		button(bar,'Cancel',w.destroy).pack(side='right',padx=3);button(bar,'Apply',accept).pack(side='right',padx=3);w.bind('<Return>',lambda e:accept());w.bind('<Escape>',lambda e:w.destroy());entry.focus_set();entry.selection_range(0,'end');w.grab_set();self.root.wait_window(w);return result[0] if result else None
	def rename(self):
		if not self.writable():return
		p=self.selected()
		if not p or not isinstance(self.doc.get(pointer(parts(p)[:-1])),dict):return
		n=self.ask_text('Rename property — '+parts(p)[-1],'New property name:',parts(p)[-1])
		if n is not None:self.perform(lambda:self.doc.rename(p,n))
	def duplicate(self):
		if not self.writable():return
		p=self.selected()
		if not p:return
		parent=pointer(parts(p)[:-1]);v=self.doc.get(parent);name=None
		if isinstance(v,dict):
			name=self.ask_text('Duplicate property','New property name:',parts(p)[-1]+'_copy')
			if name is None:return
		self.perform(lambda:duplicate_node(self.doc,p,name))
	def move(self,offset):
		if self.writable():self.perform(lambda:self.doc.move(self.selected(),offset))
	def undo(self):
		if self.writable():self.perform(self.doc.undo)
	def redo(self):
		if self.writable():self.perform(self.doc.redo)
	def expand(self,opened):
		for i,p in self.paths.items():self.tree.item(i,open=opened or p=='')
	def find(self):
		if not self.document_open:return
		q=self.search.get().casefold();keys=list(self.node_ids);start=keys.index(self.selected()) if self.selected() in keys else 0
		if not q:return
		for k in keys[start+1:]+keys[:start+1]:
			if q in (k+' '+self.doc.kind(k)+' '+str(self.tree.set(self.node_ids[k],'value'))).casefold():self.select(k);self.status.set('Found: '+(k or '(root)'));return
		self.status.set('No matching property')
	def pointer_examples(self):
		"""Show actual, escaped pointers from the open document."""
		paths = [p for p in self.node_ids if p]
		if not paths: return []
		result = []
		for p in (next((p for p in paths if len(parts(p)) == 1), None),
				next((p for p in paths if len(parts(p)) > 1 and isinstance(self.doc.get(pointer(parts(p)[:-1])), dict)), None),
				next((p for p in paths if isinstance(self.doc.get(pointer(parts(p)[:-1])), list)), None)):
			if p is not None and p not in result: result.append(p)
		return result

	def jump(self):
		if not self.document_open:return
		w=tk.Toplevel(self.root);w.title('Go to JSON Pointer');w.geometry('760x320');w.minsize(420,250);w.transient(self.root);w.configure(bg=self.p['bg']);w.columnconfigure(0,weight=1);w.rowconfigure(2,weight=1)
		ttk.Label(w,text='Enter the JSON Pointer of the property you want to locate.').grid(row=0,column=0,sticky='w',padx=6,pady=6)
		v=tk.StringVar();entry=ttk.Entry(w,textvariable=v);entry.grid(row=1,column=0,sticky='ew',padx=6,pady=3);Tooltip(entry,'Enter a pointer such as /devices/0/name. Leave empty for the root.')
		helpbox=ttk.Frame(w);helpbox.grid(row=2,column=0,sticky='nsew',padx=6,pady=5);helpbox.columnconfigure(0,weight=1)
		ttk.Label(helpbox,text='Syntax examples: /build/mode  ·  /devices/0/name').grid(row=0,column=0,sticky='w')
		ttk.Label(helpbox,text='Array indexes start at 0. Empty = root. Escape / as ~1 and ~ as ~0.',wraplength=650).grid(row=1,column=0,sticky='ew',pady=4)
		ttk.Label(helpbox,text='Examples from this document (click to use):').grid(row=2,column=0,sticky='w',pady=3)
		for i,p in enumerate(self.pointer_examples()):
			button(helpbox,p,lambda p=p:v.set(p),'Copy this document pointer into the input field.').grid(row=3+i,column=0,sticky='ew',pady=1)
		error=tk.StringVar();ttk.Label(w,textvariable=error,foreground=self.p['string']).grid(row=3,column=0,sticky='ew',padx=6)
		bar=ttk.Frame(w);bar.grid(row=4,column=0,sticky='ew',padx=6,pady=6)
		def go():
			p=v.get()
			if p not in self.node_ids:error.set('JSON Pointer not found. Check the property name and array index.');return
			self.select(p);self.status.set('Selected: '+(p or '(root)'));w.destroy()
		button(bar,'Cancel',w.destroy,'Close without navigating.').pack(side='right',padx=3);button(bar,'Go to Property',go,'Select the specified node in the tree.',style='Primary.TButton').pack(side='right',padx=3)
		w.bind('<Return>',lambda e:go());w.bind('<Escape>',lambda e:w.destroy());entry.focus_set();w.grab_set();self.root.wait_window(w)

	def copy_pointer(self):
		if not self.document_open:return
		self.root.clipboard_clear();self.root.clipboard_append(self.selected());self.status.set('JSON Pointer copied')
	def node_menu(self):
		v=self.doc.get(self.selected());items=[]
		if isinstance(v,dict):items.append(('Add property',self.add))
		elif isinstance(v,list):items.append(('Add array item',self.add))
		return items+[('Edit value / type',self.edit),('Rename',self.rename),('Duplicate',self.duplicate),('Delete',self.delete),('Move up',lambda:self.move(-1)),('Move down',lambda:self.move(1)),None,('Insert from Model…',self.insert_model),('Replace from Model…',self.replace_model),('Save Selected as Model…',self.export_model),('Save Selected as Model and Add to Library…',self.export_and_register_model),None,('Show Model Information…',self.show_model_info),('Copy Model Path',self.copy_model_path),('Show Model in File Explorer',self.show_model_location),('Clear Model Reference',self.clear_model_reference),None,('Show Original Value…',self.show_original),('Restore Original Value',self.restore_original),None,('Validate Selected Property',self.validate_selected),('Copy text',self.copy_node),('Copy JSON Pointer',self.copy_pointer)]
	def show_original(self):
		p=self.selected();w=tk.Toplevel(self.root);w.title('Original value — '+(p or '(root)'));w.geometry('720x440');w.minsize(360,200);w.transient(self.root);w.configure(bg=self.p['bg']);w.columnconfigure(0,weight=1);w.rowconfigure(1,weight=1)
		ttk.Label(w,text='Original value captured during this editing session: '+(p or '(root)'),wraplength=680).grid(row=0,column=0,sticky='ew',padx=6,pady=6)
		t=self.textpane(w,1);self.set_text(t,encode(self.doc.original_value(p)));button(w,'Close',w.destroy,'Close the original value preview.').grid(row=2,column=0,sticky='e',padx=6,pady=6)
	def restore_original(self):
		if not self.writable():return
		p=self.selected()
		if isinstance(self.doc.get(p),(dict,list)) or isinstance(self.doc.original_value(p),(dict,list)):
			if not messagebox.askyesno('Restore original value','Restore the entire original subtree? Current descendant changes will be replaced.',parent=self.root):return
		self.perform(lambda:self.doc.restore_original(p))
	def show_model_info(self):
		p=self.selected();model=self.doc.model_path(p)
		if not model:return
		info={'model_path':model,'available':Path(model).is_file()}
		if self.library:
			for e in self.library.entries:
				if str(self.library.archive(e['path']))==model:info.update(self.library.info(e));break
		messagebox.showinfo('Model information',encode(info),parent=self.root)
	def copy_model_path(self):
		model=self.doc.model_path(self.selected())
		if model:self.clipboard_text(model)
	def open_directory(self,path):
		try:
			import subprocess,sys
			if not Path(path).is_dir():raise FileNotFoundError(str(path))
			if os.name=='nt':os.startfile(str(path))
			else:subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(path)])
		except (OSError,ValueError) as exc:messagebox.showerror('Open directory failed',str(exc),parent=self.root)
	def show_model_location(self):
		model=self.doc.model_path(self.selected())
		if model:self.open_directory(Path(model).parent)
	def clear_model_reference(self):
		if self.writable():self.perform(lambda:self.doc.clear_model_reference(self.selected()))
	def action_column(self,e):
		col=self.tree.identify_column(e.x)
		try:return col!='#0' and tuple(self.tree['displaycolumns'])[int(col[1:])-1]=='actions'
		except (ValueError,IndexError):return False
	def tree_click(self,e):
		if self.tree.identify_row(e.y) and self.action_column(e):self.context(e);return 'break'
	def tree_double(self,e):
		if self.tree.identify_row(e.y) and not self.action_column(e) and self.tree.identify_region(e.x,e.y) in ('tree','cell') and self.tree.identify_element(e.x,e.y)!='Treeitem.indicator':self.edit()
	def context(self,e):
		i=self.tree.identify_row(e.y)
		if not i:return
		self.tree.selection_set(i);self.tree.focus(i);self.selection();self.show_popup(self.node_menu(),e.x_root,e.y_root);return 'break'
	def keyboard_context(self,e=None):
		if not self.document_open:return
		box=self.tree.bbox(self.node_ids[self.selected()]);x,y=(box[0],box[1]+box[3]) if box else (0,0);self.show_popup(self.node_menu(),self.tree.winfo_rootx()+x,self.tree.winfo_rooty()+y);return 'break'
	def format_document(self):
		if self.document_open:self.refresh();self.status.set('JSON formatted in preview; use Save to write to disk.')
	def clipboard_text(self,text):
		self.root.clipboard_clear();self.root.clipboard_append(text);self.status.set('JSON text copied')
	def copy_document(self):
		if self.document_open:self.clipboard_text(encode(self.doc.data))
	def copy_node(self):
		if self.document_open:self.clipboard_text(node_text(self.doc,self.selected()))
	def copy_preview(self,text=None):
		if not self.document_open:return
		if text is None:
			try:text=self.preview.get('sel.first','sel.last')
			except tk.TclError:text=encode(self.doc.data)
		self.clipboard_text(text)
	def preview_context(self,e):
		if not self.document_open:return 'break'
		# Capture selection before the popup takes focus.
		try:text=self.preview.get('sel.first','sel.last')
		except tk.TclError:text=encode(self.doc.data)
		self.show_popup([('Copy text',lambda:self.copy_preview(text))],e.x_root,e.y_root);return 'break'
	def update_model_count(self):
		self.model_label.set(f'{len(self.models)} models loaded')
	def init_library(self):
		self.settings=copy.deepcopy(DEFAULTS)
		try:
			self.settings=load_settings();self.library=ModelLibrary(registry_path(self.settings,self.library_override));self.library_error=None
			if self.settings['model_library']['auto_load'] and not self.no_library:self.models=self.library.values()
			else:self.models={}
		except Exception as exc:
			self.library=None;self.models={};self.library_error=str(exc);self.status.set('Model library error: '+str(exc))
		if self.library and self.library.migration_warning:self.status.set('Registry migration warning: '+self.library.migration_warning)
		self.update_model_count()
	def refresh_models(self,reload=False):
		if self.library is None:raise ValueError(self.library_error or 'Model library unavailable.')
		if reload:self.library.reload()
		self.models=self.library.values();self.update_model_count()
	def allow_library_change(self,parent):
		if self.settings['model_library']['auto_save']:return True
		return messagebox.askyesno('Save library change','Apply this change and save the library registry?',parent=parent)
	def import_model_file(self,file,parent,expected=None,protected_path=None,selected_export=False):
		if self.library is None:raise ValueError(self.library_error or 'Model library unavailable.')
		if not self.allow_library_change(parent):return None
		p=Path(file).resolve();name=p.name;raw=p.read_bytes()
		if expected is not None and encode(Document(strict_load(raw.decode('utf-8-sig'))).data)!=expected:raise ValueError('File changed externally. Reload before adding.')
		while True:
			if selected_export:self.library.check_selected_archive(name,protected_path)
			try:return self.library.import_bytes(raw,name,source=p)
			except FileExistsError:
				ans=messagebox.askyesnocancel('Model already exists',f'{name} already exists.\nYes: replace archived copy.\nNo: import under a different name.\nCancel: skip.',parent=parent)
				if ans is None:return None
				if ans:return self.library.import_bytes(raw,name,source=p,replace=True)
				from tkinter import simpledialog
				name=simpledialog.askstring('Import model','New archive filename:',initialvalue=Path(name).stem+'_2.json',parent=parent)
				if not name:return None
	def load_models(self,parent=None):
		parent=parent or self.root;files=filedialog.askopenfilenames(parent=parent,title='Import JSON models',filetypes=[('JSON files','*.json'),('All files','*')]);loaded=0;errors=[]
		for file in files:
			try:
				if self.import_model_file(file,parent) is not None:loaded+=1
			except Exception as exc:errors.append(f'{file}: {exc}')
		if self.library is not None:self.refresh_models()
		self.status.set(f'{loaded} models imported; {len(self.models)} available')
		if errors:messagebox.showerror('Import failed','\n'.join(errors),parent=parent)
		return loaded
	def add_document_model(self):
		if not self.document_open:return
		# Never overwrite an externally changed document as a side effect of Save and Add.
		if not self.new and self.doc.path:
			try:
				if encode(Document.load(self.doc.path).data)!=encode(self.doc.saved):raise ValueError('File changed externally. Reload or save explicitly before adding.')
			except Exception as exc:messagebox.showerror('Add to Model Library failed',str(exc),parent=self.root);return
		if self.new or self.doc.dirty or not self.doc.path:
			if not messagebox.askyesno('Save and Add','The document must be saved and validated before archiving. Save and add now?',parent=self.root):return
			if not self.save():return
		try:
			self.doc.validate();p=self.doc.path;disk=Document.load(p)
			if encode(disk.data)!=encode(self.doc.data):raise ValueError('File changed externally. Reload or save explicitly before adding.')
			if self.import_model_file(p,self.root,expected=encode(self.doc.data)) is not None:self.refresh_models();self.status.set('Document added to Model Library')
		except Exception as exc:messagebox.showerror('Add to Model Library failed',str(exc),parent=self.root)
	def edit_settings(self):
		w=tk.Toplevel(self.root);w.title('JSON_editor_CLI Settings');w.geometry('750x350');w.minsize(470,300);w.transient(self.root);w.configure(bg=self.p['bg']);w.columnconfigure(1,weight=1)
		lib=self.settings['model_library'];directory=tk.StringVar(value=lib['directory']);registry=tk.StringVar(value=lib['registry_file']);autoload=tk.BooleanVar(value=lib['auto_load']);autosave=tk.BooleanVar(value=lib['auto_save'])
		for i,(label,var) in enumerate([('Model library directory',directory),('Registry filename',registry)]):
			ttk.Label(w,text=label).grid(row=i,column=0,sticky='w',padx=6,pady=6);e=ttk.Entry(w,textvariable=var);e.grid(row=i,column=1,sticky='ew',padx=6,pady=6);Tooltip(e,label+' (relative to editor directory or absolute path).')
		def browse():
			p=filedialog.askdirectory(parent=w)
			if p:directory.set(p)
		button(w,'Browse',browse,'Choose a model archive directory.').grid(row=0,column=2,padx=6)
		ttk.Checkbutton(w,text='Automatically load models at startup',variable=autoload).grid(row=2,column=0,columnspan=3,sticky='w',padx=6,pady=6);ttk.Checkbutton(w,text='Automatically save library changes (otherwise ask before saving)',variable=autosave).grid(row=3,column=0,columnspan=3,sticky='w',padx=6,pady=6)
		ttk.Label(w,text='Changing the directory selects a different library; it does not move files.',wraplength=650).grid(row=4,column=0,columnspan=3,sticky='w',padx=6,pady=6)
		theme=tk.StringVar(value=self.theme.capitalize())
		ttk.Label(w,text='Color theme').grid(row=5,column=0,sticky='w',padx=6,pady=6)
		combo=ttk.Combobox(w,textvariable=theme,values=('Dark','Light'),state='readonly');combo.grid(row=5,column=1,sticky='ew',padx=6,pady=6);Tooltip(combo,'Choose the color theme. Apply saves it and updates the editor.')
		def apply():
			try:
				v=load_settings();new_lib={'directory':directory.get(),'registry_file':registry.get(),'auto_load':autoload.get(),'auto_save':autosave.get()};changed=new_lib!=self.settings['model_library'];v['model_library']=new_lib;v['appearance']['theme']=theme.get().lower();save_settings(v)
				if changed:self.library_override=None;self.no_library=False;self.init_library()
				elif self.library is None:self.init_library()
				else:self.settings=v
				self.theme=v['appearance']['theme'];self.apply_theme();self.schedule_modified_cells();self.status.set('Editor settings saved' if self.library is not None else 'Model library error: '+str(self.library_error));w.destroy()
			except Exception as exc:messagebox.showerror('Settings error',str(exc),parent=w)
		def defaults():
			v=DEFAULTS['model_library'];directory.set(v['directory']);registry.set(v['registry_file']);autoload.set(v['auto_load']);autosave.set(v['auto_save']);theme.set(DEFAULTS['appearance']['theme'].capitalize())
		bar=ttk.Frame(w);bar.grid(row=6,column=0,columnspan=3,sticky='ew',padx=6,pady=6);button(bar,'Restore Defaults',defaults).pack(side='left');button(bar,'Cancel',w.destroy).pack(side='right');button(bar,'Apply',apply,'Save settings, apply the theme and load a changed library configuration.').pack(side='right');w.grab_set()
	def model_dialog(self,title,chooser=False):
		"""Manage archived files or choose a validated copy for a single operation."""
		w=tk.Toplevel(self.root);w.title(title);w.geometry('1000x580');w.minsize(580,340);w.configure(bg=self.p['bg']);w.transient(self.root);w.columnconfigure(0,weight=1);w.rowconfigure(1,weight=1);w.rowconfigure(3,weight=2)
		header=ttk.Frame(w);header.grid(row=0,column=0,columnspan=2,sticky='ew',padx=6,pady=5);header.columnconfigure(1,weight=1)
		registry_var=tk.StringVar();directory_var=tk.StringVar()
		def paths_label():
			registry=self.library.registry if self.library else registry_path(self.settings,self.library_override)
			registry_var.set(str(registry));directory_var.set(str(registry.parent))
		paths_label()
		if chooser:ttk.Label(header,text='Choose a model for this operation.').grid(row=0,column=0,columnspan=4,sticky='w')
		else:
			for row,label,var in [(0,'Library Directory',directory_var),(1,'Registry File',registry_var)]:
				ttk.Label(header,text=label).grid(row=row,column=0,sticky='w',padx=(0,6),pady=2)
				e=ttk.Entry(header,textvariable=var,state='readonly');e.grid(row=row,column=1,sticky='ew',pady=2);Tooltip(e,'Effective absolute path of the currently configured model library.')
				button(header,'Copy',lambda v=var:self.clipboard_text(v.get()),'Copy this absolute path.').grid(row=row,column=2,padx=3)
			button(header,'Open',lambda:self.open_directory(directory_var.get()),'Open the model library directory.').grid(row=0,column=3,padx=3)
		list_frame=ttk.Frame(w);list_frame.grid(row=1,column=0,columnspan=2,sticky='nsew',padx=6);list_frame.columnconfigure(0,weight=1);list_frame.rowconfigure(0,weight=1)
		tree=ttk.Treeview(list_frame,columns=('type','size','import_path','available','valid','actions'),show='tree headings',selectmode='browse');tree.heading('#0',text='Model');tree.column('#0',width=180,minwidth=100)
		for k,width in [('type',75),('size',75),('import_path',360),('available',80),('valid',55),('actions',65)]:
			tree.heading(k,text='Import Path' if k=='import_path' else k.title());tree.column(k,width=width,minwidth=width if k!='import_path' else 150,stretch=k=='import_path',anchor='w' if k=='import_path' else 'center')
		tree.grid(row=0,column=0,sticky='nsew');sy=ttk.Scrollbar(list_frame,command=tree.yview);sy.grid(row=0,column=1,sticky='ns');sx=ttk.Scrollbar(list_frame,orient='horizontal',command=tree.xview);sx.grid(row=1,column=0,sticky='ew');tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
		Tooltip(tree,'Import Path is the original source path; the model itself is archived in the library.')
		ttk.Label(w,text='Model preview').grid(row=2,column=0,sticky='w',padx=6,pady=3);preview=tk.Text(w,wrap='none',font=self.mono,bg=self.p['preview'],fg=self.p['text'],relief='flat',state='disabled');preview.grid(row=3,column=0,sticky='nsew',padx=6);sc=ttk.Scrollbar(w,command=preview.yview);sc.grid(row=3,column=1,sticky='ns');preview.configure(yscrollcommand=sc.set)
		ids={};result=[]
		def current():
			sel=tree.selection();return ids.get(sel[0]) if sel else None
		def update_preview(event=None):
			p=current();text=''
			if p is not None:
				try:text=encode(self.library.read(p.name))
				except Exception as exc:text=str(exc)
			preview.configure(state='normal');preview.delete('1.0','end');preview.insert('1.0',text);highlight(preview,self.p,text,self.flags['syntax'].get());preview.configure(state='disabled')
		def refresh():
			paths_label();tree.delete(*tree.get_children());ids.clear()
			if self.library:
				for e in self.library.entries:
					r=self.library.info(e);p=self.library.archive(e['path'])
					if chooser and (not r['valid'] or p not in self.models):continue
					i=tree.insert('','end',text=e['name'],image=self.root.json_icons.get('model',''),values=(r['type'] or '—',r['size'] if r['size'] is not None else '—',r.get('import_path',''),'✓' if r['available'] else '✗','✓' if r['valid'] else '✗','⋯' if not chooser else ''));ids[i]=p
			update_preview();self.update_model_count()
		def action(fn):
			try:fn();self.refresh_models();refresh()
			except Exception as exc:messagebox.showerror('Model operation failed',str(exc),parent=w)
		def load():self.load_models(w);refresh()
		def reload():
			if self.library is None:self.init_library()
			action(lambda:self.refresh_models(True))
		def validate_all():
			if self.library is None:messagebox.showerror('Validate models',self.library_error or 'Library unavailable.',parent=w);return
			reload();errors=[self.library.info(e) for e in self.library.entries if not self.library.info(e)['valid']] if self.library else []
			(messagebox.showerror if errors else messagebox.showinfo)('Validate models',f'{len(errors)} invalid models.' if errors else 'All registered models are valid.',parent=w)
		def accept():
			p=current()
			if p is None:messagebox.showinfo('Select model','Select a model for this operation.',parent=w);return
			try:self.models[p]=self.library.read(p.name)
			except Exception as exc:messagebox.showerror('Invalid model',str(exc),parent=w);refresh();return
			result.append(p);w.destroy()
		def menu(e):
			row=tree.identify_row(e.y)
			if not row:return
			tree.selection_set(row);p=current()
			if p is None:return
			m=tk.Menu(w,tearoff=False,bg=self.p['menu'],fg=self.p['text'],activebackground=self.p['select'],activeforeground=self.p['selected'])
			def item(label,fn):
				im=self.root.json_icons.get(icon_for(label));m.add_command(label=label,command=fn,**({'image':im,'compound':'left'} if im else {}))
			def rename(dup=False):
				from tkinter import simpledialog
				name=simpledialog.askstring('Duplicate model' if dup else 'Rename model','Archive filename:',initialvalue=p.stem+'_copy.json' if dup else p.name,parent=w)
				if name and self.allow_library_change(w):action(lambda:(self.library.duplicate if dup else self.library.rename)(p.name,name))
			def remove(delete=False):
				if messagebox.askyesno('Delete model' if delete else 'Unregister model',('Delete the archived file and registry entry?' if delete else 'Remove registry entry but keep the archived file?'),parent=w) and self.allow_library_change(w):action(lambda:self.library.remove(p.name,delete))
			def export():
				dest=filedialog.asksaveasfilename(parent=w,initialfile=p.name,defaultextension='.json')
				if dest:action(lambda:self.library.export(p.name,dest,force=True))
			def edit():
				if not self.writable(False) or not self.confirm_discard():return
				w.destroy();self.load(p)
			def explorer():
				import subprocess,sys
				if os.name=='nt':os.startfile(str(p.parent))
				else:subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(p.parent)])
			item('Show Information',lambda:messagebox.showinfo('Model information',encode(self.library.info(self.library.entry(p.name))),parent=w));item('Edit Model',edit);item('Rename Model',rename);item('Duplicate Model',lambda:rename(True));m.add_separator();item('Validate Model',lambda:messagebox.showinfo('Validate model',encode(self.library.info(self.library.entry(p.name))),parent=w));item('Export Model…',export);item('Show in File Explorer',explorer);m.add_separator();item('Unregister Model',lambda:remove(False));item('Delete Model',lambda:remove(True));m.tk_popup(e.x_root,e.y_root);m.grab_release()
		tree.bind('<<TreeviewSelect>>',update_preview);bar=ttk.Frame(w);bar.grid(row=4,column=0,sticky='ew',padx=6,pady=6)
		if chooser:
			button(bar,'Cancel',w.destroy,'Cancel this model operation.').pack(side='right',padx=3);button(bar,'Use Model',accept,'Use an independent copy of the selected model.',style='Primary.TButton').pack(side='right',padx=3);tree.bind('<Double-1>',lambda e:accept() if tree.identify_row(e.y) else None);w.bind('<Return>',lambda e:accept())
		else:
			button(bar,'Import Models…',load,'Copy one or more JSON files into the archive.').pack(side='left',padx=3);button(bar,'Reload',reload,'Reload the registry and archived models.').pack(side='left',padx=3);button(bar,'Validate',validate_all,'Validate all registered models.').pack(side='left',padx=3);button(bar,'Close',w.destroy,'Close model management.').pack(side='right');tree.bind('<Button-3>',menu);tree.bind('<ButtonRelease-1>',lambda e:menu(e) if tree.identify_column(e.x)=='#6' else None)
		refresh();w.bind('<Escape>',lambda e:w.destroy())
		if chooser:w.grab_set();self.root.wait_window(w);return result[0] if result else None
		return w
	def manage_models(self):
		if self.library_error:messagebox.showerror('Model library unavailable',self.library_error,parent=self.root)
		elif self.library:
			try:self.refresh_models(True)
			except Exception as exc:messagebox.showerror('Model library error',str(exc),parent=self.root)
		return self.model_dialog('Manage JSON models')
	def choose_model(self,title):
		if self.library and self.models:
			try:self.refresh_models(True)
			except Exception as exc:messagebox.showerror('Model library error',str(exc),parent=self.root);return None
		if not self.models:
			if messagebox.askyesno('No models available','No models available. Please import one or more JSON models using Models → Manage Models.\n\nOpen Manage Models now?',icon='error',parent=self.root):self.manage_models()
			return None
		return self.model_dialog(title,chooser=True)
	def new_from_model(self):
		if not self.writable(False):return
		p=self.choose_model('New document from model')
		if p is None or not self.confirm_discard():return
		self.doc=Document(self.models[p],model_path=p);self.document_open=True;self.new=True;self.refresh('');self.status.set('New document from model: '+p.name)
	def insert_model(self):
		if not self.writable():return
		p=self.selected();v=self.doc.get(p)
		if not isinstance(v,(dict,list)):
			messagebox.showinfo('Select container','Select an object or array first.',parent=self.root);return
		t=self.choose_model('Insert from model')
		if t is None:return
		name='-' if isinstance(v,list) else self.ask_text('Insert model','New property name:',t.stem)
		if name is not None:self.perform(lambda:self.doc.insert_model(p,name,self.models[t],model_path=t))
	def replace_model(self):
		if not self.writable():return
		p=self.selected();t=self.choose_model('Replace from model')
		if t is None:return
		if messagebox.askyesno('Replace node',f'Replace {p or "(root)"} with {t.name}?',parent=self.root):self.perform(lambda:self.doc.replace(p,self.models[t],model_path=t))
	def export_model(self):
		if not self.document_open:return
		p=filedialog.asksaveasfilename(parent=self.root,title='Save JSON model',defaultextension='.json',filetypes=[('JSON files','*.json'),('All files','*')])
		if p:
			try:self.doc.export_model(self.selected(),p);self.status.set(f'Model saved: {p}')
			except Exception as exc:messagebox.showerror('Export failed',str(exc),parent=self.root)

	def export_and_register_model(self):
		"""Export the in-memory selection, then import it using the current library."""
		if not self.document_open or self.readonly:return
		if self.library is None:
			messagebox.showerror('Model Library unavailable',(self.library_error or 'No library is available.')+'\nConfigure a valid library in Editor Settings or Manage Models.',parent=self.root);return
		q=self.selected();expected=encode(self.doc.get(q))
		p=filedialog.asksaveasfilename(parent=self.root,title='Save JSON model and add to library',defaultextension='.json',filetypes=[('JSON files','*.json'),('All files','*')])
		if not p:return
		try:
			# The native save dialog confirms replacement of an existing export file.
			out=self.library.export_selected(self.doc,q,p,replace=True)
		except Exception as exc:messagebox.showerror('Export failed',str(exc),parent=self.root);return
		try:
			archived=self.import_model_file(out,self.root,expected=expected,protected_path=self.doc.path,selected_export=True)
			if archived is None:self.status.set(f'Model saved: {out}; registration cancelled');return
			self.refresh_models();self.status.set(f'Model saved and added to library: {archived.name}')
		except Exception as exc:
			self.status.set(f'Model saved: {out}; check library registration')
			messagebox.showerror('Add to Model Library failed',f'Model exported to {out}.\n{exc}',parent=self.root)

	def about(self):
		import platform
		w=tk.Toplevel(self.root);w.title('About JSON_editor_CLI');w.geometry('620x350');w.minsize(460,250);w.transient(self.root);w.configure(bg=self.p['bg']);w.columnconfigure(0,weight=1);w.rowconfigure(2,weight=1)
		ttk.Label(w,text=f'JSON_editor_CLI V{VERSION}',font=('Segoe UI',15,'bold')).grid(row=0,column=0,sticky='w',padx=12,pady=12)
		ttk.Label(w,text='Generic JSON document editor · GUI and headless CLI',wraplength=550).grid(row=1,column=0,sticky='w',padx=12)
		text=tk.Text(w,wrap='word',font=self.mono,bg=self.p['entry'],fg=self.p['text'],relief='flat',padx=8,pady=8);text.grid(row=2,column=0,sticky='nsew',padx=12,pady=8);text.insert('1.0',f'Version: {VERSION}\nPython: {platform.python_version()}\nTk: {self.root.tk.call("info","patchlevel")}\nPlatform: {platform.system()} {platform.release()}\n\nStandard JSON only. No XF or VS Code dependency.\nReusable JSON models.\nSee README.md for documentation and CLI usage.');text.configure(state='disabled');button(w,'Close',w.destroy,'Close the About window.').grid(row=3,column=0,sticky='e',padx=12,pady=8)
	def validation_mark(self,p):
		return '–' if p not in self.validation else '✓' if self.validation[p] is None else '✗'

	def validation_text(self,p):
		return 'Not validated' if p not in self.validation else 'Valid' if self.validation[p] is None else 'Invalid: '+self.validation[p]

	def update_validation(self):
		# Recompute the whole tree to keep parent and sibling statuses consistent.
		self.validation=self.doc.validation_report() if self.document_open else {}
		for p,i in self.node_ids.items():self.tree.set(i,'valid',self.validation_mark(p))
		if self.document_open and self.node_ids:
			p=self.selected();name=self.tree.item(self.node_ids[p],'text');self.details.set(self.detail_text(p,name))

	def validate(self):
		if not self.document_open:return
		self.update_validation()
		if self.validation.get('') is None:self.status.set('Valid JSON');messagebox.showinfo('Validation','All JSON properties are valid.',parent=self.root)
		else:
			p,error=next((p,e) for p,e in self.validation.items() if e is not None);self.status.set('Invalid JSON');messagebox.showerror('Invalid document',f'{p or "(root)"}: {error}',parent=self.root)

	def validate_selected(self):
		if not self.document_open:return
		p=self.selected();self.update_validation();error=self.validation.get(p)
		if error is None:self.status.set('Valid: '+(p or '(root)'));messagebox.showinfo('Validation',f'{p or "(root)"}: valid JSON.',parent=self.root)
		else:self.status.set('Invalid: '+(p or '(root)'));messagebox.showerror('Invalid property',f'{p or "(root)"}: {error}',parent=self.root)

	def confirm_discard(self):
		if not self.document_open or not (self.doc.dirty or self.new):return True
		ans=messagebox.askyesnocancel('Unsaved changes','Save changes before continuing?',parent=self.root)
		return False if ans is None else self.save() if ans else True
	def open(self):
		if not self.confirm_discard():return
		p=filedialog.askopenfilename(parent=self.root,filetypes=[('JSON files','*.json'),('All files','*')]);
		if p:self.load(p)
	def load(self,p):
		try:self.doc=Document.load(p);self.document_open=True;self.new=False;self.refresh('');self.status.set('File opened')
		except Exception as exc:messagebox.showerror('Open failed',str(exc),parent=self.root)
	def reload(self):
		if self.doc.path and self.confirm_discard():self.load(self.doc.path)
	def new_doc(self):
		if not self.writable(False) or not self.confirm_discard():return
		d=ValueDialog(self,'Create new JSON document',{},'object',allowed=TYPES[:7]);self.root.wait_window(d)
		if d.result:self.doc=Document(d.result[1]);self.document_open=True;self.new=True;self.refresh('');self.status.set('New document')
	def save(self):
		if not self.writable():return False
		if not self.doc.path:return self.save_as()
		if self.new and self.doc.path.exists() and not messagebox.askyesno('Overwrite','Output already exists. Replace?',parent=self.root):return False
		return self.write(self.doc.path)
	def save_as(self):
		if not self.writable():return False
		p=filedialog.asksaveasfilename(parent=self.root,defaultextension='.json',filetypes=[('JSON files','*.json'),('All files','*')]);
		if not p:return False
		return self.write(p)
	def write(self,p):
		try:self.update_validation();self.doc.save(p);self.new=False;self.update_title();self.status.set('Saved successfully');return True
		except Exception as exc:messagebox.showerror('Save failed',str(exc),parent=self.root);return False
	def close_document(self):
		if not self.document_open or not self.confirm_discard():return
		self.document_open=False;self.doc=Document({});self.new=False;self.refresh();self.status.set('Document closed')
	def close(self):
		if self.confirm_discard():
			save_preferences({'geometry':self.root.geometry(),'font_size':self.font_size,**{k:v.get() for k,v in self.flags.items()}});self.root.destroy()


def run(doc,**kwargs):
	root=tk.Tk();Editor(root,doc,**kwargs);root.mainloop();return 0
