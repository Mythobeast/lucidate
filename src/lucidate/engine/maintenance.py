import sys

from lucidate.context import Context
from lucidate.engine.dbobs.action import ActionOb
from lucidate.engine.dbobs.condition import ConditionWrapperOb
from lucidate.engine.dbobs.rule import AbstractRuleOb, AbstractRule


def scan_for_dupe_conditions(context):
	rows = ConditionWrapperOb.select(context.dbmgr, sqlorderby="folder_fqn,handler,behavior")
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
		found = AbstractRuleOb.select_objects(context.dbmgr, sqlwhere="head_condition=?", params=[this_seqid])
		for updateme in found:
			AbstractRuleOb.v = updateme.v
			AbstractRuleOb.v['head_condition'] = base_seqid
			AbstractRuleOb.store(context.dbmgr)
		found = ConditionWrapperOb.select_objects(context.dbmgr, sqlwhere=f"children like ?", params=[f"%|{this_seqid}|%"])
		for updateme in found:
			ConditionWrapperOb.v = updateme.v
			ConditionWrapperOb.load(context)
			ConditionWrapperOb.substitute_condition(this_seqid, base_seqid)
			ConditionWrapperOb.store(context.dbmgr)
		del_list.append(str(this_seqid))

	del_str = ",".join(del_list)
	sql = f"delete from {ConditionWrapperOb.ftn} where seqid in ({del_str})"
	context.dbmgr.execute(sql)

def scan_for_dupe_rules(context):
	all_hashes = dict()
	allrules = AbstractRuleOb.select_objects(context.dbmgr)
	for rule in allrules:
		holder = AbstractRule(v=rule.v)
		thishash = holder.calculate_hash(context)
		if thishash in all_hashes:
			print(f"Dupliate rule: {holder}, {all_hashes[thishash]}")
			sql = f"delete from lucidate_condition  where rule_id={rule.v_seqid}"
			context.dbmgr.execute(sql)
			sql = f"delete from lucidate_actionlink where rule_id={rule.v_seqid}"
			context.dbmgr.execute(sql)
			sql = f"delete from lucidate_rule       where seqid={rule.v_seqid}"
			context.dbmgr.execute(sql)
		else:
			all_hashes[thishash] = holder




def main():
	context = Context(sys.argv[-1])
	context.initialize()
	scan_for_dupe_conditions(context)
	scan_for_dupe_rules(context)


if __name__ == '__main__':
	sys.argv.append('/Users/robertrapplean/workspace/lucidate/lucid.cfg')
	main()

