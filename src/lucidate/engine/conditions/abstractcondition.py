import hashlib
import json


class AbstractCondition:
	def __init__(self, context, folder, behavior, children='0|0'):
		self.context = context
		self.folder = folder
		self.behavior = json.loads(behavior)
		self.children = children
		self.hash = None

	def load(self):
		pass

	def judge(self, email):
		pass

	def substitute_condition(self, source_seqid, target_seqid):
		return False

	def calculate_hash(self, context):
		classname = self.__class__.__name__
		if self.hash is None:
			behavior = json.dumps(self.behavior).replace(" ", '')
			hashable = f"{self.folder}:{classname}:{behavior}"
			self.hash = hashlib.sha1(hashable.encode(), usedforsecurity=False).hexdigest()
		return self.hash

	def get_behavior(self):
		return json.dumps(self.behavior)
