import sys
from datetime import datetime
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtGui import QAction, QCursor, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from bundle_paths import bundled_ui_path
from passman_crypt import decrypt_passman, encrypt_json
from popup_module import popup_qlabel
from Stable_load_dbeditor import db_editor_ui
from Stable_load_ppgen import ppgen_main_ui
from Stable_load_pwgen import pwgen_main_ui


class add_entry_ui(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    title_inpbox : QLineEdit
    usr_inpbox : QLineEdit
    passval_inpbox : QLineEdit
    url_inpbox : QLineEdit
    notes_inpbox : QPlainTextEdit
    eye_button : QPushButton
    confirmBox : QDialogButtonBox

    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")



    def __init__(self, dbviewerwidget):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/db_editor_component/add_entry.ui", self)

        self.db_view = dbviewerwidget

        # Show / hides pass value field
        self.eye_button.toggled.connect(self.passval_mask_toggle)
        # Adds each field input to corresponding column in QTableWidget of db_editor_ui
        self.confirmBox.clicked.connect(self.fetch_adds)


    # Show / hides pass value field
    def passval_mask_toggle(self, checked):
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.passval_inpbox.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.passval_inpbox.setEchoMode(QLineEdit.EchoMode.Normal)


    # Fetches field inputs to be passed in db_editor_ui.add_record()
    def fetch_adds(self, button):
        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Save:
            # Check if any fields are empty
            if any([
                self.title_inpbox.text() == "",
                self.usr_inpbox.text() == "",
                self.passval_inpbox.text() == "",
                self.url_inpbox.text() == "",
                self.notes_inpbox.toPlainText() == "",
            ]):
                self.missing_fields_prompt = popup_qlabel(
                    "PassMan - Missing Fields",
                    "All fields must be completed"
                )
                self.missing_fields_prompt.show()
            # Password >= 8 characters
            elif len(self.passval_inpbox.text()) < 8:
                self.too_short_prompt = popup_qlabel(
                    "PassMan - Password Too Short",
                    "Password must be 8 characters or longer"
                )
                self.too_short_prompt.show()
            # Checks for duplicate titles
            else:
                match_exists = False
                title_inp = self.title_inpbox.text()
                for row in range(self.db_view.db_table.rowCount()):
                    # Search Title column
                    item = self.db_view.db_table.item(row, 0)
                    if item and title_inp in item.text():
                        match_exists = True
                        break

                if match_exists:
                    self.dupentry_prompt = popup_qlabel(
                        "PassMan - Duplicate Entry Found",
                        "Use a different title name"
                    )
                    self.dupentry_prompt.show()
                else:
                    entry_contents = [
                        self.title_inpbox.text(),
                        self.usr_inpbox.text(),
                        self.passval_inpbox.text(), # Hidden from view
                        self.url_inpbox.text(),
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        self.notes_inpbox.toPlainText(),
                    ]
                    self.db_view.add_record(entry_contents)
                    self.close()

        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Cancel:
            self.close()



class edit_entry_ui(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    title_inpbox : QLineEdit
    usr_inpbox : QLineEdit
    passval_inpbox : QLineEdit
    url_inpbox : QLineEdit
    notes_inpbox : QPlainTextEdit
    eye_button : QPushButton
    confirmBox : QDialogButtonBox

    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")


    def __init__(self, dbviewerwidget):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/db_editor_component/edit_entry.ui", self)

        self.db_view = dbviewerwidget

        # Displaying the data
        menufields = (
            self.title_inpbox,
            self.usr_inpbox,
            self.passval_inpbox,
            self.url_inpbox,
            None,
            self.notes_inpbox,
        )
        selected_row = self.db_view.db_table.currentRow()
        for col in range(self.db_view.db_table.columnCount()):
            if col == 4: # skip timestamp data
                continue
            if menufields[col].__class__ == QLineEdit:
                menufields[col].setText(self.db_view.db_table.item(selected_row, col).text())
            if menufields[col].__class__ == QPlainTextEdit:
                menufields[col].setPlainText(self.db_view.db_table.item(selected_row, col).text())

        # If title didn't change, don't check for duplicate entries
        self.initial_title = self.title_inpbox.text()

        # Show / hides pass value field
        self.eye_button.toggled.connect(self.passval_mask_toggle)
        # Records edits, reloads view of edited entry
        self.confirmBox.clicked.connect(self.fetch_edits)


    # Show / hides pass_val field
    def passval_mask_toggle(self, checked):
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.passval_inpbox.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.passval_inpbox.setEchoMode(QLineEdit.EchoMode.Normal)


    # Fetches field inputs to be passed in db_editor_ui.update_record()
    def fetch_edits(self, button):
        selected_row = self.db_view.db_table.currentRow()
        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Save:
            # Cannot have empty records
            if all([
                self.title_inpbox.text() == "",
                self.usr_inpbox.text() == "",
                self.passval_inpbox.text() == "",
                self.url_inpbox.text() == "",
                self.notes_inpbox.toPlainText() == "",
            ]):
                self.missing_fields_prompt = popup_qlabel(
                    "PassMan - Empty Edit",
                    "Entry cannot be empty"
                )
                self.missing_fields_prompt.show()
            # Title cannot be empty
            elif self.title_inpbox.text() == "":
                self.missing_id = popup_qlabel(
                    "PassMan - Missing Title",
                    "Entries must have a title"
                )
                self.missing_id.show()
            # Password >= 8 characters
            elif len(self.passval_inpbox.text()) < 8:
                self.too_short_prompt = popup_qlabel(
                    "PassMan - Password Too Short",
                    "Password must be 8 characters or longer"
                )
                self.too_short_prompt.show()
            # If title didn't change, don't check for duplicate entries
            else:
                title_inp = self.title_inpbox.text()

                if title_inp == self.initial_title:
                    entry_contents = [
                        self.title_inpbox.text(),
                        self.usr_inpbox.text(),
                        self.passval_inpbox.text(), # Hidden from view
                        self.url_inpbox.text(),
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        self.notes_inpbox.toPlainText(),
                    ]
                    self.db_view.update_record(entry_contents, selected_row)
                    self.close()
                else:
                    match_exists = False
                    for row in range(self.db_view.db_table.rowCount()):
                    # Title field is the primary key
                        item = self.db_view.db_table.item(row, 0)
                        if item and title_inp in item.text():
                            match_exists = True
                            break

                    if match_exists:
                        self.dupentry_prompt = popup_qlabel(
                            "PassMan - Duplicate Entry Found",
                            "Use a different title name"
                        )
                        self.dupentry_prompt.show()
                    else:
                        entry_contents = [
                            self.title_inpbox.text(),
                            self.usr_inpbox.text(),
                            self.passval_inpbox.text(), # Hidden from view
                            self.url_inpbox.text(),
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            self.notes_inpbox.toPlainText(),
                        ]
                        self.db_view.update_record(entry_contents, selected_row)
                        self.close()

        if self.confirmBox.standardButton(button) == QDialogButtonBox.StandardButton.Cancel:
            self.close()



class confirm_save_ui(QDialog):
    master_pw_box : QLineEdit
    eye_button : QPushButton
    confirmBox : QDialogButtonBox

    dbs_passman = bundled_ui_path("dbs_passman")
    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")

    def __init__(self, db_name):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/main_editor_component/saving_pw_dialog.ui", self)

        self.db_name = db_name
        self.valid_flag = False

        # Show / hides pass_val field
        self.eye_button.toggled.connect(self.passval_mask_toggle)


    # Show / hides pass_val field
    def passval_mask_toggle(self, checked):
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.master_pw_box.setEchoMode(QLineEdit.EchoMode.Password)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.master_pw_box.setEchoMode(QLineEdit.EchoMode.Normal)

    # For exec(), split the button handling
    # When "Save" button clicked
    def save_accept(self):
        try:
            # Derives key and compares with master key
            with open(f"{self.dbs_passman}/{self.db_name}.pm_vault", "rb") as vault_file:
                initial_enc = vault_file.read()
            pdb_json = decrypt_passman(
                initial_enc,
                self.master_pw_box.text()
            )
            # Clean after verification
            pdb_json.clear()
            del pdb_json

            self.valid_flag = True
            self.accept()

        except ValueError as err:
            # Flag error if incorrect password / corrupted file
            print(err)
            self.wrong_password = popup_qlabel(
                "PassMan - Decryption Error",
                "Wrong password. Try again"
            )
            self.wrong_password.show()


    # When "Cancel" button clicked
    def save_reject(self):
        self.reject()



class main_editor_ui(QMainWindow):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    pwgen_vbox : QVBoxLayout
    ppgen_vbox : QVBoxLayout
    dbview_vbox : QVBoxLayout
    entryinfo_vbox : QVBoxLayout
    actionAdd_Entry : QAction
    actionEdit_Entry : QAction
    actionDelete_Entry : QAction
    actionNew_Database : QAction
    actionOpen_Database : QAction
    actionSave : QAction

    title_asc : QAction
    usr_asc : QAction
    url_asc : QAction
    lastused_asc : QAction

    title_dsc : QAction
    usr_dsc : QAction
    url_dsc : QAction
    lastused_dsc : QAction

    dbs_passman = bundled_ui_path("dbs_passman")
    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")

    def __init__(self):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/main_editor_component/main_editor.ui", self)

        # For embedding components, setup UI files as QWidget instead of QMainWindow
        # Always instantiate and store in a reference, so instance
        self.embedded_dbviewer = db_editor_ui()
        self.embedded_pwgen = pwgen_main_ui()
        self.embedded_ppgen = ppgen_main_ui()

        self.dbview_vbox.addWidget(self.embedded_dbviewer)
        self.pwgen_vbox.addWidget(self.embedded_pwgen)
        self.ppgen_vbox.addWidget(self.embedded_ppgen)

        # Hide password column for security
        self.embedded_dbviewer.db_table.setColumnHidden(2, True)

        # Summons Create Database menu
        self.actionNew_Database.triggered.connect(self.new_database_integrated)
        # Summons Open Database menu
        self.actionOpen_Database.triggered.connect(self.open_database_integrated)
        # Saves session changes to current database
        self.actionSave.triggered.connect(self.save_changes)

        # Summons Add Entry menu
        self.actionAdd_Entry.triggered.connect(self.show_addentry)
        # Summons Edit Entry menu
        self.actionEdit_Entry.triggered.connect(self.show_editentry)
        # Save changes to an existing database
        self.actionDelete_Entry.triggered.connect(self.del_records)

        # Opens context menu
        self.embedded_dbviewer.db_table.customContextMenuRequested.connect(self.rc_contextmenu)

        # Sorts entries through menu bar
        self.title_asc.triggered.connect(self.sort_flagging)
        self.usr_asc.triggered.connect(self.sort_flagging)
        self.url_asc.triggered.connect(self.sort_flagging)
        self.lastused_asc.triggered.connect(self.sort_flagging)

        self.title_dsc.triggered.connect(self.sort_flagging)
        self.usr_dsc.triggered.connect(self.sort_flagging)
        self.url_dsc.triggered.connect(self.sort_flagging)
        self.lastused_dsc.triggered.connect(self.sort_flagging)


    # Summons Add Entry menu
    def show_addentry(self):
        self.add_entry_window = add_entry_ui(self.embedded_dbviewer)
        self.add_entry_window.show()


    # Summons Edit Entry menu
    def show_editentry(self):
        # Check if a record selected
        if self.embedded_dbviewer.db_table.currentRow() == -1:
            self.null_edit = popup_qlabel(
                "PassMan - No Record Selected",
                "Please select record(s) to edit"
            )
            self.null_edit.show()
        else:
            self.edit_entry_window = edit_entry_ui(self.embedded_dbviewer)
            self.edit_entry_window.show()


    # Summons Create Database menu
    def new_database_integrated(self):
        from Stable_load_editor_createdb import embed_createdb
        self.embedded_create = embed_createdb(self)
        self.embedded_create.show()
        # Use separate load file for within Main Editor


    # Summons Open Database menu
    def open_database_integrated(self):
        from Stable_load_editor_opendb import embed_opendb
        self.embedded_open = embed_opendb(self)
        self.embedded_open.show()
        # Use separate load file for within Main Editor


    # Save changes to an existing database
    def save_changes(self):
        current_state = {}
        # PassMan / Main Editor / mock_database
        db_name = self.windowTitle()[24:] # Gets name from title bar
        print(f"Database name: {db_name}")

        self.confirm_save = confirm_save_ui(db_name)

        self.confirm_save.confirmBox.accepted.connect(
            lambda: self.confirm_save.save_accept()
        )
        self.confirm_save.confirmBox.rejected.connect(
            lambda: self.confirm_save.save_reject()
        )
        # Perform save when:
            # 1) Save button clicked
            # 2) Correct master password
            # 3) Database path exists
        if self.confirm_save.exec() == QDialog.DialogCode.Accepted:
            print(f"Valid flag: {self.confirm_save.valid_flag}")
            if self.confirm_save.valid_flag == True:

                if Path(f"{self.dbs_passman}/{db_name}.pm_vault").exists() and Path(f"{self.dbs_passman}/{db_name}.pm_vault").is_file():

                    for row in range(self.embedded_dbviewer.db_table.rowCount()):
                        title_id = self.embedded_dbviewer.db_table.item(row, 0).text()

                        username_val = self.embedded_dbviewer.db_table.item(row, 1).text()
                        pass_val = self.embedded_dbviewer.db_table.item(row, 2).text()
                        url_val = self.embedded_dbviewer.db_table.item(row, 3).text()
                        lastused_val = self.embedded_dbviewer.db_table.item(row, 4).text()
                        notes_val = self.embedded_dbviewer.db_table.item(row, 5).text()

                        current_state.update(
                            {
                                f"{title_id}": {
                                    "username": f"{username_val}",
                                    "passval": f"{pass_val}",
                                    "url": f"{url_val}",
                                    "last_used": f"{lastused_val}",
                                    "notes": f"{notes_val}"
                                }
                            }
                        )
                    master_pw = self.confirm_save.master_pw_box.text()
                    new_enc = encrypt_json(
                        current_state,
                        master_pw
                    )
                    with open(f"{self.dbs_passman}/{db_name}.pm_vault", "wb") as saveat_db:
                        saveat_db.write(new_enc)
                    self.save_success = popup_qlabel(
                        "PassMan - Save Success",
                        f"Changes saved: {db_name}"
                    )
                    self.save_success.show()
            else:
                self.null_db = popup_qlabel(
                    "PassMan - File Not Found",
                    f"No database found: {db_name}",
                )
                self.null_db.show()


    # Flags sort clicked, passes to sort_by_column to sort
    def sort_flagging(self):
        action = self.sender()
        # Mapping of row + ascending_order
        mapping = {
            self.title_asc: (0, True),
            self.title_dsc: (0, False),
            self.usr_asc: (1, True),
            self.usr_dsc: (1, False),
            self.url_asc: (3, True),
            self.url_dsc: (3, False),
            self.lastused_asc: (4, True),
            self.lastused_dsc: (4, False),
        }
        if action in mapping:
            column, ascending = mapping[action]
            self.embedded_dbviewer.sort_by_column(column, ascending)


    # Opens context menu
    def rc_contextmenu(self, mouse_pos):
        self.moused_item = self.embedded_dbviewer.db_table.itemAt(mouse_pos)
        if not self.moused_item:
            return

        menu = QMenu(self)
        menu.setStyleSheet(
            """
            background-color: #f0f0f0;
            color: black;
            selection-color: green;
            border: 2px solid #707070;
            """
        )
        actionPassval_Copy = menu.addAction("Copy password")
        actionPassval_Copy.triggered.connect(self.copy_passval)
        menu.exec(QCursor.pos())


    # Copies selected pass_val to clipboard
    def copy_passval(self):
        if hasattr(self, "moused_item") and self.moused_item:
            passval = self.embedded_dbviewer.db_table.item(self.moused_item.row(), 2).text()
            QApplication.clipboard().setText(passval)


    # Delete selected records from database
    def del_records(self):
        # Check if a record selected
        if self.embedded_dbviewer.db_table.currentRow() == -1:
            self.null_delete = popup_qlabel(
                "PassMan - No Record Selected",
                "Please select record(s) to delete"
            )
            self.null_delete.show()
        else:
            # Bottom to top
            selected_rows = list(reversed([idx.row() for idx in self.embedded_dbviewer.db_table.selectionModel().selectedRows()]))
            for row in selected_rows:
                self.embedded_dbviewer.db_table.removeRow(row)
            # Executes after for loop
            print(f"Rows deleted: {selected_rows}")



# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    main_editor_window = main_editor_ui()
    main_editor_window.showMaximized()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
