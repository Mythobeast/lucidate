import sys

from lucidate.context import Context
from lucidate.engine.rules.expire import create_expire


def main():
	context = Context(sys.argv[-1])
	context.initialize()
	create_expire(context, "News", "1 month")
	create_expire(context, "Ads", "1 month")


if __name__ == '__main__':
	sys.argv.append('/Users/robertrapplean/etc/lucid.cfg')
	main()


