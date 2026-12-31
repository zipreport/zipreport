# ZipReport examples

Most examples require a zipreport-server instance running locally. A Docker-based instance can be started with:

```shell
docker run -d -p 6543:6543 -e ZIPREPORT_API_KEY="zipreport-example-key-change-me-0123456789" ghcr.io/zipreport/zipreport-server:3.1.0
```

## Configuration

All examples that use zipreport-server read the connection settings from environment variables:

- `ZIPREPORT_URL` - Server URL (default: `http://127.0.0.1:6543`)
- `ZIPREPORT_KEY` - API key (default: `zipreport-example-key-change-me-0123456789`)

## Examples

### simple

Basic example that loads a `.zpt` file and renders a PDF using zipreport-server.

### filter_example

Demonstrates dynamic image generation using Jinja filters (`png`, `jpg`, `gif`, `svg`). Requires `pillow` and `svgwrite`.

### custom_filter_example

Shows how to register custom Jinja filters using an `EnvironmentWrapper`.

### pagedjs

Uses PagedJS for client-side pagination with matplotlib-generated graphics. Requires `numpy` and `matplotlib`.

### executive_report

Modern executive report template with PagedJS featuring:
- Professional cover page with gradient styling
- Automatic table of contents with page numbers
- KPI cards with change indicators
- Revenue and performance charts (matplotlib)
- Data tables with professional styling
- Running headers and footers

Requires `numpy` and `matplotlib`.

### descent

Illustrated field report that descends the Pacific, one ocean zone per page, featuring:
- Full-bleed pages with vector artwork generated in Python at render time (`svg` filter)
- Charts drawn in the browser from report data (`tojson` filter)
- Table of contents placed on a true-scale depth diagram, with PagedJS page numbers
- Bundled open-licensed fonts, and no dependencies besides zipreport-lib

### earthquakes

A year of earthquakes from the USGS catalog, drawn as vector graphics with D3.js, featuring:
- Globe, radial timeline, circle packing, cross-section and world map
- Headlines and figures calculated from the data
- Full-bleed pages with plain CSS, without PagedJS

2025 is bundled with the report; other years are downloaded from the USGS:

```shell
python main.py output.pdf 2010
```

### product_brochure

Software product brochure template with PagedJS featuring:
- Vibrant cover page with gradient effects
- Feature highlights with numbered sections
- Competitive comparison charts
- Pricing tier cards with feature lists
- Customer testimonials
- Technical specifications

Requires `numpy` and `matplotlib`.

### analytics_dashboard

Single-page site analytics dashboard (A4 landscape) featuring:
- KPI cards with trend indicators
- Traffic overview line chart (sessions/pageviews)
- Device breakdown donut chart
- Hourly traffic distribution bar chart
- Traffic sources horizontal bar chart
- Top pages and source details tables
- Geographic distribution with progress bars

Requires `numpy` and `matplotlib`.

### newsletter

Generates a MIME email message using the `MIMEProcessor`. Does not require a server.

### print_css

Demonstrates CSS Paged Media features supported by Chromium: page breaks (`break-before`, `break-after`), named pages, and widows/orphans control. Uses zipreport-server.

### weasyprint

Generates a PDF using `WeasyPrintProcessor` with full CSS Paged Media support including running headers (`string-set`/`string()`), TOC page numbers (`target-counter`), margin boxes, and page counters. Does not require a server. Requires the `weasyprint` package.
