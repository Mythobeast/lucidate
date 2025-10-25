from lucidate.engine.dbobs.condition import Condition
from lucidate.engine.conditions.abstractcondition import AbstractCondition


class Always(AbstractCondition):
	def judge(self, email):
		return True


class Never(AbstractCondition):
	def judge(self, email):
		return False


class OrBranch(AbstractCondition):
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
			onecond = found[0]
			onecond.load(self.context)
			self.subconditions.append(onecond)

	def judge(self, email):
		for sub in self.subconditions:
			if sub.judge(email):
				return True
		return False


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

	def judge(self, context, email):
		for sub in self.subconditions:
			if not sub.judge(context, email):
				return False
		return True
