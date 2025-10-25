import unittest


from engine.cleanup_db import remove_unused_actions
from engine.dbobs.action import get_noop, Action
from test_context import get_config


class TestUtil(unittest.TestCase):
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

