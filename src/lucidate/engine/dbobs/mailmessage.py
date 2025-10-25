

from thaumic import SQLTable, SQLField


class MailMessage(SQLTable):
	TABLENAME = "message"
	SCHEMA = 'lucidate'
	FIELDLIST = [
		SQLField('seqid', 'INTEGER PRIMARY KEY'),
		SQLField('gm_msgid', 'VARCHAR(50)', 1),
		SQLField('messageid', 'VARCHAR(50)', 0, "UNIQUE"),
		SQLField('sent_date', 'VARCHAR(100)'), #dateish
		SQLField('fromaddr', 'VARCHAR(100)'),
		SQLField('toaddrs', 'VARCHAR(1000)'),
		SQLField('subject', 'VARCHAR(100)'),
		SQLField('lastbox', 'VARCHAR(100)', 0, "default='INBOX'"),
		SQLField('disposition', 'VARCHAR(100)'),
		SQLField("thaum_update_ts", "VARCHAR(30)")
	]
	ftn = None

	def __init__(self, ts=None, v=None):
		super(MailMessage, self).__init__(ts, v)
		self.email = None
		self.uid = None
		if 'gm_msgid' in self.v:
			self.message_id = self.v['gm_msgid']
		else:
			self.message_id = None
		self.sent_date = None
		if 'fromaddr' in self.v:
			self.fromaddr = self.v['fromaddr']
		else:
			self.fromaddr = None
		if 'toaddrs' in self.v:
			self.toaddrs = self.v['toaddrs']
		else:
			self.toaddrs = None
		if 'subject' in self.v:
			self.subject = self.v['subject']
		else:
			self.subject = None

	def __repr__(self):
		return f"<MailMessage {self.message_id}, {self.sent_date}, {self.fromaddr}, {self.toaddrs}>"

	def select_by_gmmsgid(self, dbmgr, msgid):
		found = self.select_objects(dbmgr, sqlwhere="gm_msgid=?", params=[msgid])
		if len(found) == 0:
			return None
		retval = MailMessage(v=found[0].v)
		return retval

	def select_for_folder(self, dbmgr, folder_fqn):
		return self.select_objects(dbmgr, sqlwhere="lastbox=?", params=[folder_fqn])

	def populate(self, dbmgr, msg, gm_msgid, lastbox='INBOX', disposition='SEEN'):
		self.email = msg
		self.message_id = msg['Message-Id']
		self.fromaddr = self.email['From']

		response = self.select_objects(dbmgr, sqlwhere="messageid=?", params = [self.message_id])
		if len(response) > 0:
			self.v = response[0].v
		else:
			self.v = dict()
			self.v['messageid'] = self.email['Message-Id']
		self.v['gm_msgid'] = gm_msgid
		self.v['sent_date'] = self.email['Date']
		self.v['fromaddr'] = self.email['From']
		self.v['toaddrs'] = self.email['To']
		self.v['subject'] = self.email['Subject']
		self.v['lastbox'] = lastbox
		self.v['disposition'] = disposition
		self.store(dbmgr)


MailMessageOb = MailMessage()