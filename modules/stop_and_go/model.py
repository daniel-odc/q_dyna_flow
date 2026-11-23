"""
Stop and go: cycles and phasing (no Qt: used by the engine). See ``stop_and_go/README.md``.

A **cycle** has a name, a unit (minutes or seconds, how its times are shown), a start time, a duration and an end time
(none: until the end of the simulation). The **phasing** of a cycle gives, for each ``stop_and_go_id`` (a field of the
network layer: the links with the same id are closed and opened together), the *go window*: the part of the cycle during
which the links are open (green); the rest of the cycle they are closed (red). The cycle starts with the time ``start``
and repeats every ``duration`` until ``end``.

All times are in seconds here (the cycles table keeps the unit chosen by the user for the interface).
"""
import numpy as np
import pandas as pd

from ...engine.translation import tr

# # Files of a scenario folder
CYCLES_FILE = 'stop_and_go_cycles.csv'
PHASING_FILE = 'stop_and_go_phasing.csv'
FILES = (CYCLES_FILE, PHASING_FILE)

# # Columns
ID_FIELD = 'stop_and_go_id'             # field of the network layer (text)
C_CYCLE, C_UNIT, C_START, C_DURATION, C_END = 'cycle', 'unit', 'start', 'duration', 'end'
C_ID, C_GO_START, C_GO_END, C_INVERTED = 'id', 'go_start', 'go_end', 'inverted'
CYCLE_COLUMNS = [C_CYCLE, C_UNIT, C_START, C_DURATION, C_END]
PHASING_COLUMNS = [C_CYCLE, C_ID, C_GO_START, C_GO_END, C_INVERTED]
UNITS = {'min': 60.0, 's': 1.0}         # seconds in a unit of the cycle
# # Columns of the rules for the simulation (a rule closes the links of an id: from `start` to `end`, closed `stop` s then
# # open `go` s, repeated; see engine/simulation.py)
R_ID, R_START, R_END, R_STOP, R_GO = ID_FIELD, 'start', 'end', 'stop', 'go'


def closed_at(rule, t):
    """Whether a rule (a row of ``StopAndGo.rules()`` or an older rule by name) closes its links at the time(s) `t` (s)"""
    period = rule[R_STOP] + rule[R_GO]
    elapsed = np.asarray(t, dtype=float) - rule[R_START]
    return (elapsed >= 0) & (np.asarray(t) <= rule[R_END]) & (elapsed % period < rule[R_STOP])


def _appended(table, row):
    """A table with a row (a one-row DataFrame) added at the end"""
    return row.copy() if table.empty else pd.concat([table, row], ignore_index=True)


class StopAndGo:
    """The cycles and the phasing of a scenario"""

    FILES = FILES

    def __init__(self, cycles=None, phasing=None):
        self.cycles = cycles if cycles is not None else pd.DataFrame(columns=CYCLE_COLUMNS)
        self.phasing = phasing if phasing is not None else pd.DataFrame(columns=PHASING_COLUMNS)

    def __bool__(self):
        return not self.phasing.empty

    # # Cycles ---------------------------------------------------------------------------------------
    def names(self):
        return list(self.cycles[C_CYCLE])

    def cycle(self, name):
        """The row (Series) of a cycle, None if there is none"""
        rows = self.cycles[self.cycles[C_CYCLE] == name]
        return rows.iloc[0] if len(rows) else None

    def add_cycle(self, name, unit, start, duration, end=None):
        """A cycle added (times in seconds, `end` None: until the end of the simulation); ValueError if it is not valid"""
        name = str(name).strip()
        if not name:
            raise ValueError('A cycle needs a name.')
        if name in self.names():
            raise ValueError(f'A cycle named "{name}" already exists.')
        if unit not in UNITS:
            raise ValueError(f'Unknown unit: {unit} (units: {", ".join(UNITS)}).')
        if duration < UNITS[unit]:
            raise ValueError('The duration of a cycle must be at least one unit.')
        if end is not None and end <= start:
            raise ValueError('The end of a cycle must be after its start.')
        row = pd.DataFrame([[name, unit, float(start), float(duration), np.nan if end is None else float(end)]],
                           columns=CYCLE_COLUMNS)
        self.cycles = _appended(self.cycles, row)

    def edit_cycle(self, name, new_name, unit, start, duration, end=None):
        """A cycle changed (times in seconds; its phasing is kept, cut to the new duration); ValueError if it is not valid"""
        new_name = str(new_name).strip()
        if not new_name:
            raise ValueError('A cycle needs a name.')
        if new_name != name and new_name in self.names():
            raise ValueError(f'A cycle named "{new_name}" already exists.')
        if unit not in UNITS:
            raise ValueError(f'Unknown unit: {unit} (units: {", ".join(UNITS)}).')
        if duration < UNITS[unit]:
            raise ValueError('The duration of a cycle must be at least one unit.')
        if end is not None and end <= start:
            raise ValueError('The end of a cycle must be after its start.')
        mask = self.cycles[C_CYCLE] == name
        self.cycles.loc[mask, CYCLE_COLUMNS] = [new_name, unit, float(start), float(duration),
                                                np.nan if end is None else float(end)]
        rows = self.phasing[C_CYCLE] == name
        self.phasing.loc[rows, C_CYCLE] = new_name
        self.phasing.loc[rows, C_GO_END] = self.phasing.loc[rows, C_GO_END].clip(upper=duration)
        too_late = rows & (self.phasing[C_GO_START] >= self.phasing[C_GO_END])      # the window left the cycle
        self.phasing.loc[too_late, [C_GO_START, C_GO_END, C_INVERTED]] = [0.0, float(duration), False]

    def remove_cycle(self, name):
        """A cycle removed with its phasing"""
        self.cycles = self.cycles[self.cycles[C_CYCLE] != name].reset_index(drop=True)
        self.phasing = self.phasing[self.phasing[C_CYCLE] != name].reset_index(drop=True)

    # # Phasing --------------------------------------------------------------------------------------
    def ids(self, cycle):
        """The ``stop_and_go_id`` of a cycle, in the order they were added"""
        return list(self.phasing.loc[self.phasing[C_CYCLE] == cycle, C_ID])

    def go_window(self, cycle, stop_and_go_id):
        """(start, end) of the go window of an id in a cycle (seconds from the start of the cycle)"""
        row = self.phasing[(self.phasing[C_CYCLE] == cycle) & (self.phasing[C_ID] == stop_and_go_id)].iloc[0]
        return float(row[C_GO_START]), float(row[C_GO_END])

    def add_links(self, cycle, stop_and_go_id):
        """An id added to a cycle, open the first half of it; False if it is already there"""
        row = self.cycle(cycle)
        if row is None:
            raise ValueError(f'Unknown cycle: {cycle}')
        if stop_and_go_id in self.ids(cycle):
            return False
        half = round(float(row[C_DURATION]) / 2 / UNITS[row[C_UNIT]]) * UNITS[row[C_UNIT]] or UNITS[row[C_UNIT]]
        self.phasing = _appended(self.phasing, pd.DataFrame([[cycle, stop_and_go_id, 0.0, float(half), False]],
                                                            columns=PHASING_COLUMNS))
        return True

    def remove_links(self, cycle, stop_and_go_id):
        self.phasing = self.phasing[~((self.phasing[C_CYCLE] == cycle) &
                                      (self.phasing[C_ID] == stop_and_go_id))].reset_index(drop=True)

    def is_inverted(self, cycle, stop_and_go_id):
        """True if the window of the id is a stop window (go / stop / go), False if it is a go window (stop / go / stop)"""
        row = self.phasing[(self.phasing[C_CYCLE] == cycle) & (self.phasing[C_ID] == stop_and_go_id)].iloc[0]
        return bool(row[C_INVERTED])

    def set_inverted(self, cycle, stop_and_go_id, inverted):
        """The window of an id made a stop window (go / stop / go) or a go window (stop / go / stop)"""
        mask = (self.phasing[C_CYCLE] == cycle) & (self.phasing[C_ID] == stop_and_go_id)
        self.phasing.loc[mask, C_INVERTED] = bool(inverted)

    def set_go_window(self, cycle, stop_and_go_id, start, end):
        """The go window of an id in a cycle (seconds from the start of the cycle, within the cycle)"""
        duration = float(self.cycle(cycle)[C_DURATION])
        if not 0 <= start < end <= duration:
            raise ValueError('The go window must be within the cycle.')
        mask = (self.phasing[C_CYCLE] == cycle) & (self.phasing[C_ID] == stop_and_go_id)
        self.phasing.loc[mask, [C_GO_START, C_GO_END]] = [float(start), float(end)]

    def problems(self, network_ids=None):
        """
        The inconsistencies of the plan, as texts: an id in several cycles that are running at the same time (its links
        would follow two cycles), an id no link of the network has (`network_ids`: the ids of the network, None: unknown)
        """
        texts, windows = [], {}
        for cycle in self.cycles.to_dict('records'):
            end = np.inf if pd.isna(cycle[C_END]) else cycle[C_END]
            windows[cycle[C_CYCLE]] = (cycle[C_START], end)
        for stop_and_go_id, group in self.phasing.groupby(C_ID, sort=False):
            names = [name for name in group[C_CYCLE] if name in windows]
            clashing = sorted({a for i, a in enumerate(names) for b in names[i + 1:]
                               if windows[a][0] < windows[b][1] and windows[b][0] < windows[a][1]} |
                              {b for i, a in enumerate(names) for b in names[i + 1:]
                               if windows[a][0] < windows[b][1] and windows[b][0] < windows[a][1]})
            if clashing:
                texts.append(tr('The links of the stop and go id "{id}" are in several cycles running at the same time: '
                                '{cycles}.').format(id=stop_and_go_id, cycles=', '.join(clashing)))
            if network_ids is not None and stop_and_go_id not in network_ids:
                texts.append(tr('No link of the network has the stop and go id "{id}".').format(id=stop_and_go_id))
        return texts

    # # Rules for the simulation -------------------------------------------------------------------------
    def rules(self):
        """
        DataFrame ``R_ID, R_START, R_END, R_STOP, R_GO`` (seconds) of the simulation: one rule per red window of the cycle
        of each id (before and after its go window), the links being closed ``stop`` seconds then open ``go`` seconds
        from ``start`` (the start of the cycle plus the start of the red window) to ``end`` (inf: until the end)
        """
        records = []
        for _, phase in self.phasing.iterrows():
            cycle = self.cycle(phase[C_CYCLE])
            if cycle is None or not phase[C_ID]:
                continue
            duration = float(cycle[C_DURATION])
            end = np.inf if pd.isna(cycle[C_END]) else float(cycle[C_END])
            go_start, go_end = float(phase[C_GO_START]), float(phase[C_GO_END])
            # stop / go / stop: red before and after the window; go / stop / go (inverted): red in the window
            reds = ((go_start, go_end),) if phase[C_INVERTED] is True or phase[C_INVERTED] == 1 else \
                ((0.0, go_start), (go_end, duration))
            for red_start, red_end in reds:
                if red_end - red_start > 1e-9:
                    records.append({R_ID: phase[C_ID], R_START: float(cycle[C_START]) + red_start, R_END: end,
                                    R_STOP: red_end - red_start, R_GO: duration - (red_end - red_start)})
        return pd.DataFrame(records, columns=[R_ID, R_START, R_END, R_STOP, R_GO])

    # # Storage --------------------------------------------------------------------------------------
    def save(self, folder):
        """The two files written in a scenario folder (removed if empty)"""
        from pathlib import Path
        for name, table in ((CYCLES_FILE, self.cycles), (PHASING_FILE, self.phasing)):
            path = Path(folder) / name
            if len(table):
                table.to_csv(path, index=False)
            elif path.exists():
                path.unlink()

    @classmethod
    def load(cls, folder):
        """The cycles and the phasing of a scenario folder (empty if there are none)"""
        from pathlib import Path
        read = lambda name, columns: pd.read_csv(Path(folder) / name, dtype={C_ID: str, C_CYCLE: str}) \
            if (Path(folder) / name).is_file() else pd.DataFrame(columns=columns)
        cycles, phasing = read(CYCLES_FILE, CYCLE_COLUMNS), read(PHASING_FILE, PHASING_COLUMNS)
        if C_INVERTED not in phasing.columns:                                      # files of the first version
            phasing[C_INVERTED] = False
        phasing[C_INVERTED] = phasing[C_INVERTED].fillna(False).astype(bool)
        return cls(cycles[CYCLE_COLUMNS], phasing[PHASING_COLUMNS])
