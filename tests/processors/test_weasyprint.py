import json
import logging

import pytest

from zipreport.processors.weasyprint import WeasyPrintProcessor, ZptURLFetcher
from zipreport.report import ReportFileLoader, ReportJob
from zipreport.template import JinjaRender


class TestZptURLFetcher:
    @pytest.fixture
    def fetcher(self, tmp_path, monkeypatch):
        report = tmp_path / "report"
        (report / "img").mkdir(parents=True)
        (report / "index.html").write_text("")
        (report / "manifest.json").write_text(json.dumps({
            "title": "t", "author": "a", "description": "d", "version": "1", "params": []
        }))
        (report / "img" / "my logo.svg").write_bytes(b"report")
        cwd = tmp_path / "cwd"
        (cwd / "img").mkdir(parents=True)
        (cwd / "img" / "my logo.svg").write_bytes(b"disk")
        monkeypatch.chdir(cwd)
        return ZptURLFetcher(ReportFileLoader.load(report))

    @pytest.mark.parametrize("url", [
        "file://{cwd}/img/my%20logo.svg",
        "file://{cwd}/img/my%20logo.svg?v=1",
        "img/my logo.svg",
    ])
    def test_report_files_are_found(self, fetcher, tmp_path, url):
        response = fetcher.fetch(url.format(cwd=tmp_path / "cwd"))
        assert response.read() == b"report"

    def test_data_url_is_not_searched_in_report(self, fetcher):
        response = fetcher.fetch("data:text/plain,/img/my%20logo.svg")
        assert response.read() == b"/img/my logo.svg"

    @pytest.mark.parametrize("from_template_dir", [True, False])
    def test_stylesheet_references_are_found(self, tmp_path, monkeypatch, caplog, from_template_dir):
        report = tmp_path / "report"
        (report / "css").mkdir(parents=True)
        (report / "manifest.json").write_text(json.dumps({
            "title": "t", "author": "a", "description": "d", "version": "1", "params": []
        }))
        (report / "index.html").write_text('<link rel="stylesheet" href="css/main.css?v=1"><p>x</p>')
        (report / "css" / "main.css").write_text('@import "other.css"; body { background: url(../a.svg) }')
        (report / "css" / "other.css").write_text("p { background: url(../b.svg) }")
        for name in ("a.svg", "b.svg"):
            (report / name).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>')
        zpt = ReportFileLoader.load(report)
        JinjaRender(zpt).render({})

        monkeypatch.chdir(report if from_template_dir else tmp_path)
        requested = []
        fetch = ZptURLFetcher.fetch
        monkeypatch.setattr(ZptURLFetcher, "fetch", lambda *args: requested.append(args[1]) or fetch(*args))
        with caplog.at_level(logging.WARNING, logger="weasyprint"):
            result = WeasyPrintProcessor().process(ReportJob(zpt))
        assert result.success is True
        assert [m for m in caplog.messages if m.startswith("Failed to load")] == []
        assert sorted(url.rsplit("/", 1)[1] for url in requested) == ["a.svg", "b.svg", "main.css?v=1", "other.css"]
