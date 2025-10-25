from lucidate.context import Context
from lucidate.engine.dbobs.action import NOOP_HASH
from lucidate.engine.dbobs.actionlink import ActionLinkOb, ActionLink
from lucidate.engine.dbobs.condition import ConditionWrapperOb, Condition


def remove_unused_actions(dbmgr):
	sql = """select a.seqid, a.hash from lucidate_action a
		left outer join lucidate_actionlink al1 on a.hash=al1.action_hash
		where al1.action_hash is Null;"""
	response = dbmgr.fetch(sql)
	for row in response:
		if row[1] == NOOP_HASH:
			continue
		dbmgr.execute("delete from lucidate_action where seqid=?", [row[0]])


def delete_rule(context, rule):
	rule_id = rule.v_seqid
	conditions = ConditionWrapperOb.select_objects(context.dbmgr, sqlwhere='rule_id = ?', params=[rule_id])
	actionlinks = ActionLinkOb.select_objects(context.dbmgr, sqlwhere='rule_id = ?', params=[rule_id])
	for condition in conditions:
		trucond = Condition(v=condition.v)
		trucond.delete(context.dbmgr)
	for actionlink in actionlinks:
		trueact = ActionLink(v=actionlink.v)
		trueact.delete(context.dbmgr)
	remove_unused_actions(context.dbmgr)


def main():
	context = Context("/Users/robertrapplean/workspace/lucidate/lucid.cfg")
	context.initialize()

	sql = ("select c.seqid from lucidate_condition c "
	       " full outer join lucidate_rule r on r.seqid = c.rule_id "
	       " where r.seqid is null ")
	result= context.dbmgr.fetch(sql)

	delsql = "delete from lucidate_condition where seqid=?"

	for row in result:
		context.dbmgr.execute(delsql, row)


	sql = ("select a.seqid from lucidate_actionlink a "
	       " full outer join lucidate_rule r on r.seqid = a.rule_id "
	       " where r.seqid is null ")
	result= context.dbmgr.fetch(sql)

	delsql = "delete from lucidate_action where seqid=?"

	for row in result:
		context.dbmgr.execute(delsql, row)



if __name__ == "__main__":
	main()

