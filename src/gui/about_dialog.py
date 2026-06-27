from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox


APP_NAME = "KMZ Photo Geotagger"
APP_VERSION = "0.1.1"
AUTHOR = "Mohammadreza Arab"
GITHUB = "https://github.com/arab-smr"


def show_about_dialog(parent=None):
    text = f"""
<b>{APP_NAME}</b><br>
Version: {APP_VERSION}<br><br>

Extract photos from KMZ files and write GPS coordinates into image EXIF metadata.<br><br>

Designed for GIS, geology, field mapping, and exploration workflows.<br><br>

<b>Author:</b><br>
{AUTHOR}<br><br>

<b>GitHub:</b><br>
<a href="{GITHUB}">{GITHUB}</a>
"""

    msg = QMessageBox(parent)
    msg.setWindowTitle(f"About {APP_NAME}")
    msg.setTextFormat(Qt.RichText)
    msg.setText(text)
    msg.setIcon(QMessageBox.Information)
    msg.exec()
