"""Command line: ``python -m q_dyna_flow.engine <SENSE scenario folder>... [--search DIR] [--output FILE]``."""
import argparse
import logging
import sys
from pathlib import Path

from . import QDynaFlowError, read_sense_scenario


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m q_dyna_flow.engine", description=__doc__)
    parser.add_argument("scenarios", nargs="+", help="SENSE scenario folders (<folder>/inputs/ARG_*.arg)")
    parser.add_argument("--search", action="append", default=[], help="extra folder where inputs are searched")
    parser.add_argument("--output", help="GeoPackage (default: <scenario>/outputs/results.gpkg)")
    parser.add_argument("--no-dynamic-layer", action="store_true", help="skip the (large) time layer")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    status = 0
    for folder in args.scenarios:
        try:
            results = read_sense_scenario(folder, args.search).run()
            output = Path(args.output or Path(folder) / "outputs" / "results.gpkg")
            output.parent.mkdir(parents=True, exist_ok=True)
            results.to_geopackage(output, dynamic_layer=not args.no_dynamic_layer)
            print(f"{folder}: clearance time {results.dynamic.clearance_time / 60:.1f} min -> {output}")
        except QDynaFlowError as error:
            status = 1
            print(f"{folder}: {error}", file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
