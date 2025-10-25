import importlib

from thaumic import SQLTable, SQLField


class Condition(SQLTable):
	TABLENAME = 'condition'
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField("seqid", "INT IDENTITY"),
		SQLField("folder_fqn", "varchar(500)", 1),
		SQLField("rule_id", "INT", 1),
		SQLField("lineage", "varchar(255)", 1),
		SQLField("handler", "varchar(500)"),
		SQLField("description", "varchar(255)"),
		SQLField("behavior", "varchar(4000)"),
		SQLField("thaum_update_ts", "VARCHAR(30)")

	]
	ftn = None

	def __init__(self, ts=None, v=None):
		super().__init__(ts,v)
		self.handler = None

	def __call__(self, *args, **kwargs):
		return self.handler.judge(*args, **kwargs)

	def load(self, context):
		parts = self.v_handler.split('.')
		classname = parts.pop()
		module = importlib.import_module('.'.join(parts))
		handlerclass = module.__getattribute__(classname)
		self.handler = handlerclass(context, self.v_folder_fqn, self.v_behavior)
		self.handler.load()

	def build_from_json(self, context, data, rule):
		self.v['folder_fqn'] = rule.v['folder_fqn']
		self.v['rule_id'] = rule.v_seqid
		self.v['lineage'] = data['lineage']
		self.v['handler'] = data['handler']
		self.v['description'] = data['description']
		self.v['behavior'] = data['behavior']
		self.load_by_dimensions(context.dbmgr)
		if self.v_seqid is None:
			self.establish_seqid(context.dbmgr)

ConditionWrapperOb = Condition()
