import email
from imaplib import IMAP4, IMAP4_SSL

from lucidate.engine.dbobs.mailfolder import MailFolder
from lucidate.engine.dbobs.mailmessage import MailMessage


def details(imap, uid):
	print("details:")
	# print capabilities (should include X-GM-EXT-1)
	print(imap.capabilities)

	# list mailboxes to confirm label names
	typ, mailboxes = imap.list()
	print(typ, mailboxes)

	# fetch FLAGS and X-GM-LABELS for a UID
	typ, data = imap.uid('FETCH', uid, '(FLAGS X-GM-LABELS)')
	print('FETCH', typ, data)


def escape_box(mailboxname):
	if mailboxname is None or mailboxname == "" or mailboxname.startswith('"'):
		return mailboxname
	return f'"{mailboxname}"'


def convert_imap4_list(parameters):
	retval = []
	ml = len(parameters)
	if ml == 0:
		return retval
	idx = 0
	if parameters[idx] == '(':
		idx += 1
	newval = []
	while idx < ml:
		if parameters[idx] == '"':
			idx += 1
			while idx < ml and parameters[idx] != '"':
				if parameters[idx] == '\\':
					if len(newval) > 0 and newval[-1] == '\\':
						pass
					else:
						newval.append(parameters[idx])
				else:
					newval.append(parameters[idx])
				idx += 1
			idx += 1
		if len(newval) > 0:
			retval.append("".join(newval))
			newval = []

		while idx < ml and parameters[idx] == ' ':
			idx += 1

		while idx < ml and parameters[idx] not in ' )"':
			newval.append(parameters[idx])
			idx += 1
		if len(newval) > 0:
			retval.append("".join(newval))
			newval = []
		if idx >= ml or parameters[idx] == ')':
			break
	if len(newval) > 0:
		retval.append("".join(newval))
	return retval


class MailServer:
	def __init__(self, context):
		self.context = context
		self.config = context.emailserver
		self.host = self.config['host']
		self.port = self.config['port']
		self.username = self.config['username']
		self.password = self.config['password']
		self.folders = dict()
		self.imap4 = None
		self.current_folder = None

	def initialize(self):
		mf = MailFolder()
		mf.validate(self.context.dbmgr)
		self.folders = dict()
		success, flist = self.imap4.list()
		if success != 'OK':
			raise Exception('Failed to list folders')
		for folder in flist:
			mf = MailFolder()
			mf.interpret_listing(folder)
			self.folders[folder.v_fqn] = mf
			mf.load(self.context)

	def list_folders(self):
		self.connect()
		response, content = self.imap4.list()
		self.disconnect()
		return response, content

	def fetch_email_by_msgid(self, msgid):
		status, msg_data = self.imap4.uid("SEARCH", 'X-GM-MSGID', msgid)
		# [b'6779 (X-GM-MSGID 1843240407422396456 UID 270823)']
		response = msg_data[0].decode('utf-8').split()
		if response[0] != 'SEARCH':
			raise Exception(f'Request for uid returned an invalid response: {response}')
		return self.fetch_email_by_uid(response[1])

	def fetch_msgid_by_uid(self, uid):
		status, msg_data = self.imap4.uid("FETCH", uid, "(X-GM-MSGID)")
		# [b'6779 (X-GM-MSGID 1843240407422396456 UID 270823)']
		if len(msg_data) == 0 or msg_data[0] is None:
			return None
		response = msg_data[0].decode('utf-8')
		start = response.find('(')
		end = response.find(')', start)
		resp_list = convert_imap4_list(response[start+1:end])
		itr = 0
		while itr < len(resp_list) and resp_list[itr] != 'X-GM-MSGID':
			itr += 1
		if itr >= len(resp_list):
			return None
		return resp_list[itr+1]


	def fetch_header_by_uid(self, uid):
		status, msg_data = self.imap4.uid("FETCH", uid, "(BODY[HEADER])")
		if status != "OK":
			print(f"Failed to fetch message UID {uid}")
			return None
		if msg_data[0] is None:
			return None
		raw_email = msg_data[0][1]
		with open('/test/props/testheader01.txt', 'wb') as outer:
			outer.write(raw_email)
		thismail = MailMessage()
		gm_msgid = self.fetch_msgid_by_uid(uid)
		msg = email.message_from_bytes(raw_email)
		thismail.populate(self.context.dbmgr, msg, gm_msgid=gm_msgid)
		thismail.uid = uid
		return thismail


	def fetch_email_by_uid(self, uid):
		status, msg_data = self.imap4.uid("FETCH", uid, "(BODY)")
		if status != "OK":
			print(f"Failed to fetch message UID {uid}")
			return None
		if msg_data[0] is None:
			return None
		raw_email = msg_data[0][1]
		with open('/test/props/testmsg01.txt', 'wb') as outer:
			outer.write(raw_email)
		thismail = MailMessage()
		gm_msgid = self.fetch_msgid_by_uid(uid)
		msg = email.message_from_bytes(raw_email)
		thismail.populate(self.context.dbmgr, msg, gm_msgid=gm_msgid)
		thismail.uid = uid
		return thismail

	def peek_header_by_uid(self, uid):
		status, msg_data = self.imap4.uid("FETCH", uid, "(BODY.PEEK[HEADER])")
		if status != "OK":
			print(f"Failed to fetch message UID {uid}")
			return None
		if msg_data[0] is None:
			return None
		raw_email = msg_data[0][1]
#		with open('/test/props/testheader01.txt', 'wb') as outer:
#			outer.write(raw_email)
		thismail = MailMessage()
		gm_msgid = self.fetch_msgid_by_uid(uid)
		msg = email.message_from_bytes(raw_email)
		thismail.populate(self.context.dbmgr, msg, gm_msgid=gm_msgid)
		thismail.uid = uid
		return thismail

	def list_uids_for_box(self, mailbox):
		if self.imap4 is None:
			raise ValueError('list_uids requires a pre-existing connection')
		# Search for all message UIDs
		status, data = self.imap4.uid("SEARCH", "X-GM-LABELS", escape_box(mailbox))
		if status != "OK":
			raise ValueError('Failed to list UIDs')

		retval = data[0].decode().split()
		return retval

	def fetch_labelset(self, uid):
		result, message = self.imap4.uid("FETCH", uid, "(X-GM-LABELS)")
		if result != "OK":
			raise ValueError('Failed to fetch labelset UID')
		msgdata = message[0].decode("utf-8")
		idx = msgdata.find("X-GM-LABELS")
		if idx == -1:
			raise ValueError('Failed to fetch labelset UID')
		start = msgdata.find("(", idx)
		if start == -1:
			raise ValueError('Failed to fetch labelset UID')

		end = msgdata.find(")", start)
		return convert_imap4_list(msgdata[start + 1:end])

	SYSTEM_FLAGS = {
		"inbox": r'\Inbox',
		"starred": r"\Starred",
		"important": r"\Important",
		"trash": r"\Trash",
		"junk": r"\Junk"
	}

	def add_label(self, uid, folder):
		if self.imap4 is None:
			raise ValueError('copy requires a pre-existing connection')
		if folder.lower() in self.SYSTEM_FLAGS:
			result, message = self.imap4.uid("STORE", uid, "+FLAGS", self.SYSTEM_FLAGS[folder.lower()])
		else:
			result, message = self.imap4.uid("STORE", uid, "+X-GM-LABELS", folder)
			if self.folders is not None and folder in self.folders:
				self.folders[folder].dirty = True

		if result != "OK":
			raise ValueError('Failed to copy UID')

	def remove_label(self, uid, folder):
#		details(self.imap4, uid)
		foldlow = folder.lower()
		if foldlow in self.SYSTEM_FLAGS:
			foldername = self.SYSTEM_FLAGS[foldlow]
		else:
			foldername = folder
		starting_labels = self.fetch_labelset(uid)

		if foldername not in starting_labels:
			return

		if folder.lower() in self.SYSTEM_FLAGS:
			self.context.logger.info(f"Unlinking UID {uid} from {self.SYSTEM_FLAGS[foldlow]}")
			try:
				result, message = self.imap4.uid("STORE", uid, "-FLAGS", self.SYSTEM_FLAGS[foldlow])
			except IMAP4.error:
				result, message = self.imap4.uid("STORE", uid, "-X-GM-LABELS", self.SYSTEM_FLAGS[folder.lower()])
		else:
			result, message = self.imap4.uid("STORE", uid, "-X-GM-LABELS", f'("{folder}")')
		if result != "OK":
			raise ValueError(f'Failed to unlink {uid} from {folder}')

	def select_allbox(self):
		self.imap4.select('"[Gmail]/All Mail"')
		self.current_folder = '"[Gmail]/All Mail"'

	def remove_from_inbox(self, uid):
		result, message = self.imap4.uid("STORE", uid, "-X-GM-LABELS", r'"\\Inbox"')
		if result != "OK":
			raise ValueError(f'Failed to remove UID {uid}')
		result, message = self.imap4.uid("STORE", uid, "+FLAGS", r'"\\Deleted"')
		if result != "OK":
			raise ValueError(f'Failed to remove UID {uid}')
		result, message = self.imap4.expunge()
		if result != "OK":
			raise ValueError(f'Failed to expunge')

	def connect(self, mailbox = 'INBOX'):
		self.imap4 = IMAP4_SSL(self.host, self.port)
		self.imap4.login(self.username, self.password)

	#		print(f"{status}: {messages}")

	def select(self, mailbox):
		try:
			status, data = self.imap4.select(mailbox)
		except IMAP4.error as ime:
			print(f'Failed to select mailbox {mailbox}: {ime}')
			raise
		if status != "OK":
			raise ValueError('Failed to select mailbox {mailbox}, {status}, {data}')
		self.current_folder = mailbox

	def disconnect(self):
		if self.imap4 is not None:
			self.imap4.logout()
			self.imap4 = None

	def createfolder(self, foldername):
		start_server = self.imap4
		if start_server is None:
			self.connect()
		self.imap4.create(foldername)
		if start_server is None:
			self.disconnect()
		self.imap4 = start_server

	def deletefolder(self, foldername):
		self.imap4.delete(foldername)

	def archive_try_all(self, uid):
		print('Selecting INBOX')
		typ, data = self.imap4.select('INBOX')
		print('SELECT', typ, data)
		typ, data = self.imap4.uid('FETCH', uid, '(FLAGS X-GM-LABELS X-GM-MSGID)')
		print('BEFORE', typ, data)

		trials = [
			(('STORE', uid, '-FLAGS', r'(\Inbox)'), 'UID STORE -FLAGS (\\Inbox)'),
			(('STORE', uid, '-X-GM-LABELS', '("Inbox")'), 'UID STORE -X-GM-LABELS ("Inbox")'),
			(('STORE', uid, '-X-GM-LABELS', '("INBOX")'), 'UID STORE -X-GM-LABELS ("INBOX")'),
		]

		for args, label in trials:
			print('Trying:', label)
			try:
				typ, resp = self.imap4.uid(*args)
			except IMAP4.error:
				print('Errored out:', label)
				typ = 'errored'
				resp = [None]
			print('->', typ, resp)
			typ2, after = self.imap4.uid('FETCH', uid, '(FLAGS X-GM-LABELS)')
			print('AFTER FETCH', typ2, after)
			if '\\Inbox' not in repr(after) and 'Inbox' not in repr(after):
				print('Succeeded with', label)
				return True
		print('All attempts failed; server responses above should show why.')
		return False

def restful():
	"""curl -X POST \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  "https://gmail.googleapis.com/gmail/v1/users/me/messages/$MSGID/modify" \
  -d '{"removeLabelIds":["INBOX"]}'
"""

