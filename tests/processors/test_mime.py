import hashlib
import json
from email.policy import SMTP
from html.parser import HTMLParser

import pytest

from tests.processors.base import BaseTest
from tests.utils import RPT_NEWSLETTER_PATH
from zipreport.processors.mime import ResourceParser, MIMEProcessor
from zipreport.report import ReportFileLoader, ReportJob
from zipreport.template import JinjaRender


class TestMimeResourceParser(BaseTest):
    resource_parser_data = """
    <html>
    <head>
        <!-- CSS tests -->
        <link rel="stylesheet" type="text/css" HREF="style1.css">
        <link rel="stylesheet" type="text/css" href="/css/style2.css">
        <link rel="stylesheet" type="text/css" href="//style3.css">
        <link rel="stylesheet" type="text/css" href="https://css/style4.css">
        <link rel="stylesheet" type="text/css" href="HTTP://css/style5.css">
        <!-- JS tests -->
        <script src="script1.js"></script>
        <script src="/script/script2.js"></script>
        <script src="//script3.js"></script>
        <script src="http://script4.js"></script>
        <script src="HTTPS://script5.js"></script>
    </head>
    <body>
     <!-- anchor ignore test -->
     <a href="file1.html">file1</a>
     <a href="file2.html">file2</a>
     <a href="/file3.html">file3</a>

     <!-- IMG tests -->
      <img SRC='/some/image1.jpg' />
      <img src="//other/image2.jpg" />
      <img src="http://other/image3.jpg" />
      <img src="https://other/image4.jpg" />
      <img src="HTTP://other/image5.jpg" />
      <img src="HTTPS://other/image6.jpg" />
      <img src="image7.png" />
    </body>
    </html>
    """
    expected_src_list = [
        "script1.js",
        "/script/script2.js",
        "/some/image1.jpg",
        "image7.png",
    ]
    expected_href_list = [
        "style1.css",
        "/css/style2.css",
    ]

    expected_size = 154000  # ballpark value for embedded mime newsletter

    def test_resourceparser(self):
        parser = ResourceParser()
        parser.feed(self.resource_parser_data)

        src = parser.get_src_list()
        assert len(src) == len(self.expected_src_list)
        for item in src:
            assert item in self.expected_src_list

        href = parser.get_href_list()
        assert len(href) == len(self.expected_href_list)
        for item in href:
            assert item in self.expected_href_list

    def test_mime_processor(self):
        zpt = self.build_zpt(RPT_NEWSLETTER_PATH)
        render = JinjaRender(zpt)
        result = render.render()
        assert result is not None

        job = ReportJob(zpt)
        result = MIMEProcessor().process(job)
        assert result.success is True
        assert len(result.error) == 0
        assert result.report is not None

        payload = result.report.as_bytes(policy=SMTP)
        assert len(payload) >= self.expected_size


class TestMimeResources(BaseTest):
    def render(self, tmp_path, html, files=()):
        (tmp_path / "index.html").write_text(html)
        (tmp_path / "manifest.json").write_text(json.dumps({
            "title": "t", "author": "a", "description": "d", "version": "1", "params": []
        }))
        for name in files:
            (tmp_path / name).write_bytes(name.encode())
        zpt = ReportFileLoader.load(tmp_path)
        JinjaRender(zpt).render({})
        return MIMEProcessor().process(ReportJob(zpt))

    @pytest.mark.parametrize("src, name", [
        ("./i.png", "i.png"),
        ("i.png?v=1", "i.png"),
        ("i.png#x", "i.png"),
        ("my%20i.png", "my i.png"),
        ("a%20b.png", "a%20b.png"),
        ("i.png?a=1&amp;b=2", "i.png"),
        (" i.png ", "i.png"),
    ])
    def test_local_resources_are_embedded(self, tmp_path, src, name):
        self.check_embedded(tmp_path, '<img src="{}">'.format(src), name)

    @pytest.mark.parametrize("img", [
        "<img src='i.png'>",
        "<img src=i.png>",
        "<img src=i.png?v=1 alt=x>",
        '<img src = "i.png">',
    ])
    def test_attribute_forms_are_linked(self, tmp_path, img):
        self.check_embedded(tmp_path, img, "i.png")

    def check_embedded(self, tmp_path, img, name):
        result = self.render(tmp_path, img, [name])
        assert result.success is True
        images = [p for p in result.report.walk() if p.get_content_type() == "image/png"]
        assert [p.get_content() for p in images] == [name.encode()]
        link = "cid:" + images[0]["Content-ID"][1:-1]
        assert ("src", link) in self.parse(result.report.get_body(("html",)).get_content())[0][1]

    def test_links_point_to_their_own_file(self, tmp_path):
        html = '<link href="s.css"><img src="a.png"><img src=\'b.png\'/><IMG SRC="a.png">'
        result = self.render(tmp_path, html, ["a.png", "b.png", "s.css"])
        parts = {"cid:" + p["Content-ID"][1:-1]: p for p in result.report.walk() if p["Content-ID"]}
        links = [attrs[0][1] for _, attrs in self.parse(result.report.get_body(("html",)).get_content()) if attrs]
        names = [parts[link].get_payload(decode=True) if link in parts else link for link in links]
        assert names == [b"s.css", b"a.png", b"b.png", b"a.png"]

    def parse(self, html):
        found = []
        parser = HTMLParser()
        parser.handle_starttag = lambda tag, attrs: found.append((tag, [(k, v or "") for k, v in attrs]))
        parser.handle_data = parser.handle_comment = lambda data: found.append((data, []))
        parser.feed(html)
        parser.close()
        return found

    @pytest.mark.parametrize("img", [
        '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=">',
        '<img src="cid:other">',
        '<img src=" https://example.com/i.png">',
        '<img src="#">',
        '<img src>',
        '<img src="">',
    ])
    def test_other_sources_are_left_alone(self, tmp_path, img):
        result = self.render(tmp_path, img)
        assert result.success is True
        assert img in result.report.get_body(("html",)).get_content()

    @pytest.mark.parametrize("html", [
        '<img src="i.png"><a href="#" title="=i.png onclick=alert(1) x">x</a>',
        '<img src="i.png"><a href="#" title=" src=i.png onclick=alert(1) x">x</a>',
        '<img title=" src=i.png onclick=alert(1) x" src="i.png">',
        '<link rel="stylesheet" href="s.css?v=1"><p title=" onclick=alert(1) x">x</p>'
        '<img src="s.css?v=1&#34;&gt;&lt;p title=">',
        '<img src="i.png"><p>logo=i.png is</p>\n<!-- <img src="i.png"> --><img\nalt="x"src=\'i.png\'/>',
        '<img alt= "unclosed src=i.png>',
        '<img src="i.png" == " src=" title=" onclick=alert(1) ">',
        '<img src="i.png"><script>var a = \'<img src="i.png">\';</script><img src=i.png>',
    ])
    def test_only_links_change(self, tmp_path, html):
        result = self.render(tmp_path, html, ["i.png", "s.css"])
        assert result.success is True
        output = result.report.get_body(("html",)).get_content().removesuffix("\n")
        assert "cid:" in output

        expected = [
            (item, [(k, "cid" if (item, k) in (("img", "src"), ("link", "href")) else v) for k, v in attrs])
            for item, attrs in self.parse(html)
        ]
        assert [(item, [(k, "cid" if v.startswith("cid:") else v) for k, v in attrs])
                for item, attrs in self.parse(output)] == expected

    def test_missing_report_is_a_failed_result(self):
        result = MIMEProcessor().process(ReportJob(self.build_zpt(RPT_NEWSLETTER_PATH)))
        assert result.success is False
        assert "report.html" in result.error

    def test_missing_resource_is_a_failed_result(self, tmp_path):
        result = self.render(tmp_path, '<img src="nope.png">')
        assert result.success is False
        assert result.report is None
        assert "nope.png" in result.error
