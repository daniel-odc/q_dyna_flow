# Changelog

## Unreleased

### Added
- Python engine (`engine/`) replacing the SENSE C++ executables: route choice with multi-path split
  and manual paths, population-based dynamic assignment with flow/density curves and stop and go,
  peak-time analysis.
- Reading of legacy SENSE scenario folders (ARG files, csv and shapefile inputs, SENSE v1 field
  names) and writing of the legacy output files.
- GeoPackage outputs (sections, routes, cells, dynamic table).
- Command line: `python -m q_dyna_flow.engine`.
- `legacy` flag: reproduce SENSE exactly (default) or use corrected algorithms.
- Test suite with the 17 SENSE validation scenarios and their reference outputs.
- Documentation: architecture, engine guide, file formats, differences with SENSE, validation.
