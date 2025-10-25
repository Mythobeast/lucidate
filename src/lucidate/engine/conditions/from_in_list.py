from lucidate.engine.conditions.abstractcondition import AbstractCondition
from lucidate.engine.dbobs.email_lists import EmailList
from lucidate.engine.util import strip_addy


class SenderInList(AbstractCondition):
	def __init__(self, context, folder, behavior):
		super().__init__(context, folder, behavior)
		self.listkey = self.behavior['listkey']
		self.inlist = []

	def load(self):
		self.inlist = EmailList.get_list(self.context.dbmgr, self.listkey)

	def judge(self, email):
		stripped = strip_addy(email.v['fromaddr'])
		if stripped in self.inlist:
			return True
		return False
