

from unittest import TestCase
from unittest.mock import Mock

from lucidate.engine.dbobs.condition import Condition


class TestAbstractCondition(TestCase):

	def test_load(self, context):
		parts = self.v_handler.split('.')
		classname = parts.pop()
		module = importlib.import_module('.'.join(parts))
		handlerclass = module.__getattribute__(classname)
		self.handler = handlerclass(context, self.v_folder_fqn, self.v_behavior, self.v_children)
		self.handler.load()

	def test_build_from_json(self):
		test_rule = Mock()
		test_rule.v_folder_fqn = 'folder_fqn'
		test_rule.v_seqid = 99

		test_json = {'lineage': "{}",'handler':'faux.handler',
		             'description':"nothing" ,
		             'behavior': "{}",
		             'children': '0|0'}
		testee = Condition()
		mocktext = Mock()
		mocktext.dbmgr = Mock()
		testee.load_by_dimensions = Mock(return_value=None)
		testee.v['seqid'] = 100
		testee.build_from_json(mocktext, test_json, test_rule)
		self.assertEqual(testee.v_folder_fqn, 'folder_fqn')
		self.assertEqual(testee.v_rule_id, 99)
		self.assertEqual(testee.v_lineage, '{}')
		self.assertEqual(testee.v_handler, 'faux.handler')
		self.assertEqual(testee.v_description, 'nothing')
		self.assertEqual(testee.v_behavior, '{}')
		self.assertEqual(testee.v_children, '0|0')


	def test_scan_for_dupes(self, context):
		rows = self.select(context.dbmgr, sqlorderby="folder_fqn,handler,behavior")
		base_seqid = None
		fqn = None
		handler = None
		behavior = None
		del_list = []
		for row in rows:
			this_fqn = row[1]
			this_handler = row[4]
			this_behavior = row[6]
			if this_fqn != fqn or this_handler != handler or this_behavior != behavior:
				base_seqid = row[0]
				fqn = this_fqn
				handler = this_handler
				behavior = this_behavior
				continue
			this_seqid = row[0]
			found = AbstractRuleOb.select_objects(context.dbmgr, sqlwhere="head_condition=?",
			                                      params=[this_seqid])
			for updateme in found:
				updateme['head_condition'] = base_seqid
				updateme.store(context.dbmgr)
			found = ConditionWrapperOb.select_objects(context.dbmgr, sqlwhere="? in children",
			                                          params=[f"|{this_seqid}|"])
			for updateme in found:
				updateme.load(context)
				updateme.substitute_condition(this_seqid, base_seqid)
				updateme.store(context.dbmgr)
			del_list.append(str(this_seqid))

		del_str = "','".join(del_list)
		sql = f"delete from {self.fqn} where seqid in ['{del_str}']"
		context.dbmgr.execute(sql)
