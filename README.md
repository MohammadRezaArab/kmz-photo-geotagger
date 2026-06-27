\# KMZ Photo Geotagger



A simple desktop tool for extracting photos from KMZ/KML files and writing GPS coordinates into each image's EXIF metadata.



This tool is designed for GIS users, geologists, field mapping teams, exploration projects, surveyors, and anyone who works with KMZ files containing georeferenced photos.



\---



\## What It Does



Many field data collection tools export photos inside KMZ files, while the photos themselves may not contain GPS metadata.



KMZ Photo Geotagger solves this problem by:



\* Reading placemark coordinates from KMZ/KML files

\* Extracting linked field photos

\* Writing GPS Latitude, Longitude, and Altitude into image EXIF metadata

\* Creating a CSV processing report

\* Keeping the application responsive during processing

\* Running ExifTool silently without opening command windows



\---



\## Main Features



\* Simple graphical user interface

\* KMZ and KML input support

\* Automatic photo extraction

\* EXIF GPS writing

\* CSV report generation

\* Progress bar and status log

\* Cancel support

\* Prevents screen sleep during processing

\* Uses ExifTool in the background



\---



\## Use Cases



\* Geological field mapping

\* Mineral exploration

\* Environmental surveys

\* Engineering site visits

\* Archaeological documentation

\* Asset inventory projects

\* GIS photo geotagging workflows



\---



\## Project Structure



```text

kmz-photo-geotagger/

│

├── main.py

├── requirements.txt

├── README.md

│

├── src/

│   ├── core/

│   │   ├── kmz\_reader.py

│   │   ├── exif\_writer.py

│   │   ├── processor.py

│   │   └── report\_writer.py

│   │

│   └── gui/

│       ├── main\_window.py

│       ├── worker.py

│       ├── about\_dialog.py

│       └── ui\_main\_window.py

│

├── resources/

│   └── ui/

│       └── main\_window.ui

│

└── tools/

&#x20;   └── exiftool.exe

```



\---



\## Requirements



\* Python 3.10 or newer

\* PySide6

\* ExifTool



Python dependencies are listed in:



```text

requirements.txt

```



\---



\## Installation for Developers



Clone the repository:



```bash

git clone https://github.com/arab-smr/kmz-photo-geotagger.git

cd kmz-photo-geotagger

```



Create a virtual environment:



```bash

python -m venv .venv

```



Activate it on Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

python -m pip install -r requirements.txt

```



Run the application:



```powershell

python main.py

```



\---



\## How to Use



1\. Open the application.

2\. Select a KMZ or KML file.

3\. Select an output folder.

4\. Click `Run`.

5\. Wait for processing to finish.

6\. Check the output folder.



The program creates:



```text

photos/

report.csv

```



The `photos` folder contains geotagged images.



The `report.csv` file contains processing status for each photo.



\---



\## Output Report



The report includes:



```text

station

photo\_name

latitude

longitude

altitude

status

message

output\_path

```



Typical status values:



```text

OK

PHOTO\_NOT\_FOUND\_IN\_KMZ

NO\_PHOTO\_IN\_PLACEMARK

ERROR

```



\---



\## Notes



\* Original KMZ files are not modified.

\* Extracted photos are copied to the output folder.

\* GPS metadata is written into the copied photos.

\* KML icons and symbol images are ignored.

\* JPG and JPEG field photos are supported in the current version.



\---



\## Roadmap



Planned improvements:



\* Standalone EXE release

\* Application icon

\* Drag and drop support

\* Better report formatting

\* Optional support for camera direction / azimuth

\* Batch KMZ processing

\* QGIS plugin version



\---



\## Author



Mohammadreza Arab



Exploration Project Manager

GIS and Geoscience Automation



GitHub: https://github.com/arab-smr



\---



\## Version



Current version:



```text

0.1.0

```



\---



\## License



License information will be added in a future release.



