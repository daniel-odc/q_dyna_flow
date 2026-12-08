"""Command line: ``python -m q_dyna_flow.engine <project folder>... [--no-dynamic-layer]``.

Results are written to ``<project>/scenarios/<scenario>/results/``.
"""
import argparse
import logging
import sys
from pathlib import Path

from . import Project, QDynaFlowError


def main(argv=None):
    parser = argparse.ArgumentParser(prog='python -m q_dyna_flow.engine', description=__doc__)
    parser.add_argument('folders', nargs='+', help='project folders (with a project.json)')
    parser.add_argument('--no-dynamic-layer', action='store_true', help='skip the (large) dynamic table')
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
    status = 0
    for folder in map(Path, args.folders):
        try:
            project = Project.load(folder)
        except QDynaFlowError as error:
            print(f'{folder}: {error}', file=sys.stderr)
            status = 1
            continue
        for name, outcome in project.run(dynamic_layer=not args.no_dynamic_layer).items():
            if isinstance(outcome, QDynaFlowError):
                status = 1
                print(f'{name}: {outcome}', file=sys.stderr)
            else:
                minutes = outcome.dynamic.clearance_time / 60
                print(f'{name}: clearance time {minutes:.1f} min -> {project.results_folder(name)}')
    return status


if __name__ == '__main__':
    sys.exit(main())
