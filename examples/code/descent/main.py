# Descent Example - an illustrated, data-driven field report
#
# This example demonstrates:
# - Full-bleed pages with PagedJS, including page numbers and a table of contents placed at true scale
# - Vector artwork generated in Python while the template is rendered (svg filter)
# - Charts drawn in the browser from report data (tojson filter)
# - Fonts bundled within the report
#
# It has no dependencies besides zipreport-lib.

import json
import os
import sys
from pathlib import Path

import artwork
from zipreport import ZipReport
from zipreport.report import ReportFileBuilder, ReportFileLoader, ReportJob

ZIPREPORT_URL = os.getenv("ZIPREPORT_URL", "http://127.0.0.1:6543")
ZIPREPORT_KEY = os.getenv("ZIPREPORT_KEY", "zipreport-example-key-change-me-0123456789")

# Path to the report template
REPORT_PATH = Path(__file__).parent.parent.parent / "reports" / "descent"


def render(output_path):
    status, zfs = ReportFileBuilder.build_zipfs(REPORT_PATH)
    if not status.success():
        print("Error building report: {}".format(status.get_errors()))
        return False

    with open(REPORT_PATH / "data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # artwork callbacks, executed when the template is rendered
    data["art_cover"] = artwork.cover
    data["art_overview"] = artwork.overview
    for zone in data["zones"]:
        zone["art"] = getattr(artwork, zone["id"])

    job = ReportJob(ReportFileLoader.load_zipfs(zfs))
    job.use_jsevent(True)
    job.set_margins("none")
    result = ZipReport(ZIPREPORT_URL, ZIPREPORT_KEY).render(job, data)
    if not result.success:
        print("Error generating report: {}".format(result.error))
        return False

    with open(output_path, "wb") as f:
        f.write(result.report.read())
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) != 1:
        print("Usage: python main.py <output_file.pdf>")
        sys.exit(1)

    output_file = Path(args[0])
    if output_file.exists():
        print("{} already exists".format(output_file))
        sys.exit(1)

    if not render(output_file):
        sys.exit(1)
    print("Report generated: {}".format(output_file))
