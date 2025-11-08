from datetime import datetime, timedelta

from lucidate.engine.dbobs.actionlink import ActionLinkOb
from lucidate.engine.dbobs.condition import Condition, ConditionWrapperOb


def strip_addy(address):
	''' removes everything except the raw email address '''
	address = address.lower()
	idx = address.find('@')
	if idx == -1:
		raise ValueError('Invalid email address')

	itr = idx - 1
	while itr > 0:
		if address[itr] in UNALLOWED:
			break
		itr -= 1
	start = itr+1
	itr = idx+1
	while itr < len(address):
		if address[itr] not in DOMAINCHARS:
			break
		itr += 1
	return address[start:itr]


UNALLOWED = '@:–[´;—]&,<(\\">) '
DOMAINCHARS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZ'
               'abcdefghijklmnopqrstuvwxyz'
               '0123456789-.')

# example: Fri, 19 Sep 2025 19:40:05 +0000

def parse_datetime(source):
	result = datetime.strptime(source, "%a, %d %b %Y %H:%M:%S %z")
	return result

measures = ['year', 'mo', 'month',
                'day', 'd',
                'hour', 'hr',
                'minute', 'min', 'seconds']

def infer_duration(amount, measure):
	try:
		amt = int(''.join(amount))
	except ValueError:
		raise ValueError(f'Duration amounts must be integers, not {amount}')
	if amt <= 0:
		return timedelta(0)
	msr = ''.join(measure[:2]).lower()
	if msr[0] == 'y':
		return timedelta(days=amt*365)
	if msr == 'mo':
		return timedelta(days=amt*30)
	if msr[0] == 'd':
		return timedelta(days=amt)
	if msr[0] == 'h':
		return timedelta(hours=amt)
	if msr[0] == 'm':
		return timedelta(minutes=amt)
	if msr[0] == 's':
		return timedelta(seconds=amt)
	raise ValueError(f'Duration measure "{measure}" does not start with ymdh or s')


def interpret_duration(duration):
	duration = duration.lower().strip()
	numeric = []
	alphabetic = []
	total_duration = timedelta()
	for char in duration:
		if char.isdigit():
			numeric.append(char)
		elif char.isalpha():
			alphabetic.append(char)
		else:
			if len(numeric) > 0 and len(alphabetic) > 0:
				total_duration += infer_duration(numeric, alphabetic)





