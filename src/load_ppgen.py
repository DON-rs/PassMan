import sys
from os import remove
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtGui import QColor, QIcon, QSyntaxHighlighter
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from bundle_paths import bundled_ui_path
from passgen_logic import func_ppgen


class separator_highlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.marked_indices = []

    def set_marked_indices(self, indices):
        self.marked_indices = indices
        self.rehighlight()

    def highlightBlock(self, text):
        block_pos = self.currentBlock().position()
        block_end = block_pos + len(text)

        highlight_format = QColor("red")

        for idx in self.marked_indices:
            if block_pos <= idx < block_end:
                relative_pos = idx - block_pos
                self.setFormat(relative_pos, 1, highlight_format)



class ppgen_main_ui(QWidget):
    # Type Hints (tokens of dynamically injected attributes can't be statically analysed by IDEs)
    output_box : QPlainTextEdit
    eye_button : QPushButton
    regen_button : QPushButton
    copy_button : QPushButton
    wordcount_SpinBox : QSpinBox
    separator_charbox : QLineEdit
    format_combo : QComboBox
    del_list : QPushButton
    add_list : QPushButton
    wordlist_combobox: QComboBox

    custom_wordlists = bundled_ui_path("custom_wordlists")
    base_wordlists = bundled_ui_path("src/base_wordlists")
    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")

    def __init__(self):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/passgen_component/ppgen.ui", self)

        # Default generator configuration
        default_word_count = 4
        self.word_count = default_word_count
        self.separator_char = " "
        self.wordlist_dir = f"{self.base_wordlists}/eff_large.wordlist"
        self.format_option = 0

        # Loads USR wordlists from custom_wordlists/
        for wl in Path(self.custom_wordlists).iterdir():
            # Add new field to wordlist_comboxbox, checks for duplicates first
            index = self.wordlist_combobox.findText(wl.name)
            if index == -1:
                self.wordlist_combobox.addItem(f"(USR): {wl.name}")
        print("Wordlists loaded")

        # Generates once during startup
        self.ppgen_output = func_ppgen(
            self.word_count,
            self.separator_char,
            self.wordlist_dir,
            self.format_option,
        )
        self.generated_passphrase = self.ppgen_output[0]
        self.separator_indices = self.ppgen_output[1]

        self.output_box.setPlainText(self.generated_passphrase)

        # Masks output when eye_button = Checked
        self.eye_button.toggled.connect(self.output_mask_toggle)
        # Regenerates output
        self.regen_button.clicked.connect(self.regen_output)
        # Updates length of output
        self.wordcount_SpinBox.valueChanged.connect(self.update_len)
        # Copies output to clipboard
        self.copy_button.clicked.connect(self.copy_output)
        # Updates separator character (defaults to SPACE)
        self.separator_charbox.textChanged.connect(self.update_separator)
        # Updates the format (Capitalise First Letter, Uppercase, Lowercase)
        self.format_combo.currentIndexChanged.connect(self.update_format)
        # Switch wordlist from combo list
        self.wordlist_combobox.currentIndexChanged.connect(self.switch_wordlists)
        # Adds word list to database
        self.add_list.clicked.connect(self.add_wordlist)
        # Removes word list from database
        self.del_list.clicked.connect(self.remove_wordlist)


    # Masks output when eye_button = Checked
    def output_mask_toggle(self, checked):
        original_txt = self.generated_passphrase
        mask = "*" * len(original_txt)
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.output_box.setPlainText(mask)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.output_box.setPlainText(original_txt)

            if self.separator_char != "":
                # Apply highlight to separators
                highlighter = separator_highlighter(self.output_box.document())
                highlighter.set_marked_indices(self.separator_indices)


    # Regenerates output
    def regen_output(self):
        if self.sender() == self.regen_button:
            self.ppgen_output = func_ppgen(
                self.word_count,
                self.separator_char,
                self.wordlist_dir,
                self.format_option,
            )
            self.generated_passphrase = self.ppgen_output[0]
            self.separator_indices = self.ppgen_output[1]

            self.output_box.setPlainText(self.generated_passphrase)

            # Apply highlight if separators exist
            if self.separator_char != "":
                highlighter = separator_highlighter(self.output_box.document())
                highlighter.set_marked_indices(self.separator_indices)

            self.eye_button.setChecked(False)


    def copy_output(self):
        QApplication.clipboard().setText(self.generated_passphrase)


    # Updates length of output
    def update_len(self, value):
        if self.sender() == self.wordcount_SpinBox:
            self.word_count = value
            # Regenerates password dynamically
            self.ppgen_output = func_ppgen(
                self.word_count,
                self.separator_char,
                self.wordlist_dir,
                self.format_option,
            )
            self.generated_passphrase = self.ppgen_output[0]
            self.separator_indices = self.ppgen_output[1]

            self.output_box.setPlainText(self.generated_passphrase)

            # Apply highlight if separators exist
            if self.separator_char != "":
                highlighter = separator_highlighter(self.output_box.document())
                highlighter.set_marked_indices(self.separator_indices)

            self.eye_button.setChecked(False)


    # Updates the separator character (defaults to SPACE)
    def update_separator(self):
        self.separator_char = self.separator_charbox.text()
        self.ppgen_output = func_ppgen(
            self.word_count,
            self.separator_char,
            self.wordlist_dir,
            self.format_option,
        )
        self.generated_passphrase = self.ppgen_output[0]
        self.separator_indices = self.ppgen_output[1]

        self.output_box.setPlainText(self.generated_passphrase)

        # Apply highlight if separators exist
        if self.separator_char != "":
            highlighter = separator_highlighter(self.output_box.document())
            highlighter.set_marked_indices(self.separator_indices)

        self.eye_button.setChecked(False)


    # Updates the format (Capitalise First Letter, Uppercase, Lowercase)
    def update_format(self):
        self.format_option = int(self.format_combo.currentIndex())
        self.ppgen_output = func_ppgen(
            self.word_count,
            self.separator_char,
            self.wordlist_dir,
            self.format_option,
        )
        self.generated_passphrase = self.ppgen_output[0]
        self.separator_indices = self.ppgen_output[1]

        self.output_box.setPlainText(self.generated_passphrase)

        # Apply highlight if separators exist
        if self.separator_char != "":
            highlighter = separator_highlighter(self.output_box.document())
            highlighter.set_marked_indices(self.separator_indices)

        self.eye_button.setChecked(False)


    # Switch wordlists from combo list
    def switch_wordlists(self):
        wordlist_name = self.wordlist_combobox.currentText()[7:]
        if wordlist_name in ("eff_large.wordlist"):
            print(f"Reserved system wordlist: {wordlist_name}")
            self.wordlist_dir = f"{self.base_wordlists}/{wordlist_name}"
            self.ppgen_output = func_ppgen(
                self.word_count,
                self.separator_char,
                self.wordlist_dir,
                self.format_option,
            )
            self.generated_passphrase = self.ppgen_output[0]

            self.output_box.setPlainText(self.generated_passphrase)
            self.eye_button.setChecked(False)
        else:
            self.wordlist_dir = f"{self.custom_wordlists}/{wordlist_name}"
            self.ppgen_output = func_ppgen(
                self.word_count,
                self.separator_char,
                self.wordlist_dir,
                self.format_option,
            )
            self.generated_passphrase = self.ppgen_output[0]

            self.output_box.setPlainText(self.generated_passphrase)
            self.eye_button.setChecked(False)


    # Adds wordlist to database
    def add_wordlist(self):
        # Open explorer popup, select wordlist and add wordlist directory to the combo list

        # Can't get native dialog to appear consistently, so resort to styling fallback (Qt internal dialog)
        dialog = QFileDialog(
            parent=self,
            caption="Open PassMan Vault",
            directory=f"{self.wordlist_dir}",
            filter="PassMan Vaults (*.pm_vault)",
        )
        dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        dialog.setOption(QFileDialog.Option.ReadOnly)
        dialog.setStyleSheet("QWidget { color: black; background-color: #f0f0f0; }")

        if dialog.exec():
            addlist_dir = dialog.selectedFiles()[0]
            print(f"DBExternalAbsPath: {addlist_dir}")

        wl_filename = Path(addlist_dir).name
        # Exits if no file selected
        if not wl_filename:
            return

        # Copies to custom_wordlist if file name not present
        if Path(addlist_dir).parent not in (
            Path(self.custom_wordlists).absolute(),
            Path(self.base_wordlists).absolute(),
        ):
            print("ParentDir not (custom_wordlist AND src/base_wordlists)")

            if Path(f"{self.custom_wordlists}/{wl_filename}").exists() and Path(f"{self.custom_wordlists}/{wl_filename}").is_file():
                print("Duplicate file name -> ignore wordlist")
            else:
                print("Unique file name -> add wordlist")
                # Stores contents in wl_file
                with open(addlist_dir, "r") as external_list:
                    wl_file = external_list.read()
                # Writes it to new wordlist using same name
                with open(f"{self.custom_wordlists}/{wl_filename}", "w") as internal_list:
                    internal_list.write(wl_file)

                # Add new field to wordlist_comboxbox, checks for duplicates first
                index = self.wordlist_combobox.findText(wl_filename)
                if index == -1:
                    self.wordlist_combobox.addItem(f"(USR): {wl_filename}")
                    self.wordlist_combobox.setCurrentIndex(self.wordlist_combobox.count() - 1)
        else:
            print("Wordlist already added")


    # Remove wordlist from database
    def remove_wordlist(self):
        # Opens dialog, select wordlist and remove wordlist from combo list
        removelist_dir, _ = QFileDialog.getOpenFileName(
            parent=self,
            caption="Remove Custom Wordlist",
            directory=f"{self.custom_wordlists}",
            filter="Wordlists, Text Files (*.wordlist *.txt);;Wordlists(*.wordlist);;Text Files (*.txt)",
            initialFilter="Wordlists, Text Files (*.wordlist *.txt)",
            options=(
                QFileDialog.Option.ReadOnly
            )
        )
        print(f"ExternalAbsPath: {removelist_dir}")

        wl_filename = Path(removelist_dir).name
        # Exits if no file selected
        if not wl_filename:
            return

        # Restrict to only search in custom_wordlists
        if Path(removelist_dir).parent == Path(self.custom_wordlists).absolute():

            if Path(f"{self.custom_wordlists}/{wl_filename}").exists() and Path(f"{self.custom_wordlists}/{wl_filename}").is_file():

                remove(Path(removelist_dir).absolute())
                print(f"{wl_filename} deleted from custom_wordlists")
                # Remove from menu
                index = self.wordlist_combobox.findText(f"(USR): {wl_filename}")
                self.wordlist_combobox.removeItem(index)
        else:
            print("You must choose wordlists in custom_wordlists folder!")



# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    ppgen_window = ppgen_main_ui()
    ppgen_window.showMaximized()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
