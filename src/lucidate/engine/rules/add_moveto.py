import json

from lucidate.engine.actions.addtolist import AddToList
from lucidate.engine.actions.moveaction import MoveAction
from lucidate.engine.conditions.senderinlist import SenderInList
from lucidate.engine.conditions.logic import Always
from lucidate.engine.dbobs.action import get_noop, Action
from lucidate.engine.dbobs.actionlink import ActionLink
from lucidate.engine.dbobs.condition import Condition
from lucidate.engine.dbobs.rule import AbstractRule


def assure_moveto_target(context, source, target):
	found_add = False
	found_moveto = False
	prime_moveto = False


	listkey = target.v_fqn.lower()
	for rule in source.rules:
		rule.validate_rule()
		if isinstance(rule.condition.handler, Always):
			if isinstance(rule.onsuccess[0].action, AddToList):
				if rule.onsuccess[0].action.listkey == listkey:
					found_add = True
			elif isinstance(rule.onsuccess[0].action, MoveAction):
				if rule.onsuccess[0].action.target == target.v_fqn:
					found_moveto = True

	inbox = context.folders['INBOX']
	for rule in inbox.rules:
		rule.validate_rule()
		if isinstance(rule.condition.handler, SenderInList):
			if rule.condition.handler.listkey.lower() != listkey:
				continue
			if isinstance(rule.onsuccess[0].action, MoveAction):
				if rule.onsuccess[0].action.target == target.v_fqn:
					prime_moveto = True

	if found_add and found_moveto and prime_moveto:
		return


	if not found_add:
		confirm_addtolist(context, source, listkey)

	if not found_moveto:
		confirm_move_from_addto(context, source, target)

	if not found_moveto:
		confirm_move_from_inbox(context, inbox, target, listkey)


def confirm_addtolist(context, source, listkey):
	always = Condition(v={'folder_fqn': source.v_fqn,
	                      'rule_id': None, 'lineage': "0", 'handler': "lucidate.engine.conditions.logic.Always",
	                      'description': "always", 'behavior': "{}"})
	addrule = AbstractRule(v={'folder_fqn':source.v_fqn, 'ordinal':len(source.rules),
				'name':f"Add email to list {listkey}", 'description':f"Add email to list {listkey}",
				'head_condition':None})
	addrule.establish_seqid(context.dbmgr)
	source.rules.append(addrule)

	always.v['rule_id'] = addrule.v_seqid
	always.establish_seqid(context.dbmgr)
	addrule.v['head_condition'] = always.v['seqid']
	addrule.store(context.dbmgr)

	behavior = "{\"listkey\":\"" + listkey + "\"}"
	handler = "lucidate.engine.actions.addtolist.AddToList"
	addto_action = Action.find(context.dbmgr,handler,
		                 behavior)
	if addto_action is None:
		addto_action = Action()
		addto_action.v['handler'] = handler
		addto_action.v['behavior'] = behavior
		addto_action.v['description'] = f"Add email to list {listkey}"
		addto_action.v['hash'] = Action.calculate_hash(handler, behavior)
		addto_action.store(context.dbmgr)

	addtolist = ActionLink()
	addtolist.v['folder_fqn'] = source.v_fqn
	addtolist.v['rule_id'] = addrule.v_seqid
	addtolist.v['ordinal'] = 0
	addtolist.v['bias'] = 'success'
	addtolist.v['action_hash'] = addto_action.v['hash']
	addtolist.store(context.dbmgr)

	noop = get_noop(context)
	noop_link = ActionLink(v= {'folder_fqn': source.v_fqn,
		'rule_id': addrule.v_seqid, 'ordinal': 0, 'bias': 'fail', 'action_hash': noop.v['hash']})
	noop_link.store(context.dbmgr)
	addrule.load(context)
	source.rules.append(addrule)

def confirm_move_from_addto(context, source, target):


	moverule = AbstractRule()
	moverule.v['folder_fqn'] = source.v_fqn
	moverule.v['ordinal'] = len(source.rules)
	moverule.v['name'] = f"Move email to {target.v_fqn}"
	moverule.v['description'] = f"Move email to {target.v_fqn}"
	moverule.v['head_condition'] = None
	moverule.establish_seqid(context.dbmgr)
	source.rules.append(moverule)

	always = Condition(v={'folder_fqn': source.v_fqn,
	                      'rule_id': moverule.v_seqid, 'lineage': "0",
	                      'handler': "lucidate.engine.conditions.logic.Always",
	                      'description': "always", 'behavior': "{}"})

	always.establish_seqid(context.dbmgr)
	moverule.v['head_condition'] = always.v['seqid']
	moverule.store(context.dbmgr)

	handler = "lucidate.engine.actions.moveaction.MoveAction"
	behavior = json.dumps({"source": source.v_fqn, "target": target.v_fqn })
	move_action = Action.find(context.dbmgr, handler, behavior)
	if move_action is None:
		move_action = Action()
		move_action.v['handler'] = handler
		move_action.v['behavior'] = behavior
		move_action.v['description'] = "Move email to " + target.v_fqn
		move_action.v['hash'] = Action.calculate_hash(handler, behavior)
		move_action.store(context.dbmgr)

	move_link = ActionLink()
	move_link.v['folder_fqn'] = source.v_fqn
	move_link.v['rule_id'] = moverule.v_seqid
	move_link.v['ordinal'] = 0
	move_link.v['bias'] = 'success'
	move_link.v['action_hash'] = move_action.v['hash']
	move_link.store(context.dbmgr)

	noop = get_noop(context)
	noop_link = ActionLink(v={'folder_fqn': source.v_fqn,
	                          'rule_id': moverule.v_seqid, 'ordinal': 0, 'bias': 'fail',
	                          'action_hash': noop.v['hash']})

	noop_link.v['rule_id'] = moverule.v_seqid
	noop_link.store(context.dbmgr)
	moverule.load(context)
	source.rules.append(moverule)



def confirm_move_from_inbox(context, inbox, target, listkey):

	moverule = AbstractRule()
	moverule.v['folder_fqn'] = "INBOX"
	moverule.v['ordinal'] = len(inbox.rules)
	moverule.v['name'] = f"Move email to {target.v_fqn}"
	moverule.v['description'] = f"Move email to {target.v_fqn}"
	moverule.v['head_condition'] = None
	moverule.establish_seqid(context.dbmgr)
	inbox.rules.append(moverule)

	sender_in_list = Condition()
	sender_in_list.v['seqid'] = None
	sender_in_list.v['folder_fqn'] = 'INBOX'
	sender_in_list.v['rule_id'] = moverule.v_seqid
	sender_in_list.v['lineage'] = "0"
	sender_in_list.v['handler'] = "lucidate.engine.conditions.senderinlist.SenderInList"
	sender_in_list.v['description'] = "Sender in " + listkey
	sender_in_list.v['behavior'] = '{"listkey":"' + listkey + '"}'
	sender_in_list.establish_seqid(context.dbmgr)

	moverule.v['head_condition'] = sender_in_list.v_seqid
	moverule.store(context.dbmgr)

	handler = "lucidate.engine.actions.moveaction.MoveAction"
	behavior = json.dumps({"source": "INBOX", "target": target.v_fqn})
	action_hash = Action.calculate_hash(handler, behavior)
	move_action = Action.find(context.dbmgr, handler, behavior)
	if move_action is None:
		move_action = Action()
		move_action.v['handler'] = handler
		move_action.v['behavior'] = behavior
		move_action.v['description'] = "Move email to " + target.v_fqn
		move_action.v['hash'] = action_hash
		move_action.store(context.dbmgr)

	move_link = ActionLink()
	move_link.v['folder_fqn'] = "INBOX"
	move_link.v['rule_id'] = moverule.v_seqid
	move_link.v['ordinal'] = 0
	move_link.v['bias'] = 'success'
	move_link.v['action_hash'] = action_hash
	move_link.store(context.dbmgr)

	noop = get_noop(context)
	noop_link = ActionLink(v={'folder_fqn': inbox.v_fqn,
	                          'rule_id': moverule.v_seqid, 'ordinal': 0, 'bias': 'fail',
	                          'action_hash': noop.v['hash']})
	noop_link.store(context.dbmgr)

	moverule.load(context)
	inbox.rules.append(moverule)

