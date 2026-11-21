import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton
from PyQt6 import uic

from Stable_load_startup_opendb import open_db_ui
from Stable_load_startup_createdb import create_db_ui
from bundle_paths import bundled_ui_path
    

class welcome_screen_ui(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    welcome_open : QPushButton
    welcome_create : QPushButton



    def __init__(self):
        super().__init__()
        uic.loadUi(bundled_ui_path("src/GUI_FILES/welcome_component/welcome_screen.ui"), self)

        self.welcome_create.clicked.connect(self.show_createdb)
        self.welcome_open.clicked.connect(self.show_opendb)


    def show_opendb(self):
        self.startup_createdb = open_db_ui()
        self.startup_createdb.show()
        self.close()


    def show_createdb(self):
        self.startup_createdb = create_db_ui()
        self.startup_createdb.show()
        self.close()



# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    welcome_window = welcome_screen_ui()
    welcome_window.showMaximized()
    app.exec()

# For testing
if __name__ == "__main__":
    run()