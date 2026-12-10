import sys

from PyQt6 import uic
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from bundle_paths import bundled_ui_path
from passgen_logic import func_pwgen


class pwgen_main_ui(QWidget):
    # Type Hints (tokens of dynamically injected attributes can't be statically analysed by IDEs)
    output_box : QPlainTextEdit
    eye_button : QPushButton
    regen_button : QPushButton
    copy_button: QPushButton
    length_SpinBox : QSpinBox
    toggle_uppercase : QPushButton
    toggle_lowercase : QPushButton
    toggle_digits : QPushButton
    toggle_bracket_symbols: QPushButton
    toggle_quote_symbols: QPushButton
    toggle_dot_symbols: QPushButton
    toggle_line_symbols: QPushButton
    toggle_op_symbols: QPushButton
    toggle_misc_symbols: QPushButton
    extrachar_box: QPlainTextEdit
    excludechar_box: QPlainTextEdit
    fallback_status: QLabel

    gui_files = bundled_ui_path("src/GUI_FILES")
    gui_svgs = bundled_ui_path("src/GUI_SVGS")

    def __init__(self):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/passgen_component/pwgen.ui", self)

        # Default generator configuration
        default_len = 8
        self.pass_len = default_len
        self.add_upper = True
        self.add_lower = True
        self.add_digits = False
        self.add_bracket_symbols = False
        self.add_quote_symbols = False
        self.add_dot_symbols = False
        self.add_line_symbols = False
        self.add_op_symbols = False
        self.add_misc_symbols = False
        self.custom_include = ""
        self.custom_exclude = ""

        # Assume all toggles unlocked before checks
        self.toggle_lock_states_initial = {
            "letters_lower" : [False, self.toggle_lowercase],
            "letters_upper" : [False, self.toggle_uppercase],
            "digits" : [False, self.toggle_digits],
            "bracket_symbols" : [False, self.toggle_bracket_symbols],
            "quote_symbols" : [False, self.toggle_quote_symbols],
            "dot_symbols" : [False, self.toggle_dot_symbols],
            "line_symbols" : [False, self.toggle_line_symbols],
            "op_symbols" : [False, self.toggle_op_symbols],
            "misc_symbols" : [False, self.toggle_misc_symbols],
        }

        # Generates once during startup
        self.pwgen_output = func_pwgen(
            self.pass_len,
            self.add_upper,
            self.add_lower,
            self.add_digits,
            self.add_bracket_symbols,
            self.add_quote_symbols,
            self.add_dot_symbols,
            self.add_line_symbols,
            self.add_op_symbols,
            self.add_misc_symbols,
            self.custom_include,
            self.custom_exclude,
        )
        self.generated_password = self.pwgen_output[0]
        self.output_box.setPlainText(self.generated_password)

        # Toggle inclusion of uppercase
        self.toggle_uppercase.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of lowercase
        self.toggle_lowercase.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of digits
        self.toggle_digits.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of brackets
        self.toggle_bracket_symbols.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of quotation marks
        self.toggle_quote_symbols.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of dot symbols (period, comma, colon, semicolon)
        self.toggle_dot_symbols.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of line symbols (backslash, slash, pipe, underscore, hyphen)
        self.toggle_line_symbols.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of operator symbols (plus, greater, lesser, asterisk, exclamation, question, equals)
        self.toggle_op_symbols.toggled.connect(self.toggle_charsets)
        # Toggle inclusion of miscellaneous symbols (hash, dollar, percent, ampersand, at, caret, backtick, tilda)
        self.toggle_misc_symbols.toggled.connect(self.toggle_charsets)


        # Masks output when eye_button = Checked
        self.eye_button.toggled.connect(self.output_mask_toggle)
        # Regenerates output
        self.regen_button.clicked.connect(self.regen_output)
        # Updates length of output
        self.length_SpinBox.valueChanged.connect(self.update_len)
        # Copies output to clipboard
        self.copy_button.clicked.connect(self.copy_output)

        # Includes user-typed characters in the composite character_set
        self.extrachar_box.textChanged.connect(self.add_custom_chars)
        # Excludes user-typed characters from the composite character_set
        self.excludechar_box.textChanged.connect(self.remove_custom_chars)

    def toggle_charsets(self, checked):
        # If any toggle is off,  makes sure at least one toggle stays on

        if (
            not checked and
            # Check if all toggles are off
            not any([
                self.toggle_uppercase.isChecked(),
                self.toggle_lowercase.isChecked(),
                self.toggle_digits.isChecked(),
                self.toggle_bracket_symbols.isChecked(),
                self.toggle_quote_symbols.isChecked(),
                self.toggle_dot_symbols.isChecked(),
                self.toggle_line_symbols.isChecked(),
                self.toggle_op_symbols.isChecked(),
                self.toggle_misc_symbols.isChecked(),
            ])
        ):
            # Re-check the toggle that was just unchecked to prevent all off
            self.sender().setChecked(True)

        self.add_upper = self.toggle_uppercase.isChecked()
        self.add_lower = self.toggle_lowercase.isChecked()
        self.add_digits = self.toggle_digits.isChecked()
        self.add_bracket_symbols = self.toggle_bracket_symbols.isChecked()
        self.add_quote_symbols = self.toggle_quote_symbols.isChecked()
        self.add_dot_symbols = self.toggle_dot_symbols.isChecked()
        self.add_line_symbols = self.toggle_line_symbols.isChecked()
        self.add_op_symbols = self.toggle_op_symbols.isChecked()
        self.add_misc_symbols = self.toggle_misc_symbols.isChecked()

        self.pwgen_output = func_pwgen(
            self.pass_len,
            self.add_upper,
            self.add_lower,
            self.add_digits,
            self.add_bracket_symbols,
            self.add_quote_symbols,
            self.add_dot_symbols,
            self.add_line_symbols,
            self.add_op_symbols,
            self.add_misc_symbols,
            self.custom_include,
            self.custom_exclude,
        )
        self.generated_password = self.pwgen_output[0]
        self.output_box.setPlainText(self.generated_password)

    # Masks output when eye_button = Checked
    def output_mask_toggle(self, checked):
        original_txt = self.generated_password
        mask = "*" * len(original_txt)
        if checked:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_off.svg"))
            self.output_box.setPlainText(mask)
        else:
            self.eye_button.setIcon(QIcon(f"{self.gui_svgs}/eye_on.svg"))
            self.output_box.setPlainText(original_txt)

    # Regenerates output
    def regen_output(self):
        if self.sender() == self.regen_button:
            self.pwgen_output = func_pwgen(
                self.pass_len,
                self.add_upper,
                self.add_lower,
                self.add_digits,
                self.add_bracket_symbols,
                self.add_quote_symbols,
                self.add_dot_symbols,
                self.add_line_symbols,
                self.add_op_symbols,
                self.add_misc_symbols,
                self.custom_include,
                self.custom_exclude,
            )
            self.generated_password = self.pwgen_output[0]
            self.output_box.setPlainText(self.generated_password)
            self.eye_button.setChecked(False)

    def copy_output(self):
        QApplication.clipboard().setText(self.generated_password)

    # Updates length of output
    def update_len(self, value):
        if self.sender() == self.length_SpinBox:
            self.pass_len = value
            # Regenerates password dynamically
            self.pwgen_output = func_pwgen(
                self.pass_len,
                self.add_upper,
                self.add_lower,
                self.add_digits,
                self.add_bracket_symbols,
                self.add_quote_symbols,
                self.add_dot_symbols,
                self.add_line_symbols,
                self.add_op_symbols,
                self.add_misc_symbols,
                self.custom_include,
                self.custom_exclude,
            )
            self.generated_password = self.pwgen_output[0]
            self.output_box.setPlainText(self.generated_password)
            self.eye_button.setChecked(False)

    # Includes user-typed characters in the composite character_set
    def add_custom_chars(self):
        self.custom_include = self.extrachar_box.toPlainText()
        self.pwgen_output = func_pwgen(
            self.pass_len,
            self.add_upper,
            self.add_lower,
            self.add_digits,
            self.add_bracket_symbols,
            self.add_quote_symbols,
            self.add_dot_symbols,
            self.add_line_symbols,
            self.add_op_symbols,
            self.add_misc_symbols,
            self.custom_include,
            self.custom_exclude,
        )
        self.generated_password = self.pwgen_output[0]
        self.output_box.setPlainText(self.generated_password)

    # Excludes user-typed characters from the composite character set
    def remove_custom_chars(self):
        self.custom_exclude = self.excludechar_box.toPlainText()

        self.pwgen_output = func_pwgen(
            self.pass_len,
            self.add_upper,
            self.add_lower,
            self.add_digits,
            self.add_bracket_symbols,
            self.add_quote_symbols,
            self.add_dot_symbols,
            self.add_line_symbols,
            self.add_op_symbols,
            self.add_misc_symbols,
            self.custom_include,
            self.custom_exclude,

        )
        self.generated_password = self.pwgen_output[0]

        # Fetches updated lock states from passgen_logic.py
        self.toggle_lock_states_new = self.pwgen_output[1]

        print(self.toggle_lock_states_new)

        for toggle in self.toggle_lock_states_new:
            if self.toggle_lock_states_new[toggle] == True:
                print(f"{toggle} LOCKED")
                self.toggle_lock_states_initial[toggle][1].setEnabled(False)
            else:
                self.toggle_lock_states_initial[toggle][1].setEnabled(True)

        # Fallback toggle when only the locked toggle was enabled previously
        self.fallback_flag = self.pwgen_output[2]
        if self.fallback_flag == True:
            self.toggle_uppercase.setChecked(True)
            self.fallback_status.setText("Fallback Status: ENABLED")
            print("FALLBACK ENABLED")
        else:
            self.fallback_status.setText("Fallback Status: DISABLED")

        self.output_box.setPlainText(self.generated_password)



# Execution block
def run():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    pwgen_window = pwgen_main_ui()
    pwgen_window.showMaximized()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
