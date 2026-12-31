# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.4.1] - 2026-12-31

### Changed
- Updated WeasyPrint minimum dependency to >= 70.0, which fixes remote code execution through EPS images when Ghostscript is installed (CVE-2026-106443)

## [2.4.0] - 2026-12-31

### Added
- Python 3.14 and 3.15 support
- `descent` example: illustrated report with full-bleed generative artwork
- `earthquakes` example: a year of USGS earthquake data visualized with D3.js
- `timeout` parameter in `ZipReport` and `ZipReportClient`

### Changed
- Increased minimum supported Python version to 3.11
- Updated requests minimum dependency to >= 2.32.4
- Server integration tests now start zipreport-server via testcontainers (replaces tox-docker), and are no longer skipped
- Documentation and examples now use zipreport-server 3.1.0, which requires an API key with at least 32 characters
- Updated development dependencies and GitHub Actions
- `ZipReport` and `ZipReportClient` no longer wait forever: sending the report and waiting for the response are each limited to 30 seconds more than the job timeout
- `MIMEProcessor.process()` now returns a failed `JobResult` when a file is missing, instead of raising `FsError`; check `result.success`
- `MIMEProcessor` no longer rewrites file names outside `src` attributes and the `href` of `link` tags, such as in `background` attributes or Outlook conditional comments

### Fixed
- Loading `.zpt` files that contain directory entries, such as those created with `zip -r`, no longer fails with a `TypeError`
- The `json` template filter now escapes `<`, `>`, `&` and `'`, so untrusted data can't break out of a `<script>` tag
- Overwritten files are now stored once in saved reports; rendering a report twice no longer produces a PDF with the old data
- `ReportFile.save()` no longer closes the report, so the same report can be rendered and sent more than once (not from several threads at the same time)
- Report templates can be loaded from `.`, including `zipreport debug .`, and `DiskFs` accepts `/`
- `DiskFs` with a base path of `..` no longer allows reading files above it
- `MIMEProcessor` now supports `data:` and `cid:` sources, query strings, `./` paths and percent-encoded file names
- PDFs made with `WeasyPrintProcessor` now include files with spaces or query strings in their URL, and images, fonts and stylesheets referenced from CSS files
- The package no longer installs a top-level `tests` package
- The documentation link on PyPI

## [2.3.0] - 2026-01-25

### Added
- Python 3.13 support
- Markupsafe as explicit dependency
- Path traversal protection in DiskFs
- File overwrite support in FsInterface.add()

### Changed
- Increased minimum supported Python version to 3.10
- Updated WeasyPrint minimum dependency to >= 68.0
- Refactored WeasyPrintProcessor to use URLFetcher class (replaces deprecated default_url_fetcher)
- Made FsInterface and ProcessorInterface abstract base classes
- Improved HTML attribute escaping in misc/html.py
- Code quality improvements (replaced type() checks with isinstance(), removed star imports)

### Fixed
- Session leak in ZipReportProcessor
- Various logic errors in PathCache, InMemoryZip, and JinjaRender filters
- Integration tests are now skipped when zipreport-server is not available

## [2.2.0] - 2024-01-15

### Added
- Python 3.12 and 3.13 support
- Threading support in TempSysPath for debug CLI
- Relative import support for environment wrapper loading

### Changed
- Updated WeasyPrint dependency version
- Removed base URL usage in WeasyPrint processor
- Updated development dependencies

### Removed
- Python 3.8 support

### Fixed
- Windows path separator handling in ZipFs

## [2.0.0] - 2023-06-01

### Added
- Support for [zipreport-server](https://github.com/zipreport/zipreport-server) v2.0.0 (now the preferred processor)

### Changed
- Updated examples and unit tests
- Updated ReportJob parameters to match zipreport-server usage
- Increased minimum supported Python version to 3.8

### Removed
- ZipReport-Cli processor
- WkHtml2Pdf processor

## [1.1.0] - 2022-01-01

### Added
- ZipReportCli() now supports optional cli arguments to be passed to the zpt-cli binary

### Changed
- Code formatting improvements
