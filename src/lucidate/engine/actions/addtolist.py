
from lucidate.engine.actions.abstractaction import AbstractAction
from lucidate.engine.dbobs.email_lists import EmailList
from lucidate.engine.util import strip_addy


class AddToList(AbstractAction):
	def __init__(self, context, behavior):
		super().__init__(context, behavior)
		self.listkey = self.behavior['listkey']
		self.terminate = self.behavior.get('terminate', False)

	def enact(self, email):
		from_addy = strip_addy(email.v['fromaddr'])
		self.context.logger.info(f'Adding {from_addy} to list {self.listkey}')
		EmailList.add(self.context.dbmgr, self.listkey, from_addy)
		return self.terminate

