# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.3.2] - 2026-12-19

### Changed
- Show the information icon only for rows with a description; leave other cells blank.

## [1.3.1] - 2026-12-19

### Fixed
- Show the standard QGIS Identify icon instead of a text character in the CRS information column.

## [1.3.0] - 2026-12-19

### Added
- View optional CSV fields in a two-column CRS description before importing, or see a tooltip when no description is available.

## [1.2.1] - 2026-12-19

### Fixed
- Use the scoped WKT format enum for Qt6 compatibility while retaining QGIS 3.28 support.

## [1.2.0] - 2026-12-19

### Added
- The plugin can now be installed in QGIS 3.28 and later, through QGIS 4.99.

## [1.1.0] - 2026-12-18

### Added
- Expanded Russian and English HTML help covering the CSV format, table controls, import and reports.
- Display the example file path and open it in the system's default CSV application, independently of loading it into the plugin.

### Fixed
- Localized the plugin name, description, details and tags in the QGIS plugin manager in all 16 supported languages.

## [1.0.0] - 2026-12-18

### Added
- Stable release with a built-in `Example.csv`, help dialog and direct TS translation loading.

## [0.2.0] - 2026-12-18

### Added
- Show progress while reading a CSV, checking systems and importing selected entries.
- Sort by name or numeric EPSG, resize both columns, and mark groups selected with Ctrl or Shift using Space.

## [0.1.0] - 2026-12-18

### Added
- Open or drop a CSV file and select which coordinate reference systems to import.
- Validate CSV structure and WKT definitions before saving into the active QGIS profile.
- Skip existing definitions without overwriting them and offer a text report for skipped systems.

