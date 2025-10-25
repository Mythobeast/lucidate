from thaumic import SQLTable, SQLField
import thaumic.base.exceptions as thaumex

class EmailList(SQLTable):
	TABLENAME = "addresslists"
	SCHEMA = "lucidate"
	FIELDLIST = [
		SQLField("seqid",      "INT IDENTITY"),
		SQLField("listkey",    "VARCHAR(255)", 1, "NOT NULL default 'INBOX'"),
		SQLField("future",     "VARCHAR(255)", 1, "NOT NULL default '0'"),
		SQLField("email_addy", "VARCHAR(1000)", 1, "NOT NULL default 'nobody@somehwere.com'"),
	]
	ftn = None

	@classmethod
	def add(cls, dbmgr, listkey, email_addy):
		sql = f"INSERT INTO {dbmgr.class_ftn(cls)} ([listkey], [future], [email_addy]) VALUES (?, ?, ?)" # nosec: B608
		try:
			dbmgr.execute(sql, [listkey, 0, email_addy])
		except thaumex.IntegrityError:
			pass

	@classmethod
	def rm(cls, dbmgr, listkey, email):
		# nosec: B608
		sql = f"DELETE FROM {dbmgr.class_ftn(cls)} WHERE [listkey]=? AND [email_addy]=?" # nosec: B608
		dbmgr.execute(sql, [listkey, email])

	@classmethod
	def get_list(cls, dbmgr, listkey):
		response = cls().select(dbmgr, sqlwhere="listkey = ?", params = [listkey])
		retval = []
		for row in response:
			retval.append(row[3])
		return retval

EmailListOb = EmailList()
