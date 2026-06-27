import ctypes
import sys
import traceback

from PySide6.QtCore import QObject, Signal, Slot

from src.core.processor import Processor


class ProcessorWorker(QObject):
    log_message = Signal(str)
    progress_changed = Signal(int)
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, kmz_path: str, output_folder: str):
        super().__init__()

        self.kmz_path = kmz_path
        self.output_folder = output_folder
        self._cancel_requested = False

    @Slot()
    def run(self):
        self._prevent_sleep()

        try:
            processor = Processor(
                log_callback=self.log_message.emit,
                progress_callback=self.progress_changed.emit,
                cancel_callback=self.is_cancel_requested,
            )

            result = processor.run(
                kmz_path=self.kmz_path,
                output_folder=self.output_folder,
            )

            result["cancelled"] = self._cancel_requested
            self.finished.emit(result)

        except Exception:
            self.error.emit(traceback.format_exc())

        finally:
            self._restore_sleep()

    @Slot()
    def cancel(self):
        self._cancel_requested = True
        self.log_message.emit("Cancel requested. Waiting for current photo to finish...")

    def is_cancel_requested(self) -> bool:
        return self._cancel_requested

    @staticmethod
    def _prevent_sleep():
        if not sys.platform.startswith("win"):
            return

        ES_CONTINUOUS = 0x80000000
        ES_SYSTEM_REQUIRED = 0x00000001
        ES_DISPLAY_REQUIRED = 0x00000002

        ctypes.windll.kernel32.SetThreadExecutionState(
            ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
        )

    @staticmethod
    def _restore_sleep():
        if not sys.platform.startswith("win"):
            return

        ES_CONTINUOUS = 0x80000000
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)