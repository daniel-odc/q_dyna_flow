"""
Generate reference outputs with the original SENSE C++ executables.

The scenario is copied to a work folder, the paths of the ARG files are rewritten, network and
OD-node shapefiles are exported to the legacy WKT csv format (as the SENSE plugin did before each
run) and ``sense_static.exe`` then ``sense_dyna.exe`` are run.

Usage (Python of QGIS)::

    python tools/legacy_reference.py <scenario folder> <work folder> --exe-dir <folder with the exes>
        [--shapes <folder where network / OD-node layers are searched>]
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

FILE_KEYS_STATIC = {
    "ODnodes_file": "in", "network_file": "in", "speedDensityCurves_file": "in", "OD_matrix_file": "in",
    "OD_profileID_file": "in", "manual_paths_file": "in", "network_ShortestPathOutput": "out",
    "PathsFileOutput": "out", "file_routeVisualisation": "out", "file_outputSummary_SP": "out"}
FILE_KEYS_DYNAMIC = {
    "network_file": "out", "flowDensityCurves_file": "in", "OD_paths_file": "out", "demand_profile": "in",
    "OD_matrix_file": "in", "OD_profileID_file": "in", "stopAndGo_file": "in",
    "nameNetworkMesoOutput_peakHour": "out", "nameNetworkMesoOutput_dynamic": "out",
    "nameNetworkMesoOutput_dynamic_complete": "out", "file_outputSummary_MESO": "out",
    "file_routeVisualisation": "out"}


def layer_to_legacy_csv(layer, csv_path):
    """Export a GIS layer like the SENSE plugin (QgsVectorFileWriter, GEOMETRY=AS_WKT, ';')."""
    import shapely
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from q_dyna_flow.engine.io.gis import read_gis_layer
    frame = read_gis_layer(layer)
    columns = [c for c in frame.columns if c != "geometry"]
    wkt = shapely.to_wkt(frame.geometry.values, rounding_precision=-1)
    lines = ["WKT;" + ";".join(columns)]
    for i in range(len(frame)):
        values = []
        for column in columns:
            value = frame.iloc[i][column]
            if value is None or (isinstance(value, float) and value != value):
                values.append("")
            elif isinstance(value, float) and value.is_integer():
                values.append(str(int(value)))
            else:
                values.append(str(value))
        lines.append(f'"{wkt[i]}";' + ";".join(values))
    Path(csv_path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def rewrite_arg(source, target, keys, work, shapes):
    out = []
    for line in Path(source).read_text(encoding="latin-1").splitlines():
        parts = line.split(";")
        if len(parts) >= 2 and parts[0] in keys and parts[1].strip():
            name = parts[1].replace("\\", "/").split("/")[-1]
            if keys[parts[0]] == "in":
                path = work / "inputs" / name
                if not path.exists() and shapes:
                    stem = Path(name).stem.lower()
                    hits = sorted((c for c in Path(shapes).rglob("*")
                                   if c.is_file() and c.name.lower() in (name.lower(), stem + ".shp")),
                                  key=lambda c: c.suffix.lower() != ".shp")
                    path = hits[0] if hits else path
                if path.with_suffix(".shp").exists():
                    layer_to_legacy_csv(path.with_suffix(".shp"), work / "inputs" / name)
                elif path.exists() and path.parent != work / "inputs":
                    shutil.copy(path, work / "inputs" / name)
                path = work / "inputs" / name
            else:
                path = work / "outputs" / name
            parts[1] = str(path)
        out.append(";".join(parts))
    Path(target).write_text("\n".join(out) + "\n", encoding="latin-1")


def run(scenario, work, exe_dir, shapes=None):
    """Run both executables; returns their exit codes (0 = success)."""
    scenario, work, exe_dir = Path(scenario), Path(work).resolve(), Path(exe_dir)
    if work.exists():
        shutil.rmtree(work)
    (work / "inputs").mkdir(parents=True)
    (work / "outputs").mkdir()
    for f in (scenario / "inputs").iterdir():
        if f.suffix.lower() in (".csv", ".csvt"):
            shutil.copy(f, work / "inputs" / f.name)
    rewrite_arg(scenario / "inputs/ARG_SP.arg", work / "inputs/ARG_SP.arg", FILE_KEYS_STATIC, work, shapes)
    rewrite_arg(scenario / "inputs/ARG_MESO.arg", work / "inputs/ARG_MESO.arg", FILE_KEYS_DYNAMIC, work, shapes)
    codes = []
    for exe, arg, log in (("sense_static.exe", "ARG_SP.arg", "static.log"), ("sense_dyna.exe", "ARG_MESO.arg", "dyna.log")):
        done = subprocess.run([str(exe_dir / exe), str(work / "inputs" / arg)], capture_output=True, text=True,
                              encoding="latin-1", cwd=work)
        (work / log).write_text(done.stdout + done.stderr)
        codes.append(done.returncode)
    return codes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("scenario")
    parser.add_argument("work")
    parser.add_argument("--exe-dir", required=True)
    parser.add_argument("--shapes")
    arguments = parser.parse_args()
    print(run(arguments.scenario, arguments.work, arguments.exe_dir, arguments.shapes))
