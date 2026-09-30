"""
Writers of the legacy SENSE output files (same names, columns and number formats).

* ``networkAfterSP.csv`` - network with nodes and static assignment,
* ``pathsListFile.csv`` - paths of the route choice,
* ``routes_visualisation.csv`` - one line per path,
* ``network_final_peakHour.csv`` - peak-time indicators per cell,
* ``network_final_dynamic.csv`` - dynamic results per cell and time,
* ``output_Summary_MESO.txt`` - summary of the dynamic assignment.
"""
from datetime import date as calendar_date

import numpy as np

from .._numeric import c_trunc, fmt, seconds_to_hhmmss
from .legacy_text import ENCODING, ERRORS, write_csvt, write_table

PATH_LIST_SEPARATOR = "-"


def _quoted(wkt):
    return f'"{wkt}"'


# ---------------------------------------------------------------------- route choice
def write_network_after_route_choice(path, network, fields):
    """``networkAfterSP.csv`` and its ``.csvt``."""
    header = ["WKT", fields.section_id, "USER_ID", fields.section_type, "LENGTH", fields.width, fields.area,
              fields.max_density, fields.flow_rate_1w, fields.flow_rate_2w, fields.free_speed,
              fields.initial_population, "Xbeg", "Ybeg", "Zbeg", "Xend", "Yend", "Zend", "NodeFrom", "NodeTo",
              "STATIC_ASS", "CLEAR_STAT", fields.section_name, "STATIC_D1", "STATIC_D2", fields.one_way]
    clearance = network.static_clearance_time()
    x_begin, y_begin, x_end, y_end = network.x_begin, network.y_begin, network.x_end, network.y_end
    rows = [header]
    for i in range(network.n):
        population = network.static_population[i]
        rows.append([
            _quoted(network.wkt[i]), str(i), str(network.user_id[i]), str(network.section_type[i]),
            fmt(network.length[i], 3), fmt(network.width[i], 3), fmt(network.area[i], 3),
            fmt(network.max_density[i], 3), fmt(network.flow_rate_1w[i], 2), fmt(network.flow_rate_2w[i], 2),
            fmt(network.free_speed[i], 2), fmt(network.initial_population[i], 2),
            fmt(x_begin[i]), fmt(y_begin[i]), fmt(network.z_start[i]), fmt(x_end[i]), fmt(y_end[i]),
            fmt(network.z_end[i]), str(network.node_from[i]), str(network.node_to[i]),
            "0" if population < 0.0001 else fmt(population, 2), fmt(clearance[i], 2), network.name[i],
            fmt(network.static_dir1[i], 2), fmt(network.static_dir2[i], 2), "Y" if network.one_way[i] else ""])
    write_table(path, rows)
    write_csvt(f"{path}t", ["String", "Integer", "Integer", "Integer"] + ["Real"] * 14 + ["Integer", "Integer",
                                                                                        "Real", "Real", "String",
                                                                                        "Real", "Real", "String"])


def write_paths_list(path, paths):
    """``pathsListFile.csv`` (with the rounded lengths once the dynamic assignment has run)."""
    with_rounding = any(p.rounded_length is not None for p in paths)
    header = ["from", "to", "demand", "perc path", "profileID", "Nodes", "Sections", "Path length",
              "Path travel time"]
    if with_rounding:
        header += ["Path rounded length", "Path length rounding error"]
    rows = [header]
    for p in paths:
        row = [str(p.origin_id), str(p.destination_id), fmt(p.demand, 4), fmt(p.share, 3), str(p.profile_id),
               PATH_LIST_SEPARATOR.join(str(n) for n in p.nodes),
               PATH_LIST_SEPARATOR.join(str(s) for s in p.sections), fmt(p.length), fmt(p.travel_time)]
        if with_rounding:
            error = 100 * (p.rounding_error if p.rounding_error is not None else 0.0)
            # A path made of boundary sections only has a length of 0: the C++ cast printed INT_MIN
            row += [fmt(p.rounded_length or 0.0), f"{c_trunc(error) if np.isfinite(error) else -2147483648}%"]
        rows.append(row)
    write_table(path, rows)


def route_wkt(path, network):
    """WKT of a path as written by the original engine (6 decimals)."""
    coords = []
    n = len(path.sections)
    for k, section in enumerate(path.sections):
        xy = network.coords[section][:, :2]
        ordered = xy if path.nodes[k] == network.node_from[section] else xy[::-1]
        coords.extend(ordered if k == n - 1 else ordered[:-1])
    return "LINESTRING (" + ",".join(f"{fmt(x)} {fmt(y)}" for x, y in coords) + ")"


def write_routes(path, paths, network):
    """``routes_visualisation.csv`` and its ``.csvt``."""
    rows = [["WKT", "FROM", "TO", "FROM_TO", "PERC_PATH", "DEMAND", "PATH_INDEX"]]
    for index, p in enumerate(paths):
        share, demand = float(fmt(p.share, 3)), float(fmt(p.demand, 4))
        rows.append([_quoted(route_wkt(p, network)), str(p.origin_id), str(p.destination_id),
                     f"{p.origin_id}_{p.destination_id}", fmt(share), fmt(demand), str(index)])
    write_table(path, rows)
    write_csvt(f"{path}t", ["String", "Integer", "Integer", "String", "Real", "Real", "Integer"])


# ---------------------------------------------------------------------- dynamic assignment
def write_peak(path, cells, analysis, time_step, fields, clear_time_category=1):
    """``network_final_peakHour.csv`` and its ``.csvt``."""
    header = ["WKT", "SECTION_ID", "subrecordID", fields.section_type, fields.width, "LENGTH", fields.max_density,
              "criticalDensity", fields.flow_rate_1w, fields.flow_rate_2w, fields.free_speed, fields.area,
              "POP_INIT", "CLEAR_TIME", "CAT_CLEAR_TIME", "MAX_POP", "TIME_MAX_POP", "MAX_DENSITY", "MAX_FLOW_RATE",
              "PEAK_H_POP", "PEAK_H_DENSITY", "TIME_LOS_A", "TIME_LOS_B", "TIME_LOS_C", "TIME_LOS_D", "TIME_LOS_E",
              "TIME_LOS_F", "TIME_LOS_Q", "STATIC_ASS", fields.section_name, "PEAK_H_QUEUE", "MAX_QUEUE",
              "TIME_QUEUE", "CLEAR_TIME_MIN", "MAX_FR_D1", "MAX_FR_D2"]
    a = analysis
    rows = [header]
    for c in range(cells.n):
        clearance = a.clearance_time[c]
        category = c_trunc(clearance / clear_time_category)
        if category < clearance:        # (legacy rounding up, compares a category count with seconds)
            category += 1
        rows.append([
            _quoted(cells.wkt[c]), str(cells.section[c]), str(c), str(cells.section_type[c]),
            fmt(cells.width[c], 2), fmt(cells.length[c], 2), fmt(cells.max_density[c], 2), fmt(0.0, 2),
            fmt(cells.flow_rate_1w[c] * 60.0 / time_step / cells.width[c], 2),
            fmt(cells.flow_rate_2w[c] * 60.0 / time_step / cells.width[c], 2),
            fmt(cells.free_speed[c], 2), fmt(cells.surface[c], 2), fmt(cells.initial_population[c], 3),
            seconds_to_hhmmss(clearance), seconds_to_hhmmss(category * clear_time_category),
            fmt(a.max_population[c], 0), seconds_to_hhmmss(a.time_max_population[c]), fmt(a.max_density[c], 2),
            fmt(a.max_flow_rate[c], 2), fmt(a.peak_population[c], 0), fmt(a.peak_density[c], 2)]
            + [seconds_to_hhmmss(a.time_at_los[label][c]) for label in ("A", "B", "C", "D", "E", "F", "Q")]
            + [fmt(a.static_assignment[c], 2), cells.name[c], fmt(a.peak_queue[c], 2), fmt(a.max_queue[c], 2),
               seconds_to_hhmmss(a.time_in_queue[c]), fmt(clearance / 60.0, 2), fmt(a.max_flow_rate_d1[c], 2),
               fmt(a.max_flow_rate_d2[c], 2)])
    write_table(path, rows)
    write_csvt(f"{path}t", ["String", "Integer", "Integer", "Integer"] + ["Real"] * 9
               + ["String", "String", "Real", "String", "Real", "Real", "Real", "Real"] + ["String"] * 7
               + ["Real", "String", "Real", "Real", "String", "Real", "Real", "Real"])


def export_steps(n_rows, time_step, export_time_step):
    """Steps written in the dynamic output (legacy rule, computed in single precision)."""
    if export_time_step < time_step or export_time_step > n_rows * time_step:
        export_time_step = time_step
    dt32, export32 = np.float32(time_step), np.float32(export_time_step)
    steps, current = [], -1
    for step in range(n_rows):
        rounded = int(np.float32(step) * dt32 / export32)
        if rounded != current or step == n_rows - 2:
            steps.append(step)
            current = rounded
    return steps


def write_dynamic(path, result, export_time_step, date="", type_field="TYPE"):
    """``network_final_dynamic.csv`` (streamed: this file can be large) and its ``.csvt``.

    Flows are summed between two exported steps; flow rates are written in ppl/m per exported
    period (the original did not convert them to ppl/m/min).
    """
    cells = result.cells
    n_rows = result.final_step + 1
    if not date:
        date = calendar_date.today().strftime("%d-%m-%Y") + " "
    header = ["WKT", "SECTION_ID", "subrecordID", "TIME_SEC", "TIME_STR", "DENSITY", "POPULATION", "POP_D_1",
              "POP_D_2", "FLOW_OUT", "FLOW_OUT_D_1", "FLOW_OUT_D_2", "FLOW_RATE", "FLOW_RATE_D_1", "FLOW_RATE_D_2",
              "SPEED_D_1", "SPEED_D_2", "QUEUE", "NAME", type_field, "STOP_GO"]
    exported = set(export_steps(n_rows, result.time_step, export_time_step))
    density = result.density
    wkt = [_quoted(w) for w in cells.wkt]
    accumulated = np.zeros((3, cells.n))
    with open(path, "w", encoding=ENCODING, errors=ERRORS, newline="\n") as handle:
        handle.write(";".join(header) + ";\n")
        for step in range(n_rows):
            accumulated += (result.flow_out[step], result.flow_out_d1[step], result.flow_out_d2[step])
            if step not in exported:
                continue
            seconds = float(np.float32(result.time_step)) * step
            time_text = date + seconds_to_hhmmss(seconds)
            write_all = step == n_rows - 2
            for c in np.flatnonzero((result.population[step] > 0.009) | (accumulated[0] > 0.009) | write_all):
                flows = accumulated[:, c]
                values = [wkt[c], str(cells.section[c]), str(c), fmt(seconds, 3), time_text,
                          fmt(density[step, c], 6), fmt(result.population[step, c], 3),
                          fmt(result.population_d1[step, c], 3), fmt(result.population_d2[step, c], 3),
                          fmt(flows[0], 3), fmt(flows[1], 3), fmt(flows[2], 3),
                          fmt(flows[0] / cells.width[c], 3), fmt(flows[1] / cells.width[c], 3),
                          fmt(flows[2] / cells.width[c], 3), fmt(result.speed_d1[step, c], 3),
                          fmt(result.speed_d2[step, c], 3), fmt(result.queue[step, c], 3), cells.name[c],
                          str(cells.section_type[c]), fmt(result.stop_and_go[step, c], 3)]
                handle.write(";".join(values) + ";\n")
            accumulated[:] = 0.0
    write_csvt(f"{path}t", ["String", "Integer", "Integer", "Real(5.2)", "String"] + ["Real(5.2)"] * 13
               + ["String", "Integer", "Real(5.2)"])


def write_summary(path, lines):
    """Text summary: ``lines`` is a list of (label, value) pairs, tab separated."""
    write_table(path, [[label, value] for label, value in lines], sep="\t")


def write_warnings(path, messages):
    write_table(path, [[message, ""] for message in messages])
