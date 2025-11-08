from datetime import timedelta, datetime
from unittest import TestCase
from unittest.mock import Mock, patch

from lucidate.engine.conditions.timebased import IsExpired
from lucidate.engine.dbobs.mailmessage import MailMessage


class TestIsexpired(TestCase):
	def test_isexpired(self):
		behavior = '{"max_age": "30 days"}'
		fauxcontext = Mock()
		testee = IsExpired(fauxcontext, 'folder', behavior)
		self.assertEqual(testee.max_age, timedelta(days=30))

		email_v = {'sent_date': 'Fri, 19 Sep 2025 19:40:05 +0000'}
		emailmessage = MailMessage(v=email_v)

		with patch('datetime.datetime') as mock_datetime:
			mock_datetime.now.return_value = datetime(2025, 7, 1)
			self.assertTrue(testee.judge(emailmessage))

		with patch('datetime.datetime') as mock_datetime:
			mock_datetime.now.return_value = datetime(2025, 9, 20)
			self.assertFalse(testee.judge(emailmessage))
