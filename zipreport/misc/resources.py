import posixpath
from urllib.parse import unquote

from zipreport.fileutils import FsError


def find_resource(report, url: str):
    """
    Find the report file a local url points to
    Query string and fragment are ignored, and percent-encoded names are decoded
    :param report: ReportFile
    :param url: relative or absolute url path
    :return: (file path, io.BytesIO), or None if the report has no such file
    """
    path = url.split("#", 1)[0].split("?", 1)[0]
    for name in (url, path, unquote(path)):
        name = posixpath.normpath(name).lstrip("/")
        try:
            return name, report.get(name)
        except FsError:
            continue
    return None
