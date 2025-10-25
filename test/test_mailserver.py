import time
import unittest
from unittest.mock import Mock, call

from pyhocon import ConfigFactory

from engine.context import Context
from engine.mailserver import MailServer, convert_imap4_list


class TestMailServer(unittest.TestCase):
	def setUp(self):
		self.context = Context('props/lucid.cfg')
		self.context.initialize()

	def tearDown(self):
		pass

	def test_init(self):
		context = ConfigFactory.parse_string('"emailserver" = {"host": "localhost",'
		                       '"port": 333,'
		                       '"username": "doofus",'
		                       '"password": "baddpassword"'
		                       '}')
		testee = MailServer(context)
		self.assertEqual(testee.host, 'localhost')
		self.assertEqual(testee.port, 333)
		self.assertEqual(testee.username, 'doofus')
		self.assertEqual(testee.password, 'baddpassword')
		self.assertEqual(testee.context, context)

	def test_connect(self):
		server = self.context.mailserver
		server.connect()
		server.disconnect()

	def test_initialize(self):
		server = MailServer(self.context)
		server.connect()
		server.initialize()

	def test_createfolder(self):
		server = MailServer(self.context)
		server.connect()
		server.createfolder('Friends')
		time.sleep(20)
		server.deletefolder('Friends')

	INBOXES = ["INBOX",'"INBOX"',"(INBOX)",r"(\INBOX)",r"\INBOX", r"\Important"]

	def test_copy(self):
		server = MailServer(self.context)
		server.connect()
		server.createfolder('testfolder')
		uids = server.list_uids_for_box()
		for uid in uids:
			message = server.fetch_email_by_uid(uid)
			thisfrom = message.email['From']
			if 'email.join1440.com' in thisfrom:
				server.add_label(message.uid, 'testfolder')
				server.remove_label(message.uid, 'Inbox')

	def test_parseparms(self):
		test1 = '("\\\\Important" News)'
		response = convert_imap4_list(test1)
		self.assertEqual(['\\Important', 'News'], response)

		test2 = '"\\\\Important" News'
		response = convert_imap4_list(test2)
		self.assertEqual(['\\Important', 'News'], response)

	def test_list_uids_for_box(self):
		server = MailServer(self.context)
		server.connect()
		server.select_allbox()
		UID_LIST = server.list_uids_for_box("add_to/News")
		self.assertEqual(len(UID_LIST), 2)

	def test_fetch_msgid_by_uid(self):
		server = MailServer(self.context)
		server.connect()
		server.select_allbox()
		UID_LIST = server.list_uids_for_box("add_to/News")
		MSGID = server.fetch_msgid_by_uid(UID_LIST[0])
		self.assertEqual(len(UID_LIST), MSGID)

	def test_remove_from_inbox(self):
		context = ConfigFactory.parse_string('"emailserver" = {"host": "localhost",'
		                                     '"port": 333,'
		                                     '"username": "doofus",'
		                                     '"password": "baddpassword"'
		                                     '}')
		testee = MailServer(context)

		testee.imap4 = Mock()
		testee.imap4.uid = Mock(side_effect=[
			("OK",'message1'),
			("OK",'message2')])
		testee.imap4.expunge = Mock(return_value=("OK",'message1'))
		uid = '12345'
		testee.remove_from_inbox(uid)
		testee.imap4.uid.assert_has_calls([
			call("STORE", uid, "-X-GM-LABELS", r'"\\Inbox"'),
			call("STORE", uid, "+FLAGS", r'"\\Deleted"')])
		testee.imap4.expunge.assert_called_once()

