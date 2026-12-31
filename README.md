# ZipReport

[![Tests](https://github.com/zipreport/zipreport/actions/workflows/tox-tests.yml/badge.svg?branch=master)](https://github.com/zipreport/zipreport/actions/workflows/tox-tests.yml)
[![pypi](https://img.shields.io/pypi/v/zipreport-lib.svg)](https://pypi.org/project/zipreport-lib/)
[![python](https://img.shields.io/pypi/pyversions/zipreport-lib.svg)](https://pypi.org/project/zipreport-lib/)
[![license](https://img.shields.io/pypi/l/zipreport-lib.svg)](https://github.com/zipreport/zipreport/blob/master/LICENSE)

Transform HTML templates into beautiful PDF or MIME reports, with full CSS and client-side JavaScript support, under a
permissive license.

**Documentation:** [zipreport.github.io/zipreport](https://zipreport.github.io/zipreport/)

[![Seven pages of the descent example, from the ocean surface to the Challenger Deep](https://raw.githubusercontent.com/zipreport/zipreport/master/examples/samples/descent_preview.jpg)](https://github.com/zipreport/zipreport/blob/master/examples/samples/descent_output.pdf)

*[Eleven kilometres down](https://github.com/zipreport/zipreport/tree/master/examples/code/descent): a Jinja template, artwork generated in Python and charts drawn in the
browser, rendered as a single [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/descent_output.pdf).*

## Examples

| Example | Description | Output |
|---|---|---|
| [descent](https://github.com/zipreport/zipreport/tree/master/examples/code/descent) | Illustrated report with full-bleed generative artwork | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/descent_output.pdf) |
| [earthquakes](https://github.com/zipreport/zipreport/tree/master/examples/code/earthquakes) | A year of USGS earthquake data, drawn with D3.js | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/earthquakes_output.pdf) |
| [executive_report](https://github.com/zipreport/zipreport/tree/master/examples/code/executive_report) | Executive report with KPIs, charts and table of contents | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/executive_report_output.pdf) |
| [product_brochure](https://github.com/zipreport/zipreport/tree/master/examples/code/product_brochure) | Software product brochure with pricing and testimonials | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/product_brochure_output.pdf) |
| [analytics_dashboard](https://github.com/zipreport/zipreport/tree/master/examples/code/analytics_dashboard) | Single-page site analytics dashboard (A4 landscape) | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/analytics_dashboard_output.pdf) |
| [pagedjs](https://github.com/zipreport/zipreport/tree/master/examples/code/pagedjs) | PagedJS with matplotlib graphics and a D3.js radar chart | [PDF](https://github.com/zipreport/zipreport/blob/master/examples/samples/pagedjs_output.pdf) |

More in [examples](https://github.com/zipreport/zipreport/tree/master/examples), including WeasyPrint and MIME email.

## Features

- Create reports using Jinja templates, with a customizable Jinja environment
- Embed images generated at runtime by Python functions
- Draw content in the browser with JavaScript libraries such as D3.js (with zipreport-server)
- Add headers, page numbers and tables of contents with [PagedJS](https://pagedjs.org/) (with zipreport-server)
- Pack each report in a single file for easy distribution or bundling
- Generate MIME email messages with all resources embedded
- Preview and build templates with the [command-line tool](https://zipreport.github.io/zipreport/cli/)

## Installation

Requires Python 3.11 or later.

```shell
pip install zipreport-lib
```

PDF generation needs a rendering backend. The recommended one is
[zipreport-server](https://github.com/zipreport/zipreport-server), which can be run with Docker (AMD64). The API key must
have at least 32 characters:

```shell
docker run -d -p 6543:6543 -e ZIPREPORT_API_KEY="zipreport-example-key-change-me-0123456789" \
    ghcr.io/zipreport/zipreport-server:3.1.0
```

## Quick start

A report template is a folder with a manifest and an HTML page. Create `report/manifest.json`:

```json
{
  "author": "Your name",
  "title": "Example report",
  "description": "A minimal report",
  "version": "1.0",
  "params": ["title", "colors"]
}
```

And `report/index.html`:

```html
<!DOCTYPE html>
<html>
<body>
    <h1>{{ title }}</h1>
    <ul>{% for color in colors %}<li>{{ color }}</li>{% endfor %}</ul>
</body>
</html>
```

Then render it to PDF:

```python
from zipreport import ZipReport
from zipreport.report import ReportFileBuilder, ReportFileLoader

# build the report from the template folder
status, zfs = ReportFileBuilder.build_zipfs("report")
if not status.success():
    raise SystemExit(status.get_errors())
report = ReportFileLoader.load_zipfs(zfs)

# render it using zipreport-server
client = ZipReport("http://127.0.0.1:6543", "zipreport-example-key-change-me-0123456789")
job = client.create_job(report)
result = client.render(job, {"title": "Hello from ZipReport", "colors": ["red", "blue", "green"]})

if result.success:
    with open("result.pdf", "wb") as f:
        f.write(result.report.read())
else:
    print(result.error)
```

If the page is built with JavaScript, call `job.use_jsevent(True)` and have the page run `console.log("zpt-view-ready")`
when it is ready to print. See [building templates](https://zipreport.github.io/zipreport/build_templates/) for details.

## Backends

| Backend | Output | JavaScript | Notes |
|---|---|---|---|
| [zipreport-server](https://github.com/zipreport/zipreport-server) | PDF | Yes | Headless browser service; recommended |
| [WeasyPrint](https://weasyprint.org/) | PDF | No | Limited CSS; install with `pip install "zipreport-lib[weasyprint]"` |
| MIME | Email message | No | Built in |

## Testing

```shell
pip install -r requirements-dev.txt
pytest tests/
```

Integration tests in `tests/server/` start a zipreport-server container using
[testcontainers](https://testcontainers-python.readthedocs.io/), and require a running Docker daemon.

## Sponsors

The [ZipReport Project](https://github.com/zipreport/) is sponsored exclusively by [BlackShield](https://blackshield.pt)

## License

MIT License - see the [LICENSE](https://github.com/zipreport/zipreport/blob/master/LICENSE) file for details
