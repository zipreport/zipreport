import socket
from threading import Timer

import pytest

from tests.utils import SAMPLE1_PATH
from zipreport.processors import ZipReportClient
from zipreport.report import ReportFileLoader, ReportJob


class TestZipReportClient:
    @pytest.fixture
    def silent_url(self):
        # accepts connections but never answers; closed after 3s so a missing timeout can't hang the test
        with socket.create_server(("127.0.0.1", 0)) as server:
            timer = Timer(3, server.shutdown, [socket.SHUT_RDWR])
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
