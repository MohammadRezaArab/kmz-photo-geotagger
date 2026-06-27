import subprocess
import sys
from pathlib import Path


class ExifWriter:
    def __init__(self, exiftool_path: str | None = None):
        self.exiftool_path = Path(exiftool_path) if exiftool_path else self._default_exiftool_path()

    def _default_exiftool_path(self) -> Path:
        if getattr(sys, "frozen", False):
            base_dir = Path(sys._MEIPASS)
        else:
            base_dir = Path(__file__).resolve().parents[2]

        return base_dir / "tools" / "exiftool.exe"

    def check_exiftool(self) -> None:
        if not self.exiftool_path.exists():
            raise FileNotFoundError(f"ExifTool not found: {self.exiftool_path}")

    def write_gps(self, photo_path: str | Path, latitude: float, longitude: float, altitude: float = 0.0) -> tuple[bool, str]:
        self.check_exiftool()

        photo_path = Path(photo_path)

        if not photo_path.exists():
            return False, f"Photo not found: {photo_path}"

        lat_ref = "N" if latitude >= 0 else "S"
        lon_ref = "E" if longitude >= 0 else "W"

        alt_ref = "0" if altitude >= 0 else "1"

        command = [
            str(self.exiftool_path),
            "-overwrite_original",
            f"-GPSLatitude={abs(latitude)}",
            f"-GPSLatitudeRef={lat_ref}",
            f"-GPSLongitude={abs(longitude)}",
            f"-GPSLongitudeRef={lon_ref}",
            f"-GPSAltitude={abs(altitude)}",
            f"-GPSAltitudeRef={alt_ref}",
            str(photo_path),
        ]

        result = self._run_exiftool(command)

        message = (result.stdout or "") + (result.stderr or "")
        message = message.strip()

        return result.returncode == 0, message

    @staticmethod
    def _run_exiftool(command: list[str]) -> subprocess.CompletedProcess:
        creation_flags = 0

        if sys.platform.startswith("win") and hasattr(subprocess, "CREATE_NO_WINDOW"):
            creation_flags = subprocess.CREATE_NO_WINDOW

        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creation_flags,
        )