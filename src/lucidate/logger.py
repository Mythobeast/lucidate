import logging

def get_logger() -> logging.Logger:
	# create logger
	logger = logging.getLogger('lucidate')
	logger.setLevel(logging.DEBUG)

	# create formatter
	formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')


	# create console handler and set level to debug
	ch = logging.StreamHandler()
	ch.setLevel(logging.DEBUG)
	ch.setFormatter(formatter)
	# add ch to logger
	logger.addHandler(ch)

	fh = logging.FileHandler("lucidate.log")
	fh.setLevel(logging.DEBUG)
	fh.setFormatter(formatter)

	# add fh to logger
	logger.addHandler(fh)
	return logger




