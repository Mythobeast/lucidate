from lucidate.engine.dbobs.action import ActionOb, Action
from thaumic import SQLTable, SQLField


class ActionLink(SQLTable):
	TABLENAME = 'actionlink'
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField("seqid", "INT IDENTITY"),
		SQLField("folder_fqn", "VARCHAR(255)", 1),
		SQLField("rule_id", "INT", 1),
		SQLField("ordinal", "VARCHAR(4000)", 1),
		SQLField("bias", "VARCHAR(40)", 1),
		SQLField("action_hash", "VARCHAR(255)"),
		SQLField("thaum_update_ts", "VARCHAR(30)")
    ]

	def __init__(self, ts=None, v=None ):
		super(ActionLink, self).__init__(ts, v)
		self.action = None
		self.action_controller = None

	def __call__(self, *args, **kwargs):
		return self.action.enact(*args, **kwargs)

	def load(self, context):
		result = ActionOb.select_objects(context.dbmgr, sqlwhere="hash=?", params=[self.v_action_hash])
		if result is None or len(result) == 0:
			raise ValueError(f"Database corruption! Action with hash {self.v_action_hash} not found.")
		result = result[0]
		self.action_controller = Action(v=result.v)
		self.action = self.action_controller.instantiate(context)



	@staticmethod
	def find(dbmgr, folder_fqn, rule_id, bias, action_hash):
		response = ActionLinkOb.select_objects(dbmgr,
		    sqlwhere="folder_fqn=? and rule_id=? and bias=? and action_hash=?",
		    params=[folder_fqn, rule_id, bias, action_hash])
		if response is None or len(response) == 0:
			return None
		return response[0]

	@staticmethod
	def build_from_json(context, data, rule, ordinal):
		action = Action.find(context.dbmgr, data['handler'], data['behavior'])
		if action is None:
			action = Action()
			action.context = context
			action.v['handler'] = data['handler']
			action.v['behavior'] = data['behavior']
			action.v['description'] = data['description']
			action.v['hash'] = Action.calculate_hash(data['handler'], data['behavior'])
			action.establish_seqid(context.dbmgr)

		response = ActionLink.find(context.dbmgr, rule.v_folder_fqn, rule.v_seqid,
		                             data['bias'],
		                             action.v['hash'])
		if response is None:
			actionlink = ActionLink()
			actionlink.v['folder_fqn'] = rule.v_folder_fqn
			actionlink.v['rule_id'] = rule.v_seqid
			actionlink.v['ordinal'] = ordinal
			actionlink.v['bias'] = data['bias']
			actionlink.v['action_hash'] = action.v['hash']
			actionlink.store(context.dbmgr)
		else:
			actionlink = ActionLink(v=response.v)
		actionlink.load(context)
		return actionlink


ActionLinkOb = ActionLink()