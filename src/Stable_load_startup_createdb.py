import sys
from datetime import datetime
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTableWidgetItem,
)

from bundle_paths import bundled_ui_path
from passman_crypt import encrypt_json
from popup_module import popup_qlabel
from Stable_load_main_editor import main_editor_ui


class create_db_ui(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    dbname_box : QLineEdit
    initial_pw_box : QLineEdit
    confirm_pw_box : QLineEdit
    eye_button : QPushButton
    confirmBox : QDialogButtonBox

    dbs_passman = bundled_ui_path("dbs_passman")
    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")

    def __init__(self):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/user_auth_component/create_database.ui", self)

        self.editor_window = main_editor_ui()
        self.db_view = self.editor_window.embedded_dbviewer

        # Show / hides pass value field
        self.eye_button.toggled.connect(self.passval_mask_toggle)
        # Generate encrypted JSON (key derived from Argon2id using username and password)
        self.confirmBox.clicked.connect(self.new_pdb)

    # Show / hides pass value field
    def passval_mask_toggle(self, checked):
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.initial_pw_box.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_pw_box.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.initial_pw_box.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirm_pw_box.setEchoMode(QLineEdit.EchoMode.Normal)

    # Generate JSON and encrypt as native PDB
    def new_pdb(self, button):
        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Save:
            # Check if any fields are empty
            if not any([
                self.dbname_box.text() == "",
                self.initial_pw_box.text() == "",
                self.confirm_pw_box.text() == "",
            ]):
                # Clean whitespace from inputs
                new_db_name = self.dbname_box.text().replace(" ", "")
                initial_master_pw = self.initial_pw_box.text().replace(" ", "")
                confirm_master_pw = self.confirm_pw_box.text().replace(" ", "")

                # Check if database name contains invalid symbols
                dbname_chars = "qwertyuiopasdfghjklzxcvbnmQWERTYUIOPASDFGHJKLZXCVBNM1234567890-_"
                chars_valid = False
                for char in new_db_name:
                    chars_valid = True
                    if char not in dbname_chars:
                        chars_valid = False
                        self.invalid_dbname_prompt = popup_qlabel(
                            "PassMan - Invalid Database Name",
                            "Characters allowed: letters, numbers, hyphens, underscores"
                        )
                        self.invalid_dbname_prompt.show()
                        break
                if chars_valid == True:
                    # Check if the password inputs match
                    if initial_master_pw != confirm_master_pw:
                        self.mismatch_pw_prompt = popup_qlabel(
                            "PassMan - Invalid Master Password",
                            "Passwords don't match"
                        )
                        self.mismatch_pw_prompt.show()
                    else:
                        # Check length of password (> 8 characters)
                        if (len(initial_master_pw) or len(confirm_master_pw)) < 8:
                            self.too_short_prompt = popup_qlabel(
                                "PassMan - Password Too Short",
                                "Password must be 8 characters or longer"
                            )
                            self.too_short_prompt.show()
                        else:
                            # Check if database name already exists
                            if Path(f"{self.dbs_passman}/{new_db_name}.pm_vault").exists() and Path(f"{self.dbs_passman}/{new_db_name}.pm_vault").is_file():
                                self.dupdbname_prompt = popup_qlabel(
                                    "PassMan - Name Taken",
                                    "Use a different name"
                                )
                                self.dupdbname_prompt.show()
                            else:
                                # Generates unencrypted JSON with placeholder data
                                # Pass unencrypted JSON to encrypt_json()
                                current_state = {
                                    "Example title": {
                                        "username": "Example_username",
                                        "passval": "Example_password",
                                        "url": "Example_URL",
                                        "last_used": f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                                        "notes": "Example notes"
                                    }
                                }
                                self.db_view.db_table.setRowCount(1)
                                self.db_view.db_table.setItem(0, 0, QTableWidgetItem(str(list(current_state)[0])))
                                self.db_view.db_table.setItem(0, 1, QTableWidgetItem(str(current_state["Example title"]["username"])))
                                self.db_view.db_table.setItem(0, 2, QTableWidgetItem(str(current_state["Example title"]["passval"])))
                                self.db_view.db_table.setItem(0, 3, QTableWidgetItem(str(current_state["Example title"]["url"])))
                                self.db_view.db_table.setItem(0, 4, QTableWidgetItem(str(current_state["Example title"]["last_used"])))
                                self.db_view.db_table.setItem(0, 5, QTableWidgetItem(str(current_state["Example title"]["notes"])))

                                self.editor_window.setWindowTitle(f"PassMan / Main Editor / {new_db_name}")
                                self.editor_window.showMaximized()
                                self.close()

                                # Encrypts new database and stores binary for future use
                                encrypted_bytes = encrypt_json(
                                    current_state,
                                    confirm_master_pw,
                                )
                                with open(f"{self.dbs_passman}/{new_db_name}.pm_vault", mode="wb") as initial_pdb:
                                    initial_pdb.write(encrypted_bytes)

            else:
                self.missing_fields_prompt = popup_qlabel("PassMan - Missing Fields", "All fields must be completed")
                self.missing_fields_prompt.show()

        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Cancel:
            self.close()

# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    create_db_window = create_db_ui()
    create_db_window.show()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
