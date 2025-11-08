from datetime import datetime, timezone

from lucidate.engine.conditions.abstractcondition import AbstractCondition
from lucidate.engine.util import interpret_datetime, interpret_duration


class IsExpired(AbstractCondition):

	def __init__(self, context, folder, behavior):
		super().__init__(context, folder, behavior)
		self.max_age = interpret_duration(self.behavior['max_age'])

	def judge(self, email):
		now = datetime.now(tz=timezone('UTC'))
		stripped = interpret_datetime(email.v['sent_date'])
		age = now - stripped

		if age > self.max_age:
			return True

		return False
