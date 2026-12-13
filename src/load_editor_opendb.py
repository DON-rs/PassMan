import sys
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
    QFileDialog,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTableWidgetItem,
)

from bundle_paths import bundled_ui_path
from passman_crypt import decrypt_passman
from popup_module import popup_qlabel


class embed_opendb(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    dbname_box : QLineEdit
    master_pw_box : QLineEdit
    opendb_button : QPushButton
    eye_button : QPushButton
    confirmBox : QDialogButtonBox

    dbs_passman = bundled_ui_path("dbs_passman")
    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")



    def __init__(self, current_editor):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/user_auth_component/open_database.ui", self)
        from load_main_editor import main_editor_ui
        self.current_editor = current_editor
        self.new_editor = main_editor_ui()
        self.db_view = self.new_editor.embedded_dbviewer

        # Show / hides pass value field
        self.eye_button.toggled.connect(self.passval_mask_toggle)
        # Opens dialog to select vault
        self.opendb_button.clicked.connect(self.opendb_dialog)
        # Decrypt valid vault and load
        self.confirmBox.clicked.connect(self.open_pdb)


    # Show / hides pass value field
    def passval_mask_toggle(self, checked):
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.master_pw_box.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.master_pw_box.setEchoMode(QLineEdit.EchoMode.Normal)


    # Opens dialog to select vault
    def opendb_dialog(self):

        # Can't get native dialog to appear consistently, so resort to styling fallback (Qt internal dialog)
        dialog = QFileDialog(
            parent=self,
            caption="Open PassMan Vault",
            directory=f"{self.dbs_passman}",
            filter="PassMan Vaults (*.pm_vault)",
        )
        dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialog.setOption(QFileDialog.Option.ReadOnly)
        dialog.setStyleSheet("QWidget { color: black; background-color: #f0f0f0; }")

        if dialog.exec():
            opendb_dir = dialog.selectedFiles()[0]
            print(f"DBExternalAbsPath: {opendb_dir}")

        db_filename = Path(opendb_dir).stem
        # Exits if no file selected
        if not db_filename:
            return

        # Restrict search to dedicated directory
        if Path(opendb_dir).parent != Path(f"{self.dbs_passman}").absolute():
            self.path_range_err = popup_qlabel(
                "PassMan - Selection Out Of Range",
                "Only search within dbs_passman folder",
            )
            self.path_range_err.show()
        else:
            self.dbname_box.setText(db_filename)


    # Open vault and decrypt to JSON object
    def open_pdb(self, button):
        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Open:
            # Check if any fields are empty
            if not any([
                self.dbname_box.text() == "",
                self.master_pw_box.text() == "",
            ]):
                # Check if vault name contains invalid symbols
                dbname_chars = "qwertyuiopasdfghjklzxcvbnmQWERTYUIOPASDFGHJKLZXCVBNM1234567890-_"
                for char in self.dbname_box.text():
                    if char not in dbname_chars:
                        self.invalid_dbname_prompt = popup_qlabel(
                            "PassMan - Invalid Database Name",
                            "Characters allowed: letters, numbers, hyphens, underscores"
                        )
                        self.invalid_dbname_prompt.show()
                # Check if name matches an existing vault
                if not (Path(f"{self.dbs_passman}/{self.dbname_box.text()}.pm_vault").exists() and Path(f"{self.dbs_passman}/{self.dbname_box.text()}.pm_vault").is_file()):
                    self.null_file_prompt = popup_qlabel(
                        "PassMan - Database Not Found",
                        "No match found for given file name"
                    )
                    self.null_file_prompt.show()
                else:
                    # Check length of password (> 8 characters)
                    if len(self.master_pw_box.text()) < 8:
                        self.too_short_prompt = popup_qlabel(
                            "PassMan - Password Too Short",
                            "Password must be 8 characters or longer"
                        )
                        self.too_short_prompt.show()
                    else:
                        opened_db_name = self.dbname_box.text()
                        print(f"Database found! ({opened_db_name})")

                        # Derive and verify key for decryption + password validation
                        with open(f"{self.dbs_passman}/{opened_db_name}.pm_vault", "rb") as vault_file:
                            encrypted_bytes = vault_file.read()
                        try:
                            pdb_json = decrypt_passman(
                                encrypted_bytes,
                                self.master_pw_box.text()
                            )
                            # Row count = number of title keys in the JSON
                            title_arr = list(pdb_json)
                            title_count = len(title_arr)
                            self.db_view.db_table.setRowCount(title_count)
                            for row in range(title_count):
                                self.db_view.db_table.setItem(row, 0, QTableWidgetItem(str(title_arr[row])))
                                self.db_view.db_table.setItem(row, 1, QTableWidgetItem(str(pdb_json[title_arr[row]]["username"])))
                                self.db_view.db_table.setItem(row, 2, QTableWidgetItem(str(pdb_json[title_arr[row]]["passval"])))
                                self.db_view.db_table.setItem(row, 3, QTableWidgetItem(str(pdb_json[title_arr[row]]["url"])))
                                self.db_view.db_table.setItem(row, 4, QTableWidgetItem(str(pdb_json[title_arr[row]]["last_used"])))
                                self.db_view.db_table.setItem(row, 5, QTableWidgetItem(str(pdb_json[title_arr[row]]["notes"])))

                            # Clean data after loading
                            pdb_json.clear()
                            del pdb_json

                            self.new_editor.setWindowTitle(f"PassMan / Main Editor / {opened_db_name}")
                            self.new_editor.showMaximized()
                            self.current_editor.close()
                            self.close()

                        except ValueError as err:
                            print(err)
                            self.wrong_password = popup_qlabel(
                                "PassMan - Decryption Error",
                                "Wrong password. Try again",
                            )
                            self.wrong_password.show()

            else:
                self.missing_fields_prompt = popup_qlabel("PassMan - Missing Fields", "All fields must be completed")
                self.missing_fields_prompt.show()

        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Cancel:
            self.close()

# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    open_db_window = embed_opendb()
    open_db_window.show()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
