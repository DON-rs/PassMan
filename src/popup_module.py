from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QLabel

from bundle_paths import bundled_ui_path


# For error / notice pop-ups
def popup_qlabel(
    window_title : str,
    message : str,
):
    gui_svgs =  bundled_ui_path("src/GUI_SVGS")
    label_instance = QLabel()
    label_instance.setWindowTitle(window_title)
    label_instance.setWindowIcon(QIcon(f"{gui_svgs}/lock_titlebar_icon.svg"))
    label_instance.setText(message)
    label_instance.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label_instance.setFixedSize(350,80)
    label_instance.setWindowModality(Qt.WindowModality.ApplicationModal)

    return label_instance
