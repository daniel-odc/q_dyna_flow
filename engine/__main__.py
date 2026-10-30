"""Command line: ``python -m q_dyna_flow.engine <SENSE project or scenario folder>... [--no-dynamic-layer]``.

Results are written to ``<project>/scenarios/<scenario>/results/``.
"""
import argparse
import logging
import sys
from pathlib import Path

from . import Project, QDynaFlowError, read_sense_scenario


def main(argv=None):
    parser = argparse.ArgumentParser(prog='python -m q_dyna_flow.engine', description=__doc__)
    parser.add_argument('folders', nargs='+', help='SENSE project folders, or scenario folders (<folder>/inputs)')
    parser.add_argument('--no-dynamic-layer', action='store_true', help='skip the (large) dynamic table')
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
    status = 0
    for folder in map(Path, args.folders):
        if (folder / 'inputs' / 'ARG_SP.arg').is_file():       # a single scenario: its project is two levels up
            try:
                root = folder.parent.parent
                project = Project(root, scenarios={folder.name: read_sense_scenario(folder, [root])})
            except QDynaFlowError as error:
                print(f'{folder}: {error}', file=sys.stderr)
                status = 1
                continue
        else:
            project = Project.from_sense_folder(folder)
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
