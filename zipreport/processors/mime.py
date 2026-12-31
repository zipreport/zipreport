import mimetypes
import re
from email.message import EmailMessage
from email.utils import make_msgid
from html.parser import HTMLParser

from zipreport.fileutils import FsError
from zipreport.misc.resources import find_resource
from zipreport.processors.interface import ProcessorInterface
from zipreport.report import JobResult, ReportJob, OPT_MAIN_SCRIPT


class ResourceParser(HTMLParser):
    """
    Custom HTML parser
    Generates a list of all local (relative) src and href resources
    """

    # attribute name and value inside a start tag, split as HTMLParser does; \s would match more than HTML whitespace
    ATTRIBUTE = re.compile(
        r"""([^\t\n\r\f />][^\t\n\r\f />=]*)(?:[\t\n\r\f ]*=[\t\n\r\f ]*("[^"]*"|'[^']*'|(?!["'])[^\t\n\r\f >]*))?"""
    )

    def __init__(self, convert_charrefs=True):
        super().__init__(convert_charrefs=convert_charrefs)
        self._href = []
        self._src = []
        self._tags = []

    def reset(self):
        super().reset()
        self._src = []
        self._href = []
        self._tags = []

    def handle_starttag(self, tag, attrs):
        if not len(attrs):
            return
        attrs = dict(attrs)
        if "src" in attrs:
            src = attrs["src"]
            if self.is_local(src):
                self._src.append(src)
                self._tags.append((self.getpos(), self.get_starttag_text(), "src", src))

        elif "href" in attrs and tag.lower() == "link":
            src = attrs["href"]
            if self.is_local(src):
                self._href.append(src)
                self._tags.append((self.getpos(), self.get_starttag_text(), "href", src))

    def get_src_list(self) -> list:
        return list(dict.fromkeys(self._src))

    def get_href_list(self) -> list:
        return list(dict.fromkeys(self._href))

    def get_resource_list(self) -> list:
        a = self.get_src_list()
        a.extend(self.get_href_list())
        return list(dict.fromkeys(a))

    def replace_resources(self, html: str, urls: dict) -> str:
        """
        Replace the local resources found by feed()
        Only the attribute value is replaced, at its position, because the same text can exist elsewhere in the document
        :param html: the document passed to feed()
        :param urls: dict of resource: new url
        :return: str
        """
        line_start = [0]
        for line in html.split("\n"):
            line_start.append(line_start[-1] + len(line) + 1)

        result = []
        last = 0
        for (line, offset), text, name, src in self._tags:
            start = line_start[line - 1] + offset
            tag_name = re.match(r"<[^\t\n\r\f />]+", text)
            for attr in self.ATTRIBUTE.finditer(text, tag_name.end()):
                if attr[1].lower() == name and attr[2]:
                    # keep the original quoting: added quotes could close another one left open in the template
                    quote = attr[2][0] if attr[2][0] in "\"'" else ""
                    result.extend((html[last:start + attr.start(2)], quote, urls[src], quote))
                    last = start + attr.end(2)
        result.append(html[last:])
        return "".join(result)

    def is_local(self, url: str):
        # no value, fragment, protocol-relative, or any scheme (http:, data:, cid:...)
        url = (url or "").strip()
        return url != "" and re.match(r"#|//|[a-z][a-z0-9+.-]*:", url, re.IGNORECASE) is None


class MIMEProcessor(ProcessorInterface):
    def process(self, job: ReportJob) -> JobResult:
        """
        Executes a rendering job to a MIME message
        Local resources such as images are embedded in the message
        :param job: ReportJob
        :return: JobResult
        """
        opts = job.get_options()
        rpt = job.get_report()
        try:
            html = str(rpt.get(opts[OPT_MAIN_SCRIPT]).read(), encoding="utf-8")
        except FsError as e:
            return JobResult(None, False, str(e))

        mime_msg = EmailMessage()
        parser = ResourceParser()
        parser.feed(html)

        resources = {}
        # replace html references with cid
        for src in parser.get_resource_list():
            cid = make_msgid()
            resources[cid] = src
        html = parser.replace_resources(html, {src: "cid:{}".format(cid[1:-1]) for cid, src in resources.items()})

        mime_msg.add_alternative(html, subtype="html")

        # add related resources
        payload = mime_msg.get_payload()[0]
        for cid, fname in resources.items():
            res = find_resource(rpt, fname.strip())
            if res is None:
                return JobResult(None, False, "Resource '{}' not found in report".format(fname))
            fname, contents = res
            ctype, encoding = mimetypes.guess_type(fname)
            if ctype is None or encoding is not None:
                ctype = "application/octet-stream"
            maintype, subtype = ctype.split("/", 1)
            payload.add_related(contents.read(), maintype, subtype, cid=cid)

        return JobResult(mime_msg, True, "")
