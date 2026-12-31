# Release Notes

## Latest Changes

* Updated WeasyPrint minimum dependency to >= 70.0, which fixes remote code execution through EPS images when Ghostscript is installed (CVE-2026-106443);

## 2.4.0

* Report files with directory entries, such as those created with zip -r, can now be loaded;
* The json template filter now escapes HTML characters, so untrusted data can't break out of a script tag;
* Increased minimum supported Python version to 3.11;
* Added Python 3.14 and 3.15 support;
* Updated requests minimum dependency to >= 2.32.4;
* Documentation and examples now use zipreport-server 3.1.0, which requires an API key with at least 32 characters;
* Overwritten files are now stored once in saved reports; rendering a report twice no longer produces a PDF with the old data;
* ReportFile.save() no longer closes the report, so the same report can be rendered and sent more than once (not from several threads at the same time);
* Report templates can be loaded from `.`, including `zipreport debug .`, and DiskFs accepts `/`;
* DiskFs with a base path of `..` no longer allows reading files above it;
* ZipReport and ZipReportClient no longer wait forever: sending the report and waiting for the response are each limited to 30 seconds more than the job timeout; set the new timeout parameter if you need longer;
* MIMEProcessor now supports data: and cid: sources, query strings, ./ paths and percent-encoded file names;
* MIMEProcessor.process() now returns a failed JobResult when a file is missing, instead of raising FsError; check result.success;
* MIMEProcessor no longer rewrites file names outside src attributes and the href of link tags, such as in background attributes or Outlook conditional comments;
* PDFs made with WeasyPrintProcessor now include files with spaces or query strings in their URL, and images, fonts and stylesheets referenced from CSS files;
* The package no longer installs a top-level tests package;
* Fixed the documentation link on PyPI;

## 2.3.0

### Features

* Increased minimum supported Python version to 3.10;
* Added Python 3.13 support;
* Updated WeasyPrint minimum dependency to >= 68.0;
* Refactored WeasyPrintProcessor to use URLFetcher class (replaces deprecated default_url_fetcher);
* Added markupsafe as explicit dependency;
* Made FsInterface and ProcessorInterface abstract base classes;
* Added path traversal protection in DiskFs;
* Added file overwrite support in FsInterface.add();
* Fixed session leak in ZipReportProcessor;
* Improved HTML attribute escaping in misc/html.py;
* Fixed various logic errors (PathCache, InMemoryZip, JinjaRender filters);
* Code quality improvements (replaced type() checks with isinstance(), removed star imports);
* Integration tests are now skipped when zipreport-server is not available;

## 2.2.0

### Features

* Added Python 3.12 and 3.13 support;
* Removed Python 3.8 support;
* Updated WeasyPrint dependency version;
* Removed base URL usage in WeasyPrint processor;
* Fixed Windows path separator handling in ZipFs;
* Added threading support in TempSysPath for debug CLI;
* Added relative import support for environment wrapper loading;
* Updated development dependencies;

## 2.0.0

See [migrating to v2](migration-v2.md) for upgrade instructions.

### Features

* Removal of ZipReport-Cli and WkHtml2Pdf Processors;
* JS-triggered rendering now uses `console.log('zpt-view-ready')` instead of dispatching a `zpt-view-ready` event; older templates must be updated;
* Added support for [zipreport-server](https://github.com/zipreport/zipreport-server) v2.0.0 - this is now the preferred processor;
* Updated examples and unit tests;
* Removed/updated ReportJob parameters to match zipreport-server usage;
* Increased minimum supported Python version to 3.8;


## 1.1.0

### Features

* ZipReportCli() now supports optional cli arguments to be passed to the zpt-cli binary;
* Code formatting;
