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
