from lucidate.engine.actions.abstractaction import AbstractAction


class NoOp(AbstractAction):
	def enact(self, email):
		return False

class StopProcess(AbstractAction):
	def enact(self, email):
		return True