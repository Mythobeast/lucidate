import sys

from lucidate.context import Context

def investigate(context):
	foundone = True
	while foundone:
		foundone = False
		print(f"Scanning..{len(context.folders)} folders.")
		for folder in context.folders.values():
			print(f"Scanning..{folder.v_fqn}.")
			if folder.dirty:
				foundone = True
				if folder.load_rules(context) == 0:
					continue
				context.logger.debug(f"Scanning {folder.v_fqn}")
				folder.scan_messages()

def main():
	context = Context(sys.argv[-1])
	context.initialize()
	context.scan_folders()
	context.run_rules()

if __name__ == '__main__':
	sys.argv.append('/Users/robertrapplean/workspace/lucidate/lucid.cfg')
	main()

	# open email client
	# for every node with a folder
	# 	for every email in those folders
	# 		process email