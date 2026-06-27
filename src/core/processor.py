import shutil
from pathlib import Path

from src.core.exif_writer import ExifWriter
from src.core.kmz_reader import KMZReader
from src.core.report_writer import ReportWriter


class Processor:
    def __init__(
        self,
        log_callback=None,
        progress_callback=None,
        cancel_callback=None,
        exiftool_path: str | None = None,
    ):
        self.log_callback = log_callback
        self.progress_callback = progress_callback
        self.cancel_callback = cancel_callback
        self.exif_writer = ExifWriter(exiftool_path)

    def run(self, kmz_path: str, output_folder: str) -> dict:
        kmz_path = Path(kmz_path)
        output_folder = Path(output_folder)

        photos_output_folder = output_folder / "photos"
        report_path = output_folder / "report.csv"

        self._log("Starting core processor...")
        self._progress(0)

        reader = KMZReader(str(kmz_path))

        self._log("Extracting KMZ/KML...")
        kml_path, image_files = reader.extract()
        self._log(f"KML found: {kml_path}")
        self._log(f"Images found in KMZ: {len(image_files)}")
        self._progress(10)

        self._log("Reading placemarks...")
        records = reader.parse_kml(kml_path)
        self._log(f"Placemarks found: {len(records)}")
        self._progress(20)

        self._log("Copying photos to output folder...")
        image_map = self._copy_images(image_files, photos_output_folder)
        self._progress(30)

        total_photos = sum(len(record.photos) for record in records)
        processed_photos = 0

        report_rows = []

        if total_photos == 0:
            self._log("No photo references found in KML.")

        for record in records:
            if self._is_cancelled():
                self._log("Processing cancelled by user.")
                break

            if not record.photos:
                report_rows.append(
                    self._make_report_row(
                        record=record,
                        photo_name="",
                        status="NO_PHOTO_IN_PLACEMARK",
                        message="No photo reference found for this placemark.",
                        output_path="",
                    )
                )
                continue

            for photo_name in record.photos:
                if self._is_cancelled():
                    self._log("Processing cancelled by user.")
                    break

                processed_photos += 1

                self._log(f"Writing GPS to photo {processed_photos}/{total_photos}: {photo_name}")

                photo_path = image_map.get(photo_name.lower())

                if photo_path is None:
                    report_rows.append(
                        self._make_report_row(
                            record=record,
                            photo_name=photo_name,
                            status="PHOTO_NOT_FOUND_IN_KMZ",
                            message="Referenced photo was not found inside KMZ.",
                            output_path="",
                        )
                    )
                    self._update_photo_progress(processed_photos, total_photos)
                    continue

                success, message = self.exif_writer.write_gps(
                    photo_path=photo_path,
                    latitude=record.latitude,
                    longitude=record.longitude,
                    altitude=record.altitude,
                )

                status = "OK" if success else "ERROR"

                report_rows.append(
                    self._make_report_row(
                        record=record,
                        photo_name=photo_name,
                        status=status,
                        message=message,
                        output_path=str(photo_path),
                    )
                )

                self._update_photo_progress(processed_photos, total_photos)

        self._log("Writing report...")
        ReportWriter(report_path).write(report_rows)

        self._progress(100)
        self._log(f"Report saved: {report_path}")
        self._log("Core processor completed.")

        return {
            "placemarks": len(records),
            "images_found": len(image_files),
            "photos_referenced": total_photos,
            "report_path": str(report_path),
            "photos_output_folder": str(photos_output_folder),
        }

    def _copy_images(self, image_files: list[Path], output_folder: Path) -> dict[str, Path]:
        output_folder.mkdir(parents=True, exist_ok=True)

        image_map: dict[str, Path] = {}

        for image_path in image_files:
            destination = self._unique_path(output_folder / image_path.name)
            shutil.copy2(image_path, destination)

            key = image_path.name.lower()

            if key not in image_map:
                image_map[key] = destination
            else:
                self._log(f"Duplicate image name found and copied: {image_path.name}")

        return image_map

    @staticmethod
    def _unique_path(path: Path) -> Path:
        if not path.exists():
            return path

        stem = path.stem
        suffix = path.suffix
        parent = path.parent

        counter = 1

        while True:
            candidate = parent / f"{stem}_{counter}{suffix}"

            if not candidate.exists():
                return candidate

            counter += 1

    @staticmethod
    def _make_report_row(record, photo_name: str, status: str, message: str, output_path: str) -> dict:
        return {
            "station": record.station,
            "photo_name": photo_name,
            "latitude": record.latitude,
            "longitude": record.longitude,
            "altitude": record.altitude,
            "status": status,
            "message": message,
            "output_path": output_path,
        }

    def _update_photo_progress(self, processed: int, total: int) -> None:
        if total <= 0:
            return

        percent = 30 + int((processed / total) * 65)
        self._progress(min(percent, 95))

    def _log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)
        else:
            print(message)

    def _progress(self, value: int) -> None:
        if self.progress_callback:
            self.progress_callback(value)

    def _is_cancelled(self) -> bool:
        if self.cancel_callback:
            return bool(self.cancel_callback())

        return False