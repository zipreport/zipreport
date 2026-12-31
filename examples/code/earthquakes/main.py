# Earthquakes Example - a year of USGS earthquake data, drawn with D3.js
#
# This example demonstrates:
# - D3.js visualizations (globe, radial timeline, circle packing, cross-section, map) rendered as vector graphics
# - Data passed from Python to the browser (tojson filter)
# - Full-bleed pages with plain CSS, without PagedJS
#
# A snapshot of 2025 is bundled with the report; any other year is downloaded from the USGS earthquake catalog.
# It has no dependencies besides zipreport-lib.

import csv
import io
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

from zipreport import ZipReport
from zipreport.report import ReportFileBuilder, ReportFileLoader, ReportJob

ZIPREPORT_URL = os.getenv("ZIPREPORT_URL", "http://127.0.0.1:6543")
ZIPREPORT_KEY = os.getenv("ZIPREPORT_KEY", "zipreport-example-key-change-me-0123456789")

# Path to the report template
REPORT_PATH = Path(__file__).parent.parent.parent / "reports" / "earthquakes"

USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
MIN_MAGNITUDE = 4.5


def place_name(place):
    # "2025 Kamchatka Peninsula, Russia Earthquake" and "27 km E of Attu, Alaska" become plain place names
    place = re.sub(r"^\d{4} | Earthquake$", "", place)
    return re.sub(r"^\d+ km [NSEW]+ of ", "", place)


def download(year):
    """
    Download a year of earthquakes; each one is [day of year, longitude, latitude, depth in km, magnitude, place]
    """
    response = requests.get(USGS_URL, timeout=120, params={
        "format": "csv", "eventtype": "earthquake", "orderby": "time-asc", "minmagnitude": MIN_MAGNITUDE,
        "starttime": "{}-01-01".format(year), "endtime": "{}-01-01".format(year + 1),
    })
    response.raise_for_status()
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    quakes = []
    for row in csv.DictReader(io.StringIO(response.text)):
        when = datetime.strptime(row["time"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
        magnitude = float(row["mag"])
        quakes.append([
            round((when - start).total_seconds() / 86400, 3),
            round(float(row["longitude"]), 2), round(float(row["latitude"]), 2),
            round(float(row["depth"] or 0)), round(magnitude, 1),
            place_name(row["place"]) if magnitude >= 7 else "",
        ])
    return quakes


def load(year):
    snapshot = REPORT_PATH / "data" / "{}.json".format(year)
    if snapshot.exists():
        return json.loads(snapshot.read_text(encoding="utf-8"))
    print("Downloading {} from the USGS earthquake catalog...".format(year))
    return download(year)


def render(year, output_path):
    status, zfs = ReportFileBuilder.build_zipfs(REPORT_PATH)
    if not status.success():
        print("Error building report: {}".format(status.get_errors()))
        return False

    job = ReportJob(ReportFileLoader.load_zipfs(zfs))
    job.use_jsevent(True)
    job.set_margins("none")
    result = ZipReport(ZIPREPORT_URL, ZIPREPORT_KEY).render(job, {
        "year": year, "min_magnitude": MIN_MAGNITUDE, "quakes": load(year),
    })
    if not result.success:
        print("Error generating report: {}".format(result.error))
        return False

    with open(output_path, "wb") as f:
        f.write(result.report.read())
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) not in (1, 2):
        print("Usage: python main.py <output_file.pdf> [year]")
        sys.exit(1)

    output_file = Path(args[0])
    if output_file.exists():
        print("{} already exists".format(output_file))
        sys.exit(1)

    if not render(int(args[1]) if len(args) == 2 else 2025, output_file):
        sys.exit(1)
    print("Report generated: {}".format(output_file))
