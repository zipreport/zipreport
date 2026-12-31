# ZipReport

[![Tests](https://github.com/zipreport/zipreport/workflows/Tests/badge.svg?branch=master)](https://github.com/zipreport/zipreport/actions)
[![pypi](https://img.shields.io/pypi/v/zipreport-lib.svg)](https://pypi.org/project/zipreport-lib/)
[![license](https://img.shields.io/pypi/l/zipreport-lib.svg)](https://github.com/zipreport/zipreport/blob/master/LICENSE)

---

**Documentation:** [https://zipreport.github.io/zipreport/](https://zipreport.github.io/zipreport/)

---

Transform HTML templates into beautiful PDF or MIME reports, with full CSS and client Javascript support, under a
permissive license.

[![Seven pages of the descent example, from the ocean surface to the Challenger Deep](https://raw.githubusercontent.com/zipreport/zipreport/master/examples/samples/descent_preview.jpg)](examples/samples/descent_output.pdf)

*[Eleven kilometres down](examples/code/descent/): a Jinja template, artwork generated in Python and charts drawn in the
browser, rendered as a single [PDF](examples/samples/descent_output.pdf).*

**Examples:**

| Example                                                   | Description                                             | Output                                                 |
|-----------------------------------------------------------|---------------------------------------------------------|--------------------------------------------------------|
| [descent](examples/code/descent/)                         | Illustrated report with full-bleed generative artwork   | [PDF](examples/samples/descent_output.pdf)             |
| [earthquakes](examples/code/earthquakes/)                 | A year of live USGS earthquake data, drawn with D3.js   | [PDF](examples/samples/earthquakes_output.pdf)         |
| [pagedjs](examples/code/pagedjs/)                         | Basic PagedJS with matplotlib graphics and radar charts | [PDF](examples/samples/pagedjs_output.pdf)             |
| [executive_report](examples/code/executive_report/)       | Modern executive report with KPIs, charts, and TOC      | [PDF](examples/samples/executive_report_output.pdf)    |
| [product_brochure](examples/code/product_brochure/)       | Software product brochure with pricing and testimonials | [PDF](examples/samples/product_brochure_output.pdf)    |
| [analytics_dashboard](examples/code/analytics_dashboard/) | Single-page site analytics dashboard (A4 landscape)     | [PDF](examples/samples/analytics_dashboard_output.pdf) |

**Highlights**:

- Create your reports using Jinja templates;
- Customize the Jinja Environment();
- Dynamic image support (embedding of runtime-generated images);
- Reports are packed in a single file for easy distribution or bundling;
- Optional MIME processor to embed resources in a single email message;
- Support for browser-generated JS content (with zipreport-server);
- Support for headers, page numbers and ToC (using [PagedJS](https://pagedjs.org/), see details below);

**Requirements**:

- Python >= 3.11
- Jinja2 >= 3.1
- Compatible backend for PDF generation (zipreport-server or WeasyPrint);

### v2.x.x breaking changes

Starting with zipreport 2.0.0, support for the electron-based zipreport-cli rendering backend is removed; using
a [zipreport-server](https://github.com/zipreport/zipreport-server) version 2.0.0 or later - preferably using a docker
container,
is now the recommended approach.

The behavior of the JS event approach has also changed; PDF rendering can now be triggered via console message,
instead of dispatching an event. **If you use JS events to trigger rendering, you need to update your templates**.

Old method:

```javascript
    (
...)
// signal PDF generation after all DOM changes are performed
document.dispatchEvent(new Event('zpt-view-ready'))
(...)
```

New method, starting with v2.0.0:

```javascript
    (
...)
// signal PDF generation after all DOM changes are performed
console.log('zpt-view-ready')
(...)
```

### Installation

Installing via pip:

```shell script
$ pip install zipreport-lib
```

##### TL;DR; example

Using zipreport-server backend to render a report file:

```python
from zipreport import ZipReport
from zipreport.report import ReportFileLoader

# existing zpt template
report_file = "report.zpt"

# output file
output_file = "result.pdf"

# template variables
report_data = {
    'title': "Example report using Jinja templating",
    'color_list': ['red', 'blue', 'green'],
    'description': 'a long text field with some filler description',
}

# load report from file
zpt = ReportFileLoader.load(report_file)

# initialize api client
client = ZipReport("http://127.0.0.1:6543", "zipreport-example-key-change-me-0123456789")
job = client.create_job(zpt)

# generate a PDF by calling the processor, using the API client
# this method returns a JobResult
result = client.render(job, report_data)

# if PDF generation was successful, save to file
if result.success:
    with open(output_file, 'wb') as rpt:
        rpt.write(result.report.read())
```

### Testing

Running the test suite:

```shell script
$ pip install -r requirements-dev.txt
$ pytest tests/
```

Integration tests in `tests/server/` start a [zipreport-server](https://github.com/zipreport/zipreport-server) container
using [testcontainers](https://testcontainers-python.readthedocs.io/), and require a running Docker daemon.

### Paged.js

[PagedJS](https://www.pagedjs.org/) is an amazing javascript library that performs pagination of HTML documents for
print,
under MIT license. It acts as polyfill for W3C specification for print, and allows the creation of headers, footers,
page numbers, table of contents, etc. in the browser.

To use PagedJS capabilities, [zipreport-server](https://github.com/zipreport/zipreport-server) must be used as a
backend.

### Available backends

#### Zipreport-Server

[zipreport-server](https://github.com/zipreport/zipreport-server) is a headless browser daemon orchestrator, designed
specifically to work with ZipReport. It can be
either installed locally or run via docker.

zipreport-server is the only supported backend that enables full usage of client-side JavaScript and leveraging the
PagedJS
capabilities.

#### WeasyPrint

This backend is provided for compatibility. For new projects, please use zipreport-server.

[WeasyPrint](https://weasyprint.org/) is a popular Python library to generate PDFs from HTML. It doesn't support
JavaScript,
and CSS is limited.

## Sponsors

The [ZipReport Project](https://github.com/zipreport/) is sponsored exclusively by [BlackShield](https://blackshield.pt)

## License

MIT License - see LICENSE file for details
