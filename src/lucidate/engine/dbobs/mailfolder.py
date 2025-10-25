

from lucidate.engine.dbobs.mailmessage import MailMessageOb
from lucidate.engine.dbobs.rule import AbstractRule, AbstractRuleOb
from thaumic import SQLTable, SQLField
from lucidate.ui1.folderwidget import FolderWidget

default_style = """
    background-color: #c0c0c0;
    color: #000000;
    font-family: Titillium;
    font-size: 10px;
"""
active_style = """
    background-color: #FFFFFF;
    color: #000000;
    font-family: Titillium;
    font-size: 10px;
"""


class MailFolder(SQLTable):
	TABLENAME = 'mailfolder'
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField("seqid", "INT IDENTITY"),
		SQLField("fqn", "VARCHAR(500)", 1),
		SQLField("priority", "INT"),
		SQLField("haschildren", "TINYINT"),
		SQLField("separator", "CHAR(10)"),
		SQLField("thaum_update_ts", "VARCHAR(30)")
	]
	ftn = None

	def __init__(self, ts=None, v=None):
		super().__init__(ts,v)
		self.rules = []
		self.dirty = True
		self.context = None
		self.widget = None
		self.messages = []

	@classmethod
	def create_folder(cls, context, values):
		retval = cls(v=values)
		retval.context = context
		retval.widget = FolderWidget(context.mainwindow, retval.v_fqn)
#		retval.widget.setStyleSheet(default_style)
		retval.load_messages_from_db()
		retval.load_rules()
		return retval


	def load_messages_from_db(self):
		self.messages = MailMessageOb.select_for_folder(self.context.dbmgr, self.v_fqn)
		self.widget.set_message_count(len(self.messages))

	@staticmethod
	def interpret_listing(listing):
		if isinstance(listing, bytes):
			listing = listing.decode('utf-8')
		start = 0
		end = -1
		if listing[0] == '(':
			end = listing.find(')')
			flags = listing[1:end].replace('\\', '').split()
		else:
			flags = []

		start = listing.find('"', end)
		separator = listing[start+1]
		end = listing.find('"', start+3)
		start = end+1
		end = listing.find('"', start)
		separator = separator
		fqn = listing[start:end]
		return fqn, flags, separator

	def load_rules(self):
		self.rules = []
		rules = AbstractRuleOb.select_objects(self.context.dbmgr, sqlwhere=f"folder_fqn='{self.v_fqn}'")
		if len(rules) == 0:
			self.dirty = False
			return 0
		rulelist = sorted(rules, key=lambda node: node.v_ordinal)
		for rule in rulelist:
			thisrule = AbstractRule(v=rule.v)
			thisrule.load(self.context)
			self.rules.append(thisrule)
		self.widget.set_rule_count(len(self.rules))

	def run_rules(self, context):
		if len(self.rules) == 0:
			return
		self.context = context
		context.logger.debug(f"Scanning {self.v_fqn}")
		self.scan_messages()

	def scan_messages(self):
		# No rules means no need to scan. We wouldn't do anything
		# with the emails anyway
		if len(self.rules) == 0:
			self.dirty = False
			self.context.logger.info(f"No rules found for {self.v_fqn}")
			return

		self.context.mailserver.connect()
		self.context.mailserver.select_allbox()
		uidlist = self.context.mailserver.list_uids_for_box(self.v_fqn)
		if len(uidlist) == 0:
			self.context.mailserver.disconnect()
			self.dirty = False
			return
#		self.widget.setStyleSheet(active_style)

		for uid_str in uidlist:
			msgid = self.context.mailserver.fetch_msgid_by_uid(uid_str)
			if msgid is None:
				continue
			thismail = MailMessageOb.select_by_gmmsgid(self.context.dbmgr, msgid)

			if thismail is None:
				thismail = self.context.mailserver.peek_header_by_uid(uid_str)
			thismail.uid = uid_str
			thismail.v['gm_msgid'] = msgid
			thismail.v['lastbox'] = self.v_fqn
			thismail.store(self.context.dbmgr)
			self.context.logger.debug(f"Handling message {thismail} for {self.v_fqn}")
			self.handle(thismail)
		self.context.mailserver.disconnect()
		self.dirty = False
#		self.widget.setStyleSheet(default_style)


	def handle(self, onemail):
		for rule in self.rules:
			terminate = rule.process(onemail)
			if terminate:
				return

MailFolderOb = MailFolder()