import os
import tempfile
import zipfile
from pathlib import Path
from shutil import rmtree

import pytest

from tests.utils import SAMPLE1_PATH
from zipreport.report.builder import ReportFileBuilder
from zipreport.report.const import MANIFEST_AUTHOR
from zipreport.report.loader import ReportFileLoader
from zipreport.report.reportfile import ReportFile


class TestLoader:
    temp_dir = "/tmp"
    temp_methods = [
        "test_loader_pass",
        "test_issue_44_zpt_with_dir_entries",
    ]

    def setup_method(self, method):
        if method.__name__ in self.temp_methods:
            self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self, method):
        if method.__name__ in self.temp_methods:
            if os.path.exists(self.temp_dir) and self.temp_dir != "/tmp":
                rmtree(self.temp_dir)
                self.temp_dir = "/tmp"

    def test_loader_pass(self):
        # load from file
        destfile = Path(self.temp_dir) / "test.zpt"

        # build zpt file
        result = ReportFileBuilder.build_file(SAMPLE1_PATH, destfile)
        assert result.success() is True
        assert destfile.exists() is True

        bundle = ReportFileLoader.load(destfile)
        assert bundle is not None
        assert isinstance(bundle, ReportFile) is True
        assert bundle.get_param(MANIFEST_AUTHOR) is not None

        # load from dir
        path = SAMPLE1_PATH
        bundle = ReportFileLoader.load(path)
        assert bundle is not None
        assert isinstance(bundle, ReportFile) is True
        assert bundle.get_param(MANIFEST_AUTHOR) is not None

    def test_issue_44_zpt_with_dir_entries(self):
        # same layout as "zip -r": directories are listed before their contents
        destfile = Path(self.temp_dir) / "test.zpt"
        with zipfile.ZipFile(destfile, "w") as z:
            for name in ["manifest.json", "index.html"]:
                z.write(Path(SAMPLE1_PATH) / name, name)
            z.writestr("assets/", b"")
            z.writestr("assets/images/", b"")
            z.writestr("assets/images/foo.png", b"image")

        try:
            bundle = ReportFileLoader.load(destfile)
        except TypeError as e:
            pytest.fail("load() crashed on directory entries: {}".format(e))
        assert bundle.get("assets/images/foo.png").read() == b"image"
        assert bundle.get_fs().is_dir("assets/images") is True
