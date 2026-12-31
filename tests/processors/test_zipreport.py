import io
import json
import socket
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread, Timer

import pytest

from tests.utils import SAMPLE1_PATH
from zipreport import ZipReport
from zipreport.processors import ZipReportClient
from zipreport.report import ReportFileLoader, ReportJob


class TestZipReportClient:
    @pytest.fixture(autouse=True)
    def no_proxy(self, monkeypatch):
        monkeypatch.setenv("NO_PROXY", "127.0.0.1")

    @pytest.fixture
    def silent_url(self):
        # accepts connections but never answers; closed after 10s so a missing timeout can't hang the test
        with socket.create_server(("127.0.0.1", 0)) as server:
            timer = Timer(10, server.shutdown, [socket.SHUT_RDWR])
            timer.start()
            yield "http://127.0.0.1:{}".format(server.getsockname()[1])
            timer.cancel()

    @pytest.mark.parametrize("timeout", [0.5, None])
    def test_unresponsive_server_is_a_failed_result(self, silent_url, timeout):
        client = ZipReportClient(silent_url, "key", timeout=timeout)
        client.RESPONSE_MARGIN_S = 0
        job = ReportJob(ReportFileLoader.load(SAMPLE1_PATH))
        job.set_job_timeout(1)
        result = client.exec(job)
        assert result.success is False
        assert "read timeout={}".format(timeout or 1) in result.error

    def test_default_timeout_follows_job_timeout(self):
        job = ReportJob(None)
        job.set_job_timeout(300)
        assert ZipReportClient("", "").get_timeout(job) == 330

    def create_report(self, path):
        (path / "index.html").write_text("{{ n }}")
        (path / "manifest.json").write_text(json.dumps({
            "title": "t", "author": "a", "description": "d", "version": "1", "params": ["n"]
        }))
        return ReportFileLoader.load(path)

    def test_helper_uses_timeout(self, silent_url, tmp_path):
        client = ZipReport(silent_url, "key", timeout=0.5)
        result = client.render_defaults(self.create_report(tmp_path), {"n": "x"})
        assert result.success is False
        assert "read timeout=0.5" in result.error

    def test_report_can_be_sent_again_after_failure(self, tmp_path):
        zpt = self.create_report(tmp_path)
        received = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                # the uploaded zip ends at the next multipart boundary
                boundary = body.split(b"\r\n", 1)[0]
                archive = next(p for p in body.split(boundary) if b"report.zpt" in p).split(b"\r\n\r\n", 1)[1][:-2]
                with zipfile.ZipFile(io.BytesIO(archive)) as z:
                    received.append((z.namelist().count("report.html"), z.read("report.html")))
                self.send_response(500 if len(received) == 1 else 200)
                self.send_header("Content-Type", "application/pdf")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            client = ZipReport("http://127.0.0.1:{}".format(server.server_port), "key", timeout=10)
            results = [client.render_defaults(zpt, {"n": n}).success for n in ("first", "second")]
            server.shutdown()
        assert results == [False, True]
        assert received == [(1, b"first"), (1, b"second")]
