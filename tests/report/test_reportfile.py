import zipfile

from tests.utils import SAMPLE1_PATH
from zipreport.report import ReportFileLoader


class TestReportFile:
    def test_save_can_be_repeated(self):
        report = ReportFileLoader.load(SAMPLE1_PATH)
        first = report.save()
        report.add("extra.txt", b"extra")
        report.add("index.html", b"new", overwrite=True)
        second = report.save()
        third = report.save()

        with zipfile.ZipFile(first) as z:
            assert "extra.txt" not in z.namelist()
        for saved in (second, third):
            with zipfile.ZipFile(saved) as z:
                assert z.read("extra.txt") == b"extra"
                assert z.read("index.html") == b"new"
                assert z.namelist().count("index.html") == 1
