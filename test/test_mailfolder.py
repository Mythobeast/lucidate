import unittest

from engine.context import Context
from engine.dbobs.mailfolder import MailFolder


class TestMailFolder(unittest.TestCase):

	def setUp(self):
		self.context = Context('/Users/robertrapplean/workspace/lucidate/lucid.cfg')
		self.context.initialize()
		self.testee = MailFolder()


	def test_interpretlisting(self):
		self.context.initialize()
		self.testee.interpret_listing(self.context, '(\\HasNoChildren) "/" "INBOX"')
		self.testee.scan()