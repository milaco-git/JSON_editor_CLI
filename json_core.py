"""Generic JSON document model. No GUI or framework dependencies."""
from __future__ import annotations

import copy
import json
import math
import os
import tempfile
from pathlib import Path

from json_session import EditingSession

VERSION = '1.1.0'

NATIVE_TYPES = ('object', 'array', 'string', 'int', 'float', 'boolean', 'null')
TYPES = NATIVE_TYPES


def native_type(value):
	return {dict: 'object', list: 'array', str: 'string', int: 'int', float: 'float', bool: 'boolean', type(None): 'null'}[type(value)]


def strict_load(text):
	"""Reject non-standard constants, duplicate keys and non-finite numbers."""
	def pairs(items):
		result = {}
		for key, value in items:
			if key in result:
				raise ValueError(f'Duplicate JSON key: {key!r}')
			result[key] = value
		return result
	def reject(value):
		raise ValueError(f'Invalid JSON constant: {value}')
	value = json.loads(text, object_pairs_hook=pairs, parse_constant=reject)
	json.dumps(value, allow_nan=False, ensure_ascii=False)
	return value


def encode(value, indent=4):
	return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=indent) + '\n'


def pointer(parts):
	return ''.join('/' + str(part).replace('~', '~0').replace('/', '~1') for part in parts)


def parts(path):
	if path == '':
		return ()
	if not isinstance(path, str) or not path.startswith('/'):
		raise ValueError('Use a JSON Pointer: /property/0, or empty string for root.')
	import re
	result = path[1:].split('/')
	if any(re.search(r'~(?![01])', part) for part in result):
		raise ValueError('Invalid JSON Pointer escape.')
	return tuple(part.replace('~1', '/').replace('~0', '~') for part in result)


def index(token, length, append=False):
	if append and token == '-':
		return length
	if not token.isascii() or not token.isdigit() or (len(token) > 1 and token[0] == '0'):
		raise ValueError(f'Invalid array index: {token}')
	num = int(token)
	if num >= length + int(append):
		raise IndexError(f'Array index out of range: {token}')
	return num


def atomic_write(path, text):
	path = Path(path)
	if not path.parent.is_dir():
		raise FileNotFoundError(f'Directory not found: {path.parent}')
	fd, temp = tempfile.mkstemp(prefix='.' + path.name + '.', suffix='.tmp', dir=path.parent)
	try:
		with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
			stream.write(text)
			stream.flush()
			os.fsync(stream.fileno())
		os.replace(temp, path)
	finally:
		if os.path.exists(temp):
			os.unlink(temp)


def default_value(kind):
	return {'object': {}, 'array': [], 'string': '', 'int': 0, 'float': 0.0, 'boolean': False, 'null': None}[kind]


class Document:
	"""Standard JSON document, with transactional edits and independent model copies."""
	def __init__(self, value=None, path=None, model_path=None):
		self.data = copy.deepcopy(value)
		self.path = Path(path).absolute() if path is not None else None
		self.undo_stack = []
		self.redo_stack = []
		self.validate()
		self.saved = self.snapshot()
		self.session = EditingSession(self.data, model_path)

	@classmethod
	def load(cls, path):
		path = Path(path).absolute()
		return cls(strict_load(path.read_text(encoding='utf-8-sig')), path)

	def snapshot(self):
		return copy.deepcopy(self.data)

	@property
	def dirty(self):
		return encode(self.data) != encode(self.saved)

	def get(self, path):
		value = self.data
		for token in parts(path):
			if isinstance(value, dict):
				value = value[token]
			elif isinstance(value, list):
				value = value[index(token, len(value))]
			else:
				raise ValueError(f'Cannot descend into scalar: {path}')
		return value

	def kind(self, path):
		return native_type(self.get(path))

	def validation_report(self, path=''):
		"""Map each pointer in a subtree to None (valid) or an error message.

			A container is valid only when all its descendants are valid.
		"""
		report = {}
		def check(v, p):
			error = None
			try:
				kind = native_type(v)
				if kind == 'object':
					for k, child in v.items():
						if type(k) is not str:
							error = 'Object keys must be strings.'
							continue
						cp = pointer(parts(p) + (k,))
						if not check(child, cp) and error is None:
							error = f'Invalid descendant: {cp}'
				elif kind == 'array':
					for i, child in enumerate(v):
						cp = pointer(parts(p) + (str(i),))
						if not check(child, cp) and error is None:
							error = f'Invalid descendant: {cp}'
				elif kind == 'float' and not math.isfinite(v):
					error = 'JSON numbers must be finite.'
				if kind not in ('object', 'array'):
					encode(v).encode('utf-8')
				if kind == 'object':
					for k in v:
						if isinstance(k, str): k.encode('utf-8')
			except (ValueError, TypeError, KeyError, UnicodeError) as exc:
				error = str(exc)
			report[p] = error
			return error is None
		check(self.get(path), path)
		return report

	def validate(self):
		report = self.validation_report()
		if report[''] is not None:
			p, error = next((p, e) for p, e in report.items() if e is not None)
			raise ValueError(f'{p or "(root)"}: {error}')
		encode(self.data)

	def _state(self):
		return self.snapshot(), copy.deepcopy(self.session.nodes)

	def _restore_state(self, state):
		self.data, self.session.nodes = state

	def _change(self, operation):
		old = self._state()
		try:
			result = operation()
			self.validate()
		except Exception:
			self._restore_state(old)
			raise
		if encode(old[0]) != encode(self.data) or old[1] != self.session.nodes:
			self.undo_stack.append(old)
			self.undo_stack = self.undo_stack[-100:]
			self.redo_stack.clear()
		return result

	def undo(self):
		if self.undo_stack:
			self.redo_stack.append(self._state())
			self._restore_state(self.undo_stack.pop())

	def redo(self):
		if self.redo_stack:
			self.undo_stack.append(self._state())
			self._restore_state(self.redo_stack.pop())

	def model_path(self, path):
		return self.session.nodes[parts(path)].model

	def original_value(self, path):
		return copy.deepcopy(self.session.nodes[parts(path)].original)

	def modified(self, path):
		return self.session.modified(parts(path), self.get(path))

	def clear_model_reference(self, path):
		seq = parts(path); self.get(path)
		def operation():
			for key,state in self.session.nodes.items():
				if key[:len(seq)] == seq: state.model = None
			return path
		return self._change(operation)

	def restore_original(self, path):
		return self.replace(path, self.original_value(path), restore=True)

	def replace(self, path, value, model_path=None, restore=False):
		previous = self.get(path)
		def operation():
			seq = parts(path)
			if not seq:
				self.data = copy.deepcopy(value)
			else:
				parent = self.get(pointer(seq[:-1]))
				key = seq[-1] if isinstance(parent, dict) else index(seq[-1], len(parent))
				parent[key] = copy.deepcopy(value)
			if restore:
				self.session.reset(seq)
			elif model_path is not None:
				uid=self.session.nodes[seq].uid;self.session.remove(seq);self.session.seed(seq,value,model_path,uid)
			else:self.session.manual_replace(seq,previous,value)
			return path
		return self._change(operation)

	def add(self, parent, name, value, model_path=None, records=None):
		def operation():
			container = self.get(parent)
			if isinstance(container, dict):
				if type(name) is not str: raise ValueError('Property name must be a string.')
				if name in container: raise ValueError(f'Property already exists: {name!r}')
				container[name] = copy.deepcopy(value)
				token = name
			elif isinstance(container, list):
				pos = index(str(name), len(container), append=True)
				self.session.remap(parts(parent), {str(i):str(i+1) for i in range(pos,len(container))})
				container.insert(pos, copy.deepcopy(value))
				token = str(pos)
			else:
				raise ValueError('Selected node is not an object or array.')
			seq=parts(parent)+(token,)
			if records is not None:self.session.duplicate(seq,records)
			else:self.session.seed(seq,value,model_path)
			# Insertion changes the direct parent, regardless of the new node's origin.
			self.session.manual_structure(parts(parent))
			return pointer(seq)
		return self._change(operation)

	def delete(self, path):
		seq = parts(path)
		if not seq: raise ValueError('Cannot delete document root.')
		parent = pointer(seq[:-1])
		def operation():
			container = self.get(parent)
			self.session.remove(seq)
			if isinstance(container, dict): del container[seq[-1]]
			elif isinstance(container, list):
				pos=index(seq[-1],len(container));del container[pos]
				self.session.remap(seq[:-1],{str(i):str(i-1) for i in range(pos+1,len(container)+1)})
			else: raise ValueError('Cannot delete a child of a scalar.')
			self.session.manual_structure(seq[:-1])
		self._change(operation)
		return parent

	def rename(self, path, name):
		seq = parts(path)
		if not seq: raise ValueError('Cannot rename root.')
		self.get(path)
		parent = pointer(seq[:-1])
		def operation():
			container = self.get(parent)
			if not isinstance(container,dict): raise ValueError('Only object properties can be renamed.')
			if name != seq[-1] and name in container: raise ValueError('Property already exists.')
			items = [(name if k == seq[-1] else k,v) for k,v in container.items()]
			container.clear()
			container.update(items)
			if name!=seq[-1]:self.session.remap(seq[:-1],{seq[-1]:name});self.session.manual_structure(seq[:-1])
			return pointer(seq[:-1]+(name,))
		return self._change(operation)

	def move(self, path, offset):
		seq = parts(path)
		if not seq: return path
		self.get(path)
		parent = pointer(seq[:-1])
		def operation():
			container = self.get(parent)
			keys = list(container) if isinstance(container,dict) else list(range(len(container)))
			pos = keys.index(seq[-1]) if isinstance(container,dict) else index(seq[-1],len(container))
			other = pos + offset
			if not 0 <= other < len(keys): return path
			if isinstance(container,dict):
				keys[pos],keys[other] = keys[other],keys[pos]
				items = [(k,container[k]) for k in keys]
				container.clear(); container.update(items)
				self.session.manual_structure(seq[:-1])
				return path
			container[pos],container[other] = container[other],container[pos]
			self.session.remap(seq[:-1],{str(pos):str(other),str(other):str(pos)});self.session.manual_structure(seq[:-1])
			return pointer(seq[:-1]+(str(other),))
		return self._change(operation)

	def insert_model(self, parent, name, model, model_path=None):
		return self.add(parent, name, model, model_path=model_path)

	def export_model(self, path, destination):
		if self.path and Path(destination).resolve() == self.path.resolve():
			raise ValueError('Model destination must differ from the current document.')
		atomic_write(destination, encode(self.get(path)))

	def save(self, path=None):
		path = Path(path).absolute() if path is not None else self.path
		if path is None: raise ValueError('No output path selected.')
		self.validate()
		atomic_write(path, encode(self.data))
		self.path = path
		self.saved = self.snapshot()
		return path


def node_text(doc, path):
	"""Copy a named property with its key; array elements and root as values."""
	v=doc.get(path);seq=parts(path)
	if seq and isinstance(doc.get(pointer(seq[:-1])),dict):v={seq[-1]:v}
	return encode(v)


def walk(doc,path=''):
	v=doc.get(path);yield path,v
	if isinstance(v,(dict,list)):
		for key in (v if isinstance(v,dict) else range(len(v))):yield from walk(doc,pointer(parts(path)+(str(key),)))


def duplicate_node(doc,path,name=None):
	seq=parts(path)
	if not seq:raise ValueError('Cannot duplicate root.')
	parent=pointer(seq[:-1]);v=doc.get(parent)
	if isinstance(v,list):name=str(int(seq[-1])+1)
	elif name is None:
		base=seq[-1]+'_copy';name=base;i=2
		while name in v:name=base+'_'+str(i);i+=1
	return doc.add(parent,name,doc.get(path),records=doc.session.subtree(seq))
