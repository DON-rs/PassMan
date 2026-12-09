from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem, QWidget

from bundle_paths import bundled_ui_path


class db_editor_ui(QWidget):
    # Type Hints (dynamically injected attributes can't be statically analysed by IDEs)
    db_table : QTableWidget

    gui_files = bundled_ui_path("src/GUI_FILES")

    def __init__(self):
        super().__init__()
        uic.loadUi(f"{self.gui_files}/db_editor_component/dbeditor.ui", self)

        """
        Problem: switching on a column sort before adding entries
        misguides PyQt's insertion of new cell data
        """

    def sort_by_column(self, column, ascending=True):
        self.db_table.sortItems(column, Qt.SortOrder.AscendingOrder if ascending else Qt.SortOrder.DescendingOrder)

    # Adds new record with fields loaded in correct columns
    def add_record(self, row_contents):
        # Revised version (temporarily disable sorting before insertion)
        self.db_table.setSortingEnabled(False)
        self.db_table.insertRow(0)
        for col, value in enumerate(row_contents):
            self.db_table.setItem(0, col, QTableWidgetItem(str(value)))
        self.db_table.setSortingEnabled(True)

    # Updated fields of the edited record
    def update_record(self, row_contents, selected_row):
        # Plan for edit_record
        # Loop over each column in the selected record then setItem() at selected_row
        for col, value in enumerate(row_contents):
            self.db_table.setItem(selected_row, col, QTableWidgetItem(str(value)))



# Execution block
def run():
    import sys
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    db_editor_window = db_editor_ui()
    db_editor_window.showMaximized()
    app.exec()

# For testing
if __name__ == "__main__":
    run()
