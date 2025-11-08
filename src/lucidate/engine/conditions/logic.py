import hashlib

from lucidate.engine.dbobs.condition import Condition
from lucidate.engine.conditions.abstractcondition import AbstractCondition


class Always(AbstractCondition):
	def judge(self, email):
		return True


class Never(AbstractCondition):
	def judge(self, email):
		return False


class OrBranch(AbstractCondition):
	def __init__(self, context, folder, behavior, children):
		super().__init__(context, folder, behavior, children)
		self.subs = self.behavior['subs']
		self.subconditions = None

	def load(self):
		self.subconditions = []
		self.children = [0]
		self.children.extend(self.subs)
		self.children.append(0)
		for sub in self.subs:
			found = Condition.select_objects(self.context.dbmgr, sqlwhere=f'seqid={sub}')
			if len(found) == 0:
				raise ValueError(f'No conditions found for sub condition {sub}')
			onecond = found[0]
			onecond.load(self.context)
			self.subconditions.append(onecond)

	def substitute_condition(self, source_seqid, target_seqid):
		if source_seqid in self.subs:
			self.subs.remove(source_seqid)
			self.subs.add(target_seqid)
			return True
		return False

	def judge(self, email):
		for sub in self.subconditions:
			if sub.judge(email):
				return True
		return False

	def calculate_hash(self, context):
		classname = self.__class__.__name__
		if self.hash is None:
			self.load()
			hashlist = []
			for sub in self.subconditions:
				hashlist.append(sub.calculate_hash(context))
			hashliststr = ":".join(hashlist)
			hashable = f"{self.folder}:{classname}:{hashliststr}"
			self.hash = hashlib.sha1(hashable.encode(), usedforsecurity=False).hexdigest()
		return self.hash


class AndBranch(AbstractCondition):
	def __init__(self, context, folder, behavior):
		super().__init__(context, folder, behavior)
		self.subs = self.behavior['subs']
		self.subconditions = None

	def load(self):
		self.subconditions = []
		for sub in self.subs:
			found = Condition.select_objects(self.context.dbmgr, sqlwhere=f'seqid={sub}')
			if len(found) == 0:
				raise ValueError(f'No conditions found for sub condition {sub}')
			cw = Condition(v=found[0].v)
			cw.load()
			self.subconditions.append(cw)

	def substitute_condition(self, source_seqid, target_seqid):
		if source_seqid in self.subs:
			self.subs.remove(source_seqid)
			self.subs.add(target_seqid)
			return True
		return False


	def judge(self, email):
		for sub in self.subconditions:
			if not sub.judge(email):
				return False
		return True

	def calculate_hash(self, context):
		classname = self.__class__.__name__
		if self.hash is None:
			self.load()
			hashlist = []
			for sub in self.subconditions:
				hashlist.append(sub.calculate_hash(context))
			hashliststr = ":".join(hashlist)
			hashable = f"{self.folder}:{classname}:{hashliststr}"
			self.hash = hashlib.sha1(hashable.encode(), usedforsecurity=False).hexdigest()
		return self.hash