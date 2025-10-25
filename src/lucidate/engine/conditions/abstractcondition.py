import json


class AbstractCondition:
	def __init__(self, context, folder, behavior):
		self.context = context
		self.folder = folder
		self.behavior = json.loads(behavior)

	def load(self):
		pass

	def judge(self, email):
		pass
