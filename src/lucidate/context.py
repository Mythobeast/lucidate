from lucidate.logger import get_logger

from PySide6.QtCore import QTimer
from pyhocon import ConfigFactory

from lucidate.engine.dbobs.action import Action, get_noop
from lucidate.engine.dbobs.actionlink import ActionLink
from lucidate.engine.dbobs.condition import Condition
from lucidate.engine.dbobs.mailfolder import MailFolder
from lucidate.engine.dbobs.mailmessage import MailMessage
from lucidate.engine.mailserver import MailServer
from lucidate.engine.dbobs.email_lists import EmailList
from lucidate.engine.dbobs.rule import AbstractRule
from lucidate.engine.rules.add_moveto import assure_moveto_target
from thaumic import resolve_dbmgr


class Context(object):
	def __init__(self, filename):
		self.logger = get_logger()
		self.config = ConfigFactory.parse_file(filename)
		self.dbspec = self.config.dbspec
		self.emailserver = self.config.emailserver
		self.mailserver = None
		self.dbmgr = None
		self.folders = dict()
		self.mainwindow = None

	def initialize(self):
		self.dbmgr = resolve_dbmgr(dbspec=self.dbspec, dblist = self.config.databases)
		self.mailserver = MailServer(self)
		AbstractRule().validate(self.dbmgr)
		Action().validate(self.dbmgr)
		ActionLink().validate(self.dbmgr)
		Condition().validate(self.dbmgr)
		EmailList().validate(self.dbmgr)
		MailFolder().validate(self.dbmgr)
		MailMessage().validate(self.dbmgr)
		get_noop(self)

	def scan_folders(self):
		success, flist = self.mailserver.list_folders()
		for fname in flist:
			fqn, flags, separator = MailFolder.interpret_listing(fname)
			if fqn not in self.folders:
				folder = MailFolder()
				if 'add_to' in fqn:
					pass
				folder.v['fqn'] = fqn
				folder.v['separator'] = separator
				if 'HasChildren' in flags:
					folder.v['haschildren'] = 1
				else:
					folder.v['haschildren'] = 0

				self.folders[folder.v_fqn] = folder
				folder.store(self.dbmgr)
		if self.mainwindow is not None:
			QTimer.singleShot(0, self.run_rules)

	def establish_rules(self):
		allfolders = list(self.folders.values())
		for folder in allfolders:
			if folder.v_fqn.startswith('add_to/'):
				self.assure_moveto(folder)

	def assure_moveto(self, folder):
		tf = None
		targ_name = "/".join(folder.v_fqn.split('/')[1:])
		for target in self.folders.keys():
			if target.lower() == targ_name.lower():
				tf = self.folders[target]
				break
		if tf is None:
			# attempt to create the folder

			self.mailserver.createfolder(targ_name)
			tf = MailFolder.create_folder(self, {'fqn': targ_name})
			self.folders[targ_name] = tf

		assure_moveto_target(self, folder, tf)

	def run_rules(self):
		self.establish_rules()
		for folder in self.folders.values():
			folder.run_rules(self)



def split_label_listing(listing):
	if isinstance(listing, bytes):
		listing = listing.decode('utf-8')
	end = 0
	if listing[0] == '(':
		end = listing.find(')')
		self.v['flags'] = listing[1:end]

	start = listing.find('"', end)
	separator = listing[start + 1]
	end = listing.find('"', start + 3)
	start = end + 1
	end = listing.find('"', start)
	self.v['separator'] = separator
	self.v['fqn'] = listing[start:end]