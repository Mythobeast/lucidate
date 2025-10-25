from lucidate.engine.actions.abstractaction import AbstractAction


class MoveAction(AbstractAction):

	def __init__(self, context, behavior):
		super().__init__(context, behavior)
		self.source = self.behavior['source']
		self.target = self.behavior['target']
		self.terminate = self.behavior.get('terminate', True)

	def enact(self, email):
		self.context.logger.info(f"Moving email from {email.v['fromaddr']} from {self.source} to {self.target}")
		starting_labels = self.context.mailserver.fetch_labelset(email.uid)
		self.context.logger.debug(f"{starting_labels=}")
		self.context.mailserver.add_label(email.uid, self.target)
		self.context.mailserver.remove_label(email.uid, self.source)
		ending_labels = self.context.mailserver.fetch_labelset(email.uid)
		self.context.logger.debug(f"{ending_labels=}")
		return self.terminate

