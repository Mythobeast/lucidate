from lucidate.engine.dbobs.actionlink import ActionLink
from lucidate.engine.dbobs.condition import Condition
from thaumic import SQLTable, SQLField

class AbstractRule(SQLTable):
	TABLENAME = 'rule'
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField("seqid", "INT IDENTITY"),
		SQLField("folder_fqn", "TEXT", 1),
		SQLField("ordinal", "INT", 1),
		SQLField("name", "TEXT"),
		SQLField("description", "VARCHAR(255)"),
		SQLField("head_condition", "INT"),
		SQLField("thaum_update_ts", "VARCHAR(30)")
	]
	ftn=None

	def __init__(self, ts=None, v=None):
		super().__init__(ts,v)
		self.context = None
		self.condition = None
		self.onsuccess = []
		self.onfail = []
		self.terminate = False

	def validate_rule(self):
		if self.condition is None:
			raise ValueError(f"{self.v_folder_fqn} rule {self.v_name} has no condition")
		if self.onsuccess is None or len(self.onsuccess) == 0:
			raise ValueError(f"{self.v_folder_fqn} rule {self.v_name} has no success actions")
		if self.onfail is None or len(self.onfail) == 0:
			raise ValueError(f"{self.v_folder_fqn} rule {self.v_name} has no fail actions")

	def load(self, context):
		self.context = context
		context.logger.debug(f"Initializing rule {self.v_name}")
		conditions = Condition().select_objects(context.dbmgr, sqlwhere=f'seqid=?',
		                                        params = [self.v_head_condition])
		if len(conditions) == 0:
			context.logger.error(f"Rule {self.v_name} has no conditions!")
			self.condition = None
			return

		self.condition = Condition(v=conditions[0].v)
		self.condition.load(context)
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

	def process(self, email):
		if self.condition(email):
			return self.succeed(email)
		else:
			return self.fail(email)

	def fail(self, email):
		for action in self.onfail:
			terminate = action(email)
			if terminate:
				return True
		return False

	def succeed(self, email):
#		print(f"Running succeed for rule {self.v_name} on email from {email.v['fromaddr']}")
		for action in self.onsuccess:
			terminate = action(email)
			if terminate:
				return True
		return False


	@staticmethod
	def build_from_json(context, data, ordinal):
		rule = AbstractRule()
		rule.v['folder_fqn'] = data['folder_fqn']
		rule.v['ordinal'] = ordinal
		rule.v['name'] = data['rule_name']
		rule.v['description'] = data['description']
		rule.load_by_dimensions(context.dbmgr)
		if rule.v_seqid is None:
			rule.establish_seqid(context.dbmgr)
		invalid = False
		if 'condition' not in data:
			context.logger.error(f"Rule {rule.v_name} is invalid; no condition defined")
			invalid = True
		if 'onsuccess' not in data:
			context.logger.error(f"Rule {rule.v_name} is invalid; no onsuccess defined")
			invalid = True
		if 'onfail' not in data:
			context.logger.error(f"Rule {rule.v_name} is invalid; no onfail defined")
			invalid = True
		if invalid:
			return

		rule.condition = Condition()
		rule.condition.build_from_json(context, data['condition'], rule)
		rule.v['head_condition'] = rule.condition.v_seqid
		rule.onsuccess = []
		rule.onfail = []
		ordinal = 0
		for action in data['onsuccess']:
			action['bias'] = 'success'
			rule.onsuccess.append(ActionLink.build_from_json(context, action, rule, ordinal))
			ordinal += 1
		for action in data['onfail']:
			action['bias'] = 'fail'
			rule.onfail.append(ActionLink.build_from_json(context, action, rule, ordinal))
			ordinal += 1

		rule.store(context.dbmgr)
		return rule



AbstractRuleOb = AbstractRule()

