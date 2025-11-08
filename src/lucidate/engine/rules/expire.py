from lucidate.engine.dbobs.action import Action
from lucidate.engine.dbobs.condition import Condition
from lucidate.engine.dbobs.rule import AbstractRule


def create_expire(context, folder_fqn, expiration_age):
	new_rule = AbstractRule()

	new_rule.v['folder_fqn'] = folder_fqn
	new_rule.v['ordinal'] = 0
	new_rule.v['name'] = "Delete expired email"
	new_rule.v['description'] = "Delete expired email"
	new_rule.v['head_condition'] = 0
	new_rule.assure_pk(context.dbmgr)

	head_condition = Condition()
	head_condition.v["rule_id"]     = new_rule.v_seqid
	head_condition.v["folder_fqn"]  = folder_fqn
	head_condition.v["lineage"]     = '0'
	head_condition.v["handler"]     = 'lucidate.engine.conditions.timebased.IsExpired'
	head_condition.v["description"] = f'If email is older than {expiration_age}'
	head_condition.v["behavior"]    = f'{{"max_age": "{expiration_age}"}}'
	head_condition.v["children"]    = '0|0'
	head_condition.assure_pk(context.dbmgr)
	new_rule.v['head_condition'] = head_condition.v_seqid

	handler = "engine.actions.delete.DeleteAction"
	behavior = f'{{"label": "{folder_fqn}"}}'

	success_action = Action()
	success_action.v["rule_id"] = new_rule.v_seqid
	success_action.v["hash"] = Action.calculate_hash(handler, behavior)
	success_action.v["handler"] = handler
	success_action.v["behavior"] = behavior
	success_action.v["description"] = f"Remove label {folder_fqn}"
	success_action.assure_pk(context.dbmgr)

	handler = "engine.actions.logic.NoOp"
	behavior = f'{{}}'

	fail_action = Action()
	fail_action.v["rule_id"] = new_rule.v_seqid
	fail_action.v["hash"] = Action.calculate_hash(handler, behavior)
	fail_action.v["handler"] = handler
	fail_action.v["behavior"] = behavior
	fail_action.v["description"] = f"Remove label {folder_fqn}"
	fail_action.assure_pk(context.dbmgr)




