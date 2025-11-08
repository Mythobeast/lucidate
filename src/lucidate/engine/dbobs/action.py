import hashlib
import importlib

from thaumic import SQLTable, SQLField

NOOP = None
NOOP_HASH = '308e7eb43c5767d010a5b12864d638612484cb61'


def get_noop(context):
	global NOOP
	if NOOP is not None:
		return NOOP
	NOOP = Action.find(context.dbmgr, "lucidate.engine.actions.logic.NoOp", "{}")
	if NOOP is None:
		NOOP = Action()
		handler = "lucidate.engine.actions.logic.NoOp"
		behavior = "{}"
		NOOP.v['handler'] = handler
		NOOP.v['behavior'] = behavior
		NOOP.v['description'] = f"No Operation"
		NOOP.v['hash'] = Action.calculate_hash(handler, behavior)
		NOOP.store(context.dbmgr)

	return NOOP



class Action(SQLTable):
	TABLENAME = 'action'
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField("seqid", "INT IDENTITY"),
		SQLField("hash", "varchar(255)", 1),
		SQLField("handler", "varchar(500)"),
		SQLField("behavior", "varchar(4000)"),
		SQLField("description", "varchar(255)"),
		SQLField("thaum_update_ts", "VARCHAR(30)")
	]
	ftn = None

	def __init__(self, ts=None, v=None):
		super(Action, self).__init__(ts, v)
		self.context = None
		self.actor = None

	def instantiate(self, context):
		if self.actor is None:
			parts = self.v_handler.split('.')
			classname = parts.pop()
			module = importlib.import_module('.'.join(parts))
			actorclass = module.__getattribute__(classname)
			self.actor = actorclass(context, self.v_behavior)
		return self.actor

	def enact(self, email):
		return self.actor.enact(email)

	@staticmethod
	def calculate_hash(handler, behavior):
		behavior_sub = behavior.replace(' ', '')
		hashable = f"{handler}:{behavior_sub}"
		return hashlib.sha1(hashable.encode(), usedforsecurity=False).hexdigest()


	@staticmethod
	def find(dbmgr, handler, behavior):
		thishash = Action.calculate_hash(handler, behavior)
		response = ActionOb.select_objects(dbmgr, sqlwhere="hash=?", params=[thishash])
		if len(response) == 0:
			return None
		return response[0]


ActionOb = Action()
