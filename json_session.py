"""Transient per-node editing information; never serialized to a document."""
from copy import deepcopy
from pathlib import Path
from dataclasses import dataclass
import json
from itertools import count


@dataclass(eq=False)
class NodeState:
	original: object
	model: str | None
	uid: int
	shape: tuple = ()
	structural: bool = False
	whole: bool = False

	def __eq__(self, other):
		if not isinstance(other,NodeState):return NotImplemented
		return (self.model,self.uid,self.shape,self.structural,self.whole)==(other.model,other.uid,other.shape,other.structural,other.whole) and EditingSession.equal(self.original,other.original)


class EditingSession:
	"""Tuple keys avoid ambiguity with escaped JSON Pointer property names."""
	def __init__(self, value, model_path=None):
		self.nodes = {}
		self.ids = count(1)
		self.seed((), value, model_path)

	@staticmethod
	def children(value):
		if isinstance(value, dict): return value.items()
		if isinstance(value, list): return ((str(i), v) for i, v in enumerate(value))
		return ()

	def seed(self, path, value, model=None, uid=None):
		model = str(Path(model).resolve()) if model else None
		self.nodes[path] = NodeState(deepcopy(value), model, next(self.ids) if uid is None else uid)
		for k, v in self.children(value): self.seed(path+(k,), v, model)
		self.nodes[path].shape = self.shape(path, value)

	def shape(self, path, value):
		if isinstance(value, dict): return tuple(value)
		if isinstance(value, list): return tuple(self.nodes[path+(str(i),)].uid for i in range(len(value)) if path+(str(i),) in self.nodes)
		return ()

	def subtree(self, path):
		return {k[len(path):]: deepcopy(v) for k, v in self.nodes.items() if k[:len(path)] == path}

	def remove(self, path):
		for k in list(self.nodes):
			if k[:len(path)] == path: del self.nodes[k]

	def remap(self, parent, mapping):
		"""Simultaneously remap child prefixes (including nested array descendants)."""
		n = len(parent)
		self.nodes = {parent+(mapping[k[n]],)+k[n+1:] if len(k)>n and k[:n]==parent and k[n] in mapping else k: v for k,v in self.nodes.items()}

	def manual_structure(self, path):
		self.nodes[path].structural = True

	def manual_replace(self, path, old, new):
		"""Preserve reference for matching children; seed newly introduced nodes."""
		state = self.nodes[path]
		if type(old) is type(new) and isinstance(new, (dict,list)):
			before = dict(self.children(old)); after = dict(self.children(new))
			for key in before.keys()-after.keys(): self.remove(path+(key,))
			for key, value in after.items():
				if key in before: self.manual_replace(path+(key,), before[key], value)
				else: self.seed(path+(key,), value)
		else:
			for key,_ in self.children(old): self.remove(path+(key,))
			for key,value in self.children(new): self.seed(path+(key,),value)
		if not self.equal(old,new) and isinstance(new,(dict,list)):
			state.whole = True

	@staticmethod
	def equal(a,b):
		# Python equality alone conflates bool/int/float. JSON representation does not.
		return json.dumps(a,ensure_ascii=False,allow_nan=True) == json.dumps(b,ensure_ascii=False,allow_nan=True)

	def modified(self,path,value):
		s = self.nodes.get(path)
		if s is None:return False
		if type(s.original) is not type(value):return True
		if not isinstance(value,(dict,list)) or s.whole:return not self.equal(s.original,value)
		return s.structural and self.shape(path,value)!=s.shape and not self.equal(s.original,value)

	def duplicate(self,path,records):
		self.remove(path)
		for suffix,state in records.items():self.nodes[path+suffix]=deepcopy(state)
		self.nodes[path].uid=next(self.ids)

	def reset(self,path):
		s=self.nodes[path];value=deepcopy(s.original);self.remove(path);self.seed(path,value,s.model,s.uid)
		return value
