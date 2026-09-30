# Changelog

## Unreleased

- Python engine (`engine/`): route choice with multi-path split and manual paths, cell transmission
  model with flow/density curves and stop and go, indicators.
- Reading of SENSE scenario folders; results as GeoPackage (with a time layer for the temporal
  controller); command line `python -m q_dyna_flow.engine`.
- Tests on in-memory networks and on the SENSE validation scenarios.
- The version reproducing SENSE outputs exactly is on the `legacy_checks` branch.
