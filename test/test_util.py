import unittest
from datetime import datetime

import pytz
from lucidate.engine.cleanup_db import remove_unused_actions
from lucidate.engine.dbobs.action import get_noop, Action

from lucidate.engine.util import interpret_datetime
from test_context import get_config


class TestUtil(unittest.TestCase):
	def test_interpret_duration(self):
		test_values = [ '1 year', '2 months', '3 days',
		                '2 hours', '10 minutes', '60 seconds']
		return_values = [2 * 86400 * 365, 2 * 86400 * 30, 3 * 86400,2 * 3600, 600, 60]
		for itr in range(len(test_values)):
			self.assertEqual(interpret_datetime(test_values[itr]), return_values[itr])



	def test_remove_unused_actions(self):
		context = get_config()
		noop = get_noop(context)

		test_action = Action()
		handler = "lucidate.engine.actions.logic.StopProcess"
		behavior = "{}"
		test_action.v['handler'] = handler
		test_action.v['behavior'] = behavior
		test_action.v['description'] = f"Test_action"
		test_action.v['hash'] = Action.calculate_hash(handler, behavior)
		test_action.store(context.dbmgr)

		found_action = Action.find(context.dbmgr, "lucidate.engine.actions.logic.StopProcess", "{}")
		self.assertIsNotNone(found_action)
		self.assertEqual(found_action.v['description'], test_action.v['description'])

		remove_unused_actions(context.dbmgr)

		found_action = Action.find(context.dbmgr, "lucidate.engine.actions.logic.StopProcess", "{}")
		self.assertIsNone(found_action)

		test_noop = Action.find(context.dbmgr, "lucidate.engine.actions.logic.NoOp", "{}")
		self.assertIsNotNone(test_noop)


	def test_interpret_datetime(self):

		example = "Fri, 19 Sep 2025 19:40:05 +0000"
		compareto = datetime(year=2025, month=9, day=19, hour=19, minute=40, second=5, tzinfo=pytz.utc)
		result = interpret_datetime(example)
		self.assertEqual(result, compareto)



