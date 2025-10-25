import unittest

from engine.cleanup_db import delete_rule
from engine.dbobs import condition
from engine.dbobs.mailfolder import MailFolder
from engine.dbobs.rule import AbstractRuleOb
from engine.rules.add_moveto import assure_moveto_target
from test_context import get_config


class TestGenerators(unittest.TestCase):


	def test_addto(self):
		context = get_config()
		dbmgr = context.dbmgr
		context.folders =  dict()
		context.folders['INBOX'] = MailFolder(v={"fqn":'INBOX', "priority": "1",
				"haschildren": 0, "separator": "/"})

		# Erase unshared rules, conditions, and actions
		testrules = AbstractRuleOb.select_objects(dbmgr, sqlwhere = "folder_fqn='add_to/Testfolder'")
		for onerule in testrules:
			delete_rule(context, onerule)

		# Erase unshared rules, conditions, and actions
		testrules = AbstractRuleOb.select_objects(dbmgr, sqlwhere = "folder_fqn='INBOX'")
		for onerule in testrules:
			delete_rule(context, onerule)

		select_rules_for_box = "select seqid, head_condition, name from main.lucidate_rule where folder_fqn=?"
		select_inbox_rule = "select seqid, head_condition from main.lucidate_rule where folder_fqn='INBOX' and name='Move email to Testfolder'"
		select_condition_sql= "select folder_fqn, rule_id, lineage, handler, behavior from main.lucidate_condition where seqid=?"
		select_actlink_sql= "select folder_fqn, ordinal, action_hash from lucidate_actionlink where rule_id=? and bias=?"
		select_act_sql = "select handler, behavior from main.lucidate_action where hash=?"


		source = MailFolder()
		source.v['fqn'] = 'add_to/Testfolder'
		target = MailFolder()
		target.v['fqn'] = 'Testfolder'

		assure_moveto_target(context, source, target)

		inboxrules = dbmgr.fetch(select_inbox_rule)
		self.assertEqual(1, len(inboxrules))
		inboxrule = inboxrules[0]
		inbox_condition = dbmgr.fetch(select_condition_sql, [inboxrule[1]])
		inbox_condition = inbox_condition[0]
		self.assertEqual(inbox_condition[0], 'INBOX')
		self.assertEqual(inbox_condition[1], inboxrule[0])
		self.assertEqual(inbox_condition[2], '0')
		self.assertEqual(inbox_condition[3], 'lucidate.engine.conditions.from_in_list.SenderInList')
		self.assertEqual(inbox_condition[4], '{"listkey":"testfolder"}')

		success_link = dbmgr.fetch(select_actlink_sql, [inboxrule[0], 'success'])
		self.assertEqual(len(success_link), 1)
		success_link = success_link[0]
		self.assertEqual(success_link[0], 'INBOX')
		self.assertEqual(success_link[1], '0')
		success_act = dbmgr.fetch(select_act_sql, [success_link[2]])
		self.assertEqual(len(success_act), 1)
		success_act = success_act[0]
		self.assertEqual(success_act[0], 'lucidate.engine.actions.moveaction.MoveAction')
		self.assertEqual(success_act[1], '{"source": "INBOX", "target": "Testfolder"}')

		fail_link = dbmgr.fetch(select_actlink_sql, [inboxrule[0], 'fail'])
		self.assertEqual(len(fail_link), 1)
		fail_link = fail_link[0]
		self.assertEqual(fail_link[0], 'INBOX')
		self.assertEqual(fail_link[1], '0')

		fail_act = dbmgr.fetch(select_act_sql, [fail_link[2]])
		self.assertEqual(len(fail_act), 1)
		fail_act = fail_act[0]
		self.assertEqual(fail_act[0], 'lucidate.engine.actions.logic.NoOp')
		self.assertEqual(fail_act[1], '{}')

		test_rules = dbmgr.fetch(select_rules_for_box, [source.v_fqn])
		self.assertEqual(len(test_rules), 2)

		add_rule = None
		move_rule = None
		for rule in test_rules:
			if rule[2] == 'Add email to list testfolder':
				add_rule = rule
				self.assert_rule(dbmgr, add_rule, 'add_to/Testfolder', '0',
					'lucidate.engine.conditions.logic.Always', '{}',
					'lucidate.engine.actions.addtolist.AddToList', '{"listkey":"testfolder"}',
					'lucidate.engine.actions.logic.NoOp', '{}')
			if rule[2] == 'Move email to Testfolder':
				move_rule = rule
				self.assert_rule(dbmgr, add_rule, 'add_to/Testfolder', '0',
					'lucidate.engine.conditions.logic.Always', '{}',
					'lucidate.engine.actions.addtolist.AddToList', '{"listkey":"testfolder"}',
					'lucidate.engine.actions.logic.NoOp', '{}')
		self.assertIsNotNone(add_rule)
		self.assertIsNotNone(move_rule)


	def assert_rule(self, dbmgr, rule, box_name, cond_lineage, cond_handler, cond_behavior,
					success_handler, success_behavior, fail_handler, fail_behavior):
		select_condition_sql= "select folder_fqn, rule_id, lineage, handler, behavior from main.lucidate_condition where seqid=?"
		select_actlink_sql= "select folder_fqn, ordinal, action_hash from lucidate_actionlink where rule_id=? and bias=?"
		select_act_sql = "select handler, behavior from main.lucidate_action where hash=?"

		inbox_condition = dbmgr.fetch(select_condition_sql, [rule[1]])
		inbox_condition = inbox_condition[0]
		self.assertEqual(inbox_condition[0], box_name)
		self.assertEqual(inbox_condition[1], rule[0])
		self.assertEqual(inbox_condition[2], '0')
		self.assertEqual(inbox_condition[3], cond_handler)
		self.assertEqual(inbox_condition[4], cond_behavior)
	
		success_link = dbmgr.fetch(select_actlink_sql, [rule[0], 'success'])
		self.assertEqual(len(success_link), 1)
		success_link = success_link[0]
		self.assertEqual(success_link[0], box_name)
		self.assertEqual(success_link[1], '0')
		success_act = dbmgr.fetch(select_act_sql, [success_link[2]])
		self.assertEqual(len(success_act), 1)
		success_act = success_act[0]
		self.assertEqual(success_act[0], success_handler)
		self.assertEqual(success_act[1], success_behavior)
	
		fail_link = dbmgr.fetch(select_actlink_sql, [rule[0], 'fail'])
		self.assertEqual(len(fail_link), 1)
		fail_link = fail_link[0]
		self.assertEqual(fail_link[0], box_name)
		self.assertEqual(fail_link[1], '0')
		fail_act = dbmgr.fetch(select_act_sql, [fail_link[2]])
		self.assertEqual(len(fail_act), 1)
		fail_act = fail_act[0]
		self.assertEqual(fail_act[0], fail_handler)
		self.assertEqual(fail_act[1], fail_behavior)
	
