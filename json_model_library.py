"""Persistent archive of independent JSON model files, shared by GUI and CLI."""
import os
import tempfile
from functools import wraps
from pathlib import Path
from json_core import Document, strict_load, encode, atomic_write


def write_bytes(path, data):
	fd,tmp=tempfile.mkstemp(prefix='.model-',dir=path.parent)
	try:
		with os.fdopen(fd,'wb') as f: f.write(data);f.flush();os.fsync(f.fileno())
		os.replace(tmp,path)
	finally:
		if os.path.exists(tmp):os.unlink(tmp)


def library_mutation(method):
	"""Prevent simultaneous registry/archive mutations by cooperating processes."""
	@wraps(method)
	def locked(self,*args,**kwargs):
		self.directory.mkdir(parents=True,exist_ok=True)
		lock=self.directory/('.'+self.registry.name+'.lock')
		try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
		except FileExistsError as exc:raise ValueError('Library is busy (lock file exists). Close other writers before retrying.') from exc
		try:
			with os.fdopen(fd,'w') as stream:stream.write(str(os.getpid()))
			current=self.registry.read_bytes() if self.registry.exists() else None
			if current!=self.baseline:raise ValueError('Library changed externally. Reload before editing.')
			return method(self,*args,**kwargs)
		finally:lock.unlink(missing_ok=True)
	return locked


class ModelLibrary:
	def __init__(self,registry):
		self.registry=Path(registry).resolve();self.directory=self.registry.parent;self.entries=[];self.baseline=None;self.reload()

	def archive(self,name):
		if not isinstance(name,str) or not name or name in ('.','..') or any(c in name for c in '/\\:') or Path(name).name!=name:raise ValueError('Use a simple model filename.')
		if any(c in name for c in '<>\"|?*') or name.endswith(('.', ' ')) or any(ord(c)<32 for c in name) or name.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]}:raise ValueError('Invalid portable archive filename.')
		if name.casefold()==('.'+self.registry.name+'.lock').casefold():raise ValueError('Reserved lock filename.')
		p=self.directory/name
		if p.resolve().parent!=self.directory or p.name.casefold()==self.registry.name.casefold() or p.resolve()==self.registry or p.is_symlink():raise ValueError('Unsafe archive path or reserved registry name.')
		return p

	def reload(self):
		raw=self.registry.read_bytes() if self.registry.exists() else None
		data=strict_load(raw.decode('utf-8-sig')) if raw is not None else {'version':1,'models':[]}
		if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('models'),list):raise ValueError('Invalid model library registry.')
		seen=set();migrate=False;self.migration_warning=None
		for e in data['models']:
			if not isinstance(e,dict) or not isinstance(e.get('name'),str):raise ValueError('Invalid model entry.')
			p=self.archive(e['path']);key=p.name.casefold()
			if key in seen:raise ValueError('Duplicate archive name in registry.')
			seen.add(key)
			if 'source_path' in e:
				e.setdefault('import_path',e['source_path']);e.pop('source_path');migrate=True
		self.entries=data['models'];self.baseline=raw
		if migrate:
			try:self.migrate_registry()
			except (OSError,ValueError) as exc:self.migration_warning=str(exc)

	@library_mutation
	def migrate_registry(self):
		self.commit(self.entries)

	def commit(self,entries):
		current=self.registry.read_bytes() if self.registry.exists() else None
		if current!=self.baseline:raise ValueError('Library changed externally. Reload before editing.')
		self.directory.mkdir(parents=True,exist_ok=True)
		atomic_write(self.registry,encode({'version':1,'models':entries}));self.entries=entries;self.baseline=self.registry.read_bytes()

	def entry(self,name):
		matches=[e for e in self.entries if e['path']==name or e['name']==name]
		if len(matches)!=1:raise ValueError('Unknown or ambiguous model: '+name)
		return matches[0]

	def read(self,name):return Document.load(self.archive(self.entry(name)['path'])).data

	def info(self,e):
		p=self.archive(e['path']);r={**e,'available':p.is_file(),'valid':False,'type':None,'size':None}
		try:
			d=Document.load(p);r.update(valid=True,type=d.kind(''),size=p.stat().st_size)
		except (OSError,ValueError,TypeError) as exc:r['error']=str(exc)
		return r

	def values(self):
		return {self.archive(e['path']):self.read(e['path']) for e in self.entries if self.info(e)['valid']}

	def export_selected(self,document,pointer,destination,replace=False):
		"""Export independently of registration; never overwrite managed data directly."""
		from json_settings import SETTINGS
		out=Path(destination).resolve()
		if out==SETTINGS.resolve() or out==self.registry or out.parent==self.directory:
			raise ValueError('Choose an export destination outside the Model Library and application settings.')
		if out.exists() and not replace:raise FileExistsError('Output exists: '+str(out))
		document.export_model(pointer,out)
		return out

	def check_selected_archive(self,name,document_path=None):
		"""Protect the open document and application settings from archive replacement."""
		from json_settings import SETTINGS
		dest=self.archive(name).resolve()
		if dest==SETTINGS.resolve() or (document_path and dest==Path(document_path).resolve()):
			raise ValueError('Archive destination must differ from the current document and application settings.')

	def import_file(self,source,name=None,replace=False):
		p=Path(source).resolve();raw=p.read_bytes();Document(strict_load(raw.decode('utf-8-sig')))
		return self.import_bytes(raw,name or p.name,source=p,replace=replace)

	@library_mutation
	def import_bytes(self,raw,name,source=None,replace=False):
		Document(strict_load(raw.decode('utf-8-sig')));dest=self.archive(name)
		# Case-insensitive conflicts are rejected on every OS for portability.
		self.directory.mkdir(parents=True,exist_ok=True)
		matches=[p for p in self.directory.iterdir() if p.name.casefold()==name.casefold()]
		if matches and matches[0].name!=name:raise FileExistsError('Archive filename differs only by case: '+matches[0].name)
		same=source is not None and Path(source).resolve()==dest.resolve()
		if (dest.exists() or any(e['path'].casefold()==name.casefold() for e in self.entries)) and not same and not replace:raise FileExistsError('Model already exists: '+name)
		old=dest.read_bytes() if dest.exists() else None
		if same and old!=raw:raise ValueError('Archived model changed during import.')
		entry={'name':name,'path':name}
		if source is not None and not same:entry['import_path']=str(source)
		elif same:
			previous=next((e for e in self.entries if e['path']==name),{})
			if 'import_path' in previous:entry['import_path']=previous['import_path']
			elif source is not None:entry['import_path']=str(source)
		from datetime import datetime,timezone
		entry['imported_at']=datetime.now(timezone.utc).isoformat()
		entries=[e for e in self.entries if e['path']!=name]+[entry]
		if not same:write_bytes(dest,raw)
		try:self.commit(entries)
		except Exception:
			if not same:
				if old is None:dest.unlink(missing_ok=True)
				else:write_bytes(dest,old)
			raise
		return dest

	@library_mutation
	def remove(self,name,delete=False):
		e=self.entry(name);p=self.archive(e['path']);old=p.read_bytes() if delete and p.exists() else None
		if old is not None:p.unlink()
		try:self.commit([x for x in self.entries if x is not e])
		except Exception:
			if old is not None:write_bytes(p,old)
			raise

	def duplicate(self,name,new):return self.import_file(self.archive(self.entry(name)['path']),new)

	@library_mutation
	def rename(self,name,new):
		e=self.entry(name);p=self.archive(e['path']);dest=self.archive(new)
		if p==dest:return p
		if any(x.name.casefold()==new.casefold() for x in self.directory.iterdir()):raise FileExistsError('Model already exists: '+new)
		p.rename(dest)
		try:self.commit([{**x,'name':new,'path':new} if x is e else x for x in self.entries])
		except Exception:dest.rename(p);raise
		return dest

	def export(self,name,dest,force=False):
		p=self.archive(self.entry(name)['path']);out=Path(dest).resolve();Document.load(p)
		if out==p or out==self.registry:raise ValueError('Choose a different export path.')
		if out.exists() and not force:raise FileExistsError(str(out))
		write_bytes(out,p.read_bytes())
