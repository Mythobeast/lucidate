import unittest

from pyhocon import ConfigFactory

from engine.context import Context

CFG = None

def get_config():
	global CFG
	if CFG is None:
		CFG = Context('/Users/robertrapplean/workspace/lucidate/test/props/lucid.cfg')
		CFG.initialize()
	return CFG

class TestContext(unittest.TestCase):
	def setUp(self):
		pass
	def tearDown(self):
		pass