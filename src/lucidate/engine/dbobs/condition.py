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
		SQLField("children", "varchar(4000)"),
		SQLField("thaum_update_ts", "VARCHAR(30)")

	]
	ftn = None

	def __init__(self, ts=None, v=None):
		super().__init__(ts,v)
		self.hash = None
		self.handler = None
		self.children = None
		if self.v_children is None:
			self.v['children'] = '0|0'

	def __call__(self, *args, **kwargs):
		return self.handler.judge(*args, **kwargs)

	def load(self, context):
		if self.handler is not None:
			return
		parts = self.v_handler.split('.')
		classname = parts.pop()
		module = importlib.import_module('.'.join(parts))
		handlerclass = module.__getattribute__(classname)
		self.handler = handlerclass(context, self.v_folder_fqn, self.v_behavior, self.v_children)
		self.handler.load()
		if self.handler.children is None:
			self.handler.children = '0|0'
		self.v['children'] = self.handler.children
		self.store(context.dbmgr)

	def build_from_json(self, context, data, rule):
		self.v['folder_fqn'] = rule.v_folder_fqn
		self.v['rule_id'] = rule.v_seqid
		self.v['lineage'] = data['lineage']
		self.v['handler'] = data['handler']
		self.v['description'] = data['description']
		self.v['behavior'] = data['behavior']
		self.v['children'] = data['children']
		self.load_by_dimensions(context.dbmgr)
		if self.v_seqid is None:
			self.establish_seqid(context.dbmgr)
		self.load(context)
		self.write_to_db(context)

	def write_to_db(self, context):
		self.v['behavior'] = self.handler.get_behavior()
		self.v['children'] = self.handler.children
		self.store(context.dbmgr)

	def substitute_condition(self, source_seqid, target_seqid):
		if self.handler.substitute_condition(source_seqid, target_seqid):
			self.write_to_db(self.context)


	def calculate_hash(self, context):

		if self.hash is not None:
			return self.hash
		self.load(context)
		self.hash = self.handler.calculate_hash(context)
		return self.hash

ConditionWrapperOb = Condition()
