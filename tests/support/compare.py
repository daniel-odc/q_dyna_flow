"""
Comparison of two sets of legacy output files (reference vs Q Dyna Flow).

Text values are compared exactly; numbers with a tolerance. The WKT column and file paths are
ignored (geometries of split cells are only visual and are computed differently).

Command line::

    python -m q_dyna_flow.tests.support.compare <reference outputs folder> <new outputs folder>
"""
import math
import sys
from pathlib import Path

import numpy as np

from q_dyna_flow.engine._numeric import fmt
from q_dyna_flow.engine.io.legacy_text import read_table

IGNORED_COLUMNS = {"WKT", "criticalDensity"}
# Columns depending on which time step reaches a maximum: when several steps are equal up to the
# last binary digit, the step picked depends on floating point noise (the C++ engine used 80-bit x87
# arithmetic). They are checked separately with tie-aware tests (see ``tie_aware_differences``).
TIE_SENSITIVE_COLUMNS = {"TIME_MAX_POP", "PEAK_H_POP", "PEAK_H_DENSITY", "PEAK_H_QUEUE"}
TIE_SENSITIVE_SUMMARY = {"PEAK TIME:"}
FILES = {
    "pathsListFile.csv": None,
    "networkAfterSP.csv": ("ID",),
    "routes_visualisation.csv": ("PATH_INDEX",),
    "network_final_peakHour.csv": ("subrecordID",),
    "network_final_dynamic.csv": ("subrecordID", "TIME_SEC"),
}


def _number(text):
    try:
        return float(text.rstrip("%"))
    except ValueError:
        return None


def _hhmmss(text):
    parts = text.split(" ")[-1].split(":")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    return None


def _last_digit(text):
    """Value of one unit of the last printed digit (numbers are printed with fixed decimals)."""
    text = text.rstrip("%")
    decimals = len(text) - text.index(".") - 1 if "." in text else 0
    return 10.0 ** -decimals


def values_match(a, b, rel_tol, abs_tol, time_tol):
    if a == b:
        return True
    na, nb = _number(a), _number(b)
    if na is not None and nb is not None:
        if math.isnan(na) and math.isnan(nb):
            return True
        digit = 1.01 * max(_last_digit(a), _last_digit(b))     # values may round on either side
        return math.isclose(na, nb, rel_tol=rel_tol, abs_tol=max(abs_tol, digit))
    ta, tb = _hhmmss(a), _hhmmss(b)
    if ta is not None and tb is not None:
        return abs(ta - tb) <= time_tol
    return False


def compare_tables(reference, candidate, keys=None, rel_tol=1e-6, abs_tol=0.0, time_tol=0, max_report=10,
                   ignore=()):
    """Differences between two legacy tables (list of messages, empty if identical)."""
    ref_rows, new_rows = read_table(reference), read_table(candidate)
    ref_header, new_header = ref_rows[0], new_rows[0]
    messages = []
    skipped = IGNORED_COLUMNS | set(ignore)
    common = [c for c in ref_header if c in new_header and c not in skipped]
    missing = [c for c in ref_header if c not in new_header]
    if missing:
        messages.append(f"missing columns: {missing}")
    if len(ref_rows) != len(new_rows):
        messages.append(f"row count {len(ref_rows) - 1} (reference) vs {len(new_rows) - 1}")
    ref_index = {c: i for i, c in enumerate(ref_header)}
    new_index = {c: i for i, c in enumerate(new_header)}
    if keys:
        def key_of(row, index):
            return tuple(row[index[k]] for k in keys)
        new_by_key = {key_of(r, new_index): r for r in new_rows[1:]}
        pairs = [(r, new_by_key.get(key_of(r, ref_index))) for r in ref_rows[1:]]
    else:
        pairs = list(zip(ref_rows[1:], new_rows[1:]))
    n_diff = 0
    for line, (ref, new) in enumerate(pairs, start=2):
        if new is None:
            n_diff += 1
            if n_diff <= max_report:
                messages.append(f"line {line}: no matching row for {ref[:4]}")
            continue
        for column in common:
            a, b = ref[ref_index[column]], new[new_index[column]]
            if not values_match(a, b, rel_tol, abs_tol, time_tol):
                n_diff += 1
                if n_diff <= max_report:
                    messages.append(f"line {line} {column}: {a!r} vs {b!r}")
    if n_diff > max_report:
        messages.append(f"... {n_diff} differences in total")
    return messages


def compare_summaries(reference, candidate, time_tol=0, ignore=()):
    """Differences between two summary files (file paths ignored)."""
    ref_rows, new_rows = read_table(reference, sep="\t"), read_table(candidate, sep="\t")
    ref = {r[0]: r[1] if len(r) > 1 else "" for r in ref_rows if r and "file" not in r[0].lower()}
    new = {r[0]: r[1] if len(r) > 1 else "" for r in new_rows if r and "file" not in r[0].lower()}
    messages = []
    for label, value in ref.items():
        if label in ignore:
            continue
        if label not in new:
            messages.append(f"missing line {label!r}")
        elif value.startswith("-") and ":" in value:
            continue    # undefined value in the reference (0/0 printed as a negative time by the C++ engine)
        elif not values_match(value, new[label], 1e-6, 0.0, time_tol):
            messages.append(f"{label} {value!r} vs {new[label]!r}")
    return messages


def compare_folders(reference, candidate, files=None, tie_sensitive=True, **tolerances):
    """``{file name: [differences]}`` for every legacy output present in the reference folder.

    :param tie_sensitive: also compare the columns depending on ties between time steps.
    """
    reference, candidate = Path(reference), Path(candidate)
    ignore = () if tie_sensitive else TIE_SENSITIVE_COLUMNS
    report = {}
    for name, keys in FILES.items():
        if files and name not in files:
            continue
        if (reference / name).is_file():
            if not (candidate / name).is_file():
                report[name] = ["file missing"]
            else:
                report[name] = compare_tables(reference / name, candidate / name, keys, ignore=ignore,
                                              **tolerances)
    summary = "output_Summary_MESO.txt"
    if (reference / summary).is_file() and (not files or summary in files):
        report[summary] = (compare_summaries(reference / summary, candidate / summary,
                                             tolerances.get("time_tol", 0),
                                             () if tie_sensitive else TIE_SENSITIVE_SUMMARY)
                           if (candidate / summary).is_file() else ["file missing"])
    return report


def tie_aware_differences(reference, outcome, rel_tol=1e-9):
    """Check the tie-sensitive values of the reference against the full Q Dyna Flow results.

    A reference time of maximum is accepted if our series also reaches its maximum at that time
    (up to ``rel_tol``); peak-time values are compared at the reference peak time.
    """
    reference = Path(reference)
    result, analysis, cells = outcome.result, outcome.analysis, outcome.cells
    dt, messages = result.time_step, []
    summary = {r[0]: r[1] for r in read_table(reference / "output_Summary_MESO.txt", sep="\t") if len(r) > 1}
    inner = ~cells.is_boundary
    totals = np.cumsum(result.population[:, inner], axis=1)[:, -1]
    peak_text = summary.get("PEAK TIME:")
    peak_step = int(round(_hhmmss(peak_text) / dt)) if peak_text else analysis.peak_step
    if peak_step >= len(totals) or totals[peak_step] < totals.max() * (1 - rel_tol) - rel_tol:
        messages.append(f"reference peak time {peak_text} is not a maximum of the network population")
    rows = read_table(reference / "network_final_peakHour.csv")
    header = {c: i for i, c in enumerate(rows[0])}
    density = result.density
    for row in rows[1:]:
        c = int(row[header["subrecordID"]])
        step = int(round(_hhmmss(row[header["TIME_MAX_POP"]]) / dt))
        series = result.population[:, c]
        if step >= len(series) or series[step] < series.max() * (1 - rel_tol) - rel_tol:
            messages.append(f"cell {c}: reference time of max population {row[header['TIME_MAX_POP']]} "
                            "is not a maximum")
        if peak_step < len(totals):
            for column, values in (("PEAK_H_POP", result.population), ("PEAK_H_DENSITY", density),
                                   ("PEAK_H_QUEUE", result.queue)):
                text = row[header[column]]
                decimals = len(text.split(".")[1]) if "." in text else 0
                if not values_match(text, fmt(values[peak_step, c], decimals), 1e-6, 0.0, 0):
                    messages.append(f"cell {c} {column}: {text} vs {values[peak_step, c]}")
        if len(messages) > 10:
            break
    return messages


if __name__ == "__main__":
    result = compare_folders(sys.argv[1], sys.argv[2])
    for file_name, differences in result.items():
        print(f"{file_name}: {'OK' if not differences else ''}")
        for message in differences:
            print("    " + message)
