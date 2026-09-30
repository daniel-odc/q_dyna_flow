"""
Command line: run legacy SENSE scenario folders.

From the QGIS plugins folder, with the Python of QGIS::

    python -m q_dyna_flow.engine <scenario folder> [<scenario folder> ...] [options]

Run ``python -m q_dyna_flow.engine --help`` for the options.
"""
import argparse
import logging
import sys
import time

from . import QDynaFlowError, Scenario


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m q_dyna_flow.engine",
                                     description="Run Q Dyna Flow on legacy SENSE scenario folders "
                                                 "(<folder>/inputs/ARG_SP.arg and ARG_MESO.arg).")
    parser.add_argument("scenarios", nargs="+", help="scenario folders")
    parser.add_argument("--search", action="append", default=[],
                        help="extra folder where input files are searched by name (repeatable)")
    parser.add_argument("--output", help="output folder (default: <scenario>/outputs)")
    parser.add_argument("--corrected", action="store_true",
                        help="use the corrected algorithms instead of reproducing the original engine")
    parser.add_argument("--route-choice-only", action="store_true", help="stop after the route choice")
    parser.add_argument("--geopackage", action="store_true", help="also write results.gpkg")
    parser.add_argument("--no-dynamic-file", action="store_true",
                        help="do not write network_final_dynamic.csv (it can be very large)")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING,
                        format="%(levelname)s %(name)s: %(message)s")

    status = 0
    for folder in args.scenarios:
        start = time.time()
        try:
            scenario = Scenario.from_legacy_folder(folder, args.search, args.output, legacy=not args.corrected)
            if args.no_dynamic_file:
                scenario.output_names["dynamic"] = ""
            route = scenario.run_route_choice()
            outcome = None
            if not args.route_choice_only:
                outcome = scenario.run_dynamic(route)
            if args.geopackage:
                scenario.write_geopackage(route, outcome)
            message = f"{len(route.paths)} paths"
            if outcome is not None:
                message += f", clearance time {outcome.result.clearance_time / 60:.1f} min"
            print(f"{folder}: OK ({message}, {time.time() - start:.1f} s)")
        except QDynaFlowError as error:
            status = 1
            print(f"{folder}: FAILED - {error}", file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
