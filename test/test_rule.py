import unittest
from unittest.mock import Mock, patch

from lucidate.engine.dbobs.condition import Condition

from lucidate.engine.dbobs import rule
from thaumic.base.sqlrow import SQLRow
from thaumic.base.tablespec import TableSpec


class MyTestCase(unittest.TestCase):
	def setUp(self):
		self.testee = rule.AbstractRule()
		self.testee.v['folder_fqn'] = 'test_folder'
		self.testee.v['name'] = 'test_rule'
		self.testee.condition = Condition()
		self.testee.onsuccess = [1]
		self.testee.onfail = [1]

	def test_init(self):
		self.assertEqual(True, False)  # add assertion here

	def test_handle(self):
		self.assertEqual(True, False)  # add assertion here


	def test_validate(self):

		# doesn't throw exception
		self.testee.validate_rule()

		self.testee.condition = None
		self.assertRaises(ValueError, self.testee.validate_rule)

		self.testee.condition = Condition()
		self.testee.onsuccess = None
		self.assertRaises(ValueError, self.testee.validate_rule)

		self.testee.onsuccess = []
		self.assertRaises(ValueError, self.testee.validate_rule)

		self.testee.onsuccess = [1]
		self.testee.onfail = None
		self.assertRaises(ValueError, self.testee.validate_rule)

		self.testee.onfail = []
		self.assertRaises(ValueError, self.testee.validate_rule)


	def test_load(self):

		self.testee.context = "nope"
		self.testee.load("yup")
		self.assertEqual(self.testee.context, "nope")
		self.testee.onsuccess = None

		fauxcontext = Mock()
		self.testee.load(fauxcontext)
		self.assertEqual(self.testee.context, fauxcontext)
		fauxcontext.logger.debug.assert_called_once()
		rule.ConditionWrapperOb.select_objects = Mock(return_value=[])

		self.testee.load(fauxcontext)
		self.assertIsNone(self.testee.condition)
		self.testee.v['thaum_update_ts'] = '2025-11-01T06:07:06.987988+00:00'
		ts = TableSpec( schemaname='test', tablename='test', fieldlist=[])
		condition = SQLRow(tablespec=ts)
		condition.v = {'seqid': 1, 'folder_fqn': 'add_to/Ads', 'rule_id': 1, 'lineage': 0,
		               'handler': 'lucidate.engine.conditions.logic.Always', 'description': 'always', 'behavior': '{}',
		               'children': '0|0', 'thaum_update_ts': '2025-11-02T06:07:06.987988+00:00'}
		rule.ConditionWrapperOb.select_objects = Mock(return_value=[condition])

		fauxcondition = Condition()
		fauxcondition.v=condition.v

		with patch('lucidate.engine.dbobs.condition.Condition') as mock_condition:
			mock_condition.return_value = fauxcondition
			self.testee.load(fauxcontext)

		if self.condition.v_thaum_update_ts > self.v_thaum_update_ts:
			self.v['thaum_update_ts'] = self.condition.v_thaum_update_ts

		self.onsuccess = []
		self.onfail = []

		actions = ActionLink().select_objects(context.dbmgr,
		    sqlwhere=f"folder_fqn=? and rule_id=?", sqlorderby="ordinal",
		    params=[self.v_folder_fqn, self.v_seqid])
		if len(actions) == 0:
			return

		for action in actions:
			newaction = ActionLink(v=action.v)
			if newaction.v_thaum_update_ts > self.v_thaum_update_ts:
				self.v['thaum_update_ts'] = newaction.v_thaum_update_ts

			if newaction.v_bias == 'success':
				self.onsuccess.append(newaction)
			else:
				self.onfail.append(newaction)

		self.onsuccess.sort(key=lambda x: x.v_ordinal)
		self.onfail.sort(key=lambda x: x.v_ordinal)
		for action in self.onsuccess:
			action.load(context)
		for action in self.onfail:
			action.load(context)



if __name__ == '__main__':
	unittest.main()
