import hashlib
import json


class AbstractAction:
	def __init__(self, context, behavior):
		self.context = context
		self.hash = None
		if len(behavior) == 0:
			self.behavior = dict()
		else:
			try:
				self.behavior = json.loads(behavior)
			except:
				raise ValueError(f"Failed to load behavior: {behavior}")
		if 'terminate' in self.behavior:
			self.terminate = self.behavior['terminate']
		else:
			self.terminate = False

	def load(self):
		pass

	def enact(self, email):
		return self.terminate

	def calculate_hash(self, context):
		classname = self.__class__.__name__
		if self.hash is None:
			behavior = json.dumps(self.behavior).replace(" ", '')
			hashable = f"{classname}:{behavior}"
			self.hash = hashlib.sha1(hashable.encode(), usedforsecurity=False).hexdigest()
		return self.hash
