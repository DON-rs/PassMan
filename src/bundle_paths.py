import os
import sys


def bundled_ui_path(ui_file):
    # Uses bundled path if frozen is True
    if getattr(sys, "frozen", False):
        ui_path = os.path.join(sys._MEIPASS, ui_file)
    else:
        ui_path = ui_file
    return ui_path
