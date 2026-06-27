import csv
from pathlib import Path


class ReportWriter:
    def __init__(self, report_path: str | Path):
        self.report_path = Path(report_path)

    def write(self, rows: list[dict]) -> None:
        self.report_path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = [
            "station",
            "photo_name",
            "latitude",
            "longitude",
            "altitude",
            "status",
            "message",
            "output_path",
        ]

        with open(self.report_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)