import json

from lucidate.engine.conditions.abstractcondition import AbstractCondition
from lucidate.engine.util import strip_addy


class FromFilter(AbstractCondition):
	def __init__(self, context, folder, behavior):
		super().__init__(context, folder, behavior)
		self.emaillist = self.behavior['emaillist']

	def load(self):
		if 'fromfile' in self.behavior:
			with open(self.behavior['fromfile']) as f:
				self.emaillist = json.load(f)

	def judge(self, email):
		h_from = strip_addy(email.get('from'))
		if h_from in self.emaillist:
			return True
		return False



