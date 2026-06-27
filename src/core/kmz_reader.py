import html
import re
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET


@dataclass
class PlacemarkRecord:
    station: str
    latitude: float
    longitude: float
    altitude: float
    photos: list[str]


class KMZReader:
    def __init__(self, kmz_path: str):
        self.kmz_path = Path(kmz_path)

    def extract(self) -> tuple[Path, list[Path]]:
        if not self.kmz_path.exists():
            raise FileNotFoundError(f"KMZ file not found: {self.kmz_path}")

        temp_dir = Path(tempfile.mkdtemp(prefix="kmz_geotagger_"))

        if self.kmz_path.suffix.lower() == ".kmz":
            with zipfile.ZipFile(self.kmz_path, "r") as zip_file:
                zip_file.extractall(temp_dir)
        elif self.kmz_path.suffix.lower() == ".kml":
            temp_kml = temp_dir / self.kmz_path.name
            temp_kml.write_bytes(self.kmz_path.read_bytes())
        else:
            raise ValueError("Input file must be .kmz or .kml")

        kml_files = list(temp_dir.rglob("*.kml"))
        if not kml_files:
            raise FileNotFoundError("No KML file found inside KMZ.")

        image_files = []
        seen_images = set()

        for file_path in temp_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                key = str(file_path.resolve()).lower()

                if key not in seen_images:
                    seen_images.add(key)
                    image_files.append(file_path)
                
        return kml_files[0], image_files

    def parse_kml(self, kml_path: Path) -> list[PlacemarkRecord]:
        tree = ET.parse(kml_path)
        root = tree.getroot()

        namespace = {"kml": "http://www.opengis.net/kml/2.2"}
        records: list[PlacemarkRecord] = []

        for placemark in root.findall(".//kml:Placemark", namespace):
            station = self._get_station_name(placemark, namespace)
            coordinates = self._get_coordinates(placemark, namespace)

            if coordinates is None:
                continue

            longitude, latitude, altitude = coordinates
            photos = self._extract_photo_names(placemark)

            records.append(
                PlacemarkRecord(
                    station=station,
                    latitude=latitude,
                    longitude=longitude,
                    altitude=altitude,
                    photos=photos,
                )
            )

        return records

    @staticmethod
    def _get_station_name(placemark, namespace: dict) -> str:
        name_node = placemark.find("kml:name", namespace)

        if name_node is not None and name_node.text:
            return name_node.text.strip()

        return ""

    @staticmethod
    def _get_coordinates(placemark, namespace: dict) -> tuple[float, float, float] | None:
        coord_node = placemark.find(".//kml:coordinates", namespace)

        if coord_node is None or not coord_node.text:
            return None

        first_coord = coord_node.text.strip().split()[0]
        parts = first_coord.split(",")

        if len(parts) < 2:
            return None

        longitude = float(parts[0])
        latitude = float(parts[1])
        altitude = float(parts[2]) if len(parts) > 2 and parts[2] else 0.0

        return longitude, latitude, altitude

    @staticmethod
    def _extract_photo_names(placemark) -> list[str]:
        xml_text = ET.tostring(placemark, encoding="unicode")
        xml_text = html.unescape(xml_text)

        found = re.findall(
            r'[^"\'<>\s]+?\.(?:jpg|jpeg|png)',
            xml_text,
            flags=re.IGNORECASE,
        )

        raw_names = []

        for item in found:
            name = KMZReader._clean_photo_name(item)

            if name:
                raw_names.append(name)

        raw_lower_set = {name.lower() for name in raw_names}

        photo_names = []
        seen = set()

        for name in raw_names:
            lower_name = name.lower()
            suffix = Path(name).suffix.lower()

            # Skip KML icons and symbols. These are not field photos.
            if lower_name.startswith("icon_"):
                continue

            # For version 1, only process real field photos.
            # PNG files inside KMZ are usually icons, not camera photos.
            if suffix not in {".jpg", ".jpeg"}:
                continue

            # Some KMZ exports store both:
            # inc_2026-...JPG
            # 2026-...JPG
            # The real file is usually the inc_ version.
            if not lower_name.startswith("inc_"):
                inc_version = f"inc_{lower_name}"

                if inc_version in raw_lower_set:
                    continue

            if lower_name not in seen:
                seen.add(lower_name)
                photo_names.append(name)

        return photo_names
    @staticmethod
    def _clean_photo_name(value: str) -> str:
        value = unquote(value.strip())
        value = value.replace("\\", "/")
        value = value.split("/")[-1]
        value = value.strip()

        return value