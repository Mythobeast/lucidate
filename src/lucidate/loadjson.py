import json

from lucidate.context import Context
from engine.dbobs.rule import AbstractRule

def main():
	context = Context('/Users/robertrapplean/workspace/lucidate/lucid.cfg')
	context.initialize()

	with open('/Users/robertrapplean/workspace/lucidate/src/lucidate/engine/initscripts/rules.json') as json_file:
		rules = json.load(json_file)


	ordinal = 0
	current_folder = None
	for rule in rules['rules']:
		if 'rule_name' not in rule:
			raise ValueError('All rules must have a rule name')
		if( 'folder_fqn' not in rule or
			'description' not in rule):
			context.logger.error(f"Rule {rule['rule_name']} is invalid; must have folder name and description")
			continue

		context.logger.info(f"Loading rule {rule['rule_name']}")
		if rule['folder_fqn'] != current_folder:
			current_folder = rule['folder_fqn']
			ordinal = 0
		onerule = AbstractRule()
		onerule.build_from_json(context, rule, ordinal)
		ordinal += 1

if __name__ == '__main__':
	main()
