import email
import unittest

from engine.context import Context
from engine.dbobs.mailmessage import MailMessage

with open('props/testmsg01.txt', 'rb') as infile:
	TESTMSG = infile.read()

FAUXCONTEXT = Context('/Users/robertrapplean/workspace/lucidate/test/props/lucid.cfg')
FAUXCONTEXT.initialize()

class TestMessage(unittest.TestCase):

	def test_populate(self):
		MailMessage().validate(FAUXCONTEXT.dbmgr)
		thismail = MailMessage()
		msg = email.message_from_bytes(TESTMSG)
		thismail.populate(FAUXCONTEXT.dbmgr, msg, lastbox='HEARTSHAPED')
		self.assertEqual(thismail.v_messageid, '<6ZG91oEONlEhXa-EMs1ofyp54bOxEONlo5vAi-1658379953@mdpmta-ch2-b3p.sys.comcast.net>')
		self.assertEqual(thismail.v_fromaddr, '"Xfinity" <online.communications@alerts.comcast.net>')
