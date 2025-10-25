import sys

from PySide6.QtWidgets import QApplication

from lucidate.context import Context
from ui1.mainwindow import MainWindow, MainWindow2

def cleanup_function():
	...


def main():
	app = QApplication(sys.argv)

	with open("ui1/files/style.qss", "r") as f:
		_style = f.read()
		app.setStyleSheet(_style)

	mainwindow = MainWindow()
	context = Context("/Users/robertrapplean/workspace/lucidate/lucid.cfg")
	mainwindow.context = context
	context.mainwindow = mainwindow
	context.initialize()
	mainwindow.initialize()
	mainwindow.show()
	app.aboutToQuit.connect(cleanup_function)
	app.exec()


def main2():
	app = QApplication(sys.argv)
#	app.setStyleSheet(FolderWidgetCSS)

	mainwindow = MainWindow()
	context = Context("/Users/robertrapplean/workspace/lucidate/lucid.cfg")
	mainwindow.context = context
	context.mainwindow = mainwindow
	context.initialize()
	mainwindow.initialize()
	mainwindow.show()
	app.aboutToQuit.connect(cleanup_function)
	app.exec()


def main3():
	app = QApplication(sys.argv)
	mainwindow = MainWindow2()
	context = Context("/Users/robertrapplean/workspace/lucidate/lucid.cfg")
	mainwindow.context = context
	context.mainwindow = mainwindow
#	context.initialize()
#	mainwindow.initialize()
	mainwindow.show()
#	app.aboutToQuit.connect(cleanup_function)
	app.exec()


if __name__ == "__main__":
	main3()