from src.gui.about_dialog import show_about_dialog
from datetime import datetime

from PySide6.QtCore import QThread
from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox

from src.gui.ui_main_window import Ui_MainWindow
from src.gui.worker import ProcessorWorker


APP_NAME = "KMZ Photo Geotagger"
APP_VERSION = "0.1.0"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.thread = None
        self.worker = None

        self.setWindowTitle(APP_NAME)
        self.setFixedSize(self.size())

        self.ui.progressBar.setValue(0)
        self.ui.txtLog.setReadOnly(True)
        self.ui.btnCancel.setEnabled(False)

        self.statusBar().showMessage("Ready")

        self._connect_signals()
        self.log("Application started.")

    def show_about(self):
        show_about_dialog(self)

    def _connect_signals(self):
        self.ui.btnBrowseKmz.clicked.connect(self.browse_kmz_file)
        self.ui.btnBrowseOutput.clicked.connect(self.browse_output_folder)
        self.ui.btnRun.clicked.connect(self.start_processing)
        self.ui.btnCancel.clicked.connect(self.cancel_processing)
        self.ui.actionAbout.triggered.connect(self.show_about)

    def log(self, message):
        time_text = datetime.now().strftime("%H:%M:%S")
        self.ui.txtLog.appendPlainText(f"[{time_text}] {message}")

        scroll_bar = self.ui.txtLog.verticalScrollBar()
        scroll_bar.setValue(scroll_bar.maximum())

    def browse_kmz_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select KMZ File",
            "",
            "KMZ Files (*.kmz);;KML Files (*.kml);;All Files (*.*)"
        )

        if file_path:
            self.ui.txtKmzFile.setText(file_path)
            self.log(f"KMZ selected: {file_path}")
            self.statusBar().showMessage("KMZ file selected.")

    def browse_output_folder(self):
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder"
        )

        if folder_path:
            self.ui.txtOutputFolder.setText(folder_path)
            self.log(f"Output folder selected: {folder_path}")
            self.statusBar().showMessage("Output folder selected.")

    def start_processing(self):
        kmz_file = self.ui.txtKmzFile.text().strip()
        output_folder = self.ui.txtOutputFolder.text().strip()

        if not kmz_file:
            QMessageBox.warning(self, "Missing KMZ File", "Please select a KMZ file.")
            return

        if not output_folder:
            QMessageBox.warning(self, "Missing Output Folder", "Please select an output folder.")
            return

        self.ui.btnRun.setEnabled(False)
        self.ui.btnCancel.setEnabled(True)
        self.ui.progressBar.setValue(0)

        self.statusBar().showMessage("Processing...")
        self.log("Processing started...")

        self.thread = QThread(self)
        self.worker = ProcessorWorker(kmz_file, output_folder)

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)

        self.worker.log_message.connect(self.log)
        self.worker.progress_changed.connect(self.ui.progressBar.setValue)
        self.worker.finished.connect(self.processing_finished)
        self.worker.error.connect(self.processing_error)

        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.thread.quit)

        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.error.connect(self.worker.deleteLater)

        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.thread_finished)

        self.thread.start()

    def cancel_processing(self):
        if self.worker:
            self.worker.cancel()

        self.ui.btnCancel.setEnabled(False)
        self.statusBar().showMessage("Cancelling...")
        self.log("Cancel button clicked.")

    def processing_finished(self, result):
        self.ui.progressBar.setValue(100)

        self.log("Processing finished.")
        self.log(f"Placemarks: {result.get('placemarks', 0)}")
        self.log(f"Images found: {result.get('images_found', 0)}")
        self.log(f"Photos referenced: {result.get('photos_referenced', 0)}")
        self.log(f"Report: {result.get('report_path', '')}")
        self.log(f"Output photos: {result.get('photos_output_folder', '')}")

        if result.get("cancelled"):
            self.statusBar().showMessage("Cancelled.")
            self.log("Processing was cancelled by user.")
        else:
            self.statusBar().showMessage("Completed.")

        self.ui.btnRun.setEnabled(True)
        self.ui.btnCancel.setEnabled(False)

    def processing_error(self, error_message):
        self.log("ERROR:")
        self.log(error_message)

        self.statusBar().showMessage("Failed.")

        QMessageBox.critical(
            self,
            "Processing Error",
            "An error occurred during processing.\n\nCheck the Status Log for details."
        )

        self.ui.btnRun.setEnabled(True)
        self.ui.btnCancel.setEnabled(False)

    def thread_finished(self):
        self.thread = None
        self.worker = None