"""
Files of the OD matrix and of the OD profiles of a scenario: sparse tables, one record per OD pair that has one.

* ``od_matrix``: columns ``origin``, ``destination``, ``volume``; a pair without record has no demand (blank cell in
  the interface), a pair with a volume of 0 is a record too (shown as 0).
* ``od_profiles``: columns ``origin``, ``destination``, ``profile_id``; only the pairs that do not follow profile 0.

The files are Parquet (large matrices) or CSV (small ones, the same columns): below ``cfg.MATRIX_CSV_BELOW`` records
in the matrix (OD pairs) the CSV format is used, from it on the Parquet format. :func:`load` converts the files that are
not in the format wanted (and the older CSV files, laid out as a grid with one column per destination);
:func:`save` writes the files in the format wanted.

Parquet is written with ``fastparquet``: pyarrow cannot be imported in some QGIS versions (3.34) and fails to write in
others (3.44).
"""
import hashlib
import logging
import os
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfg

log = logging.getLogger(__name__)

CSV, PARQUET = '.csv', '.parquet'
FORMATS = (CSV, PARQUET)
ORIGIN, DESTINATION, VOLUME, PROFILE_ID = 'origin', 'destination', 'volume', 'profile_id'
# {stem of the files: column of the values}
TABLES = {cfg.MATRIX_STEM: VOLUME, cfg.PROFILE_IDS_STEM: PROFILE_ID}
PARQUET_ENGINE = 'fastparquet'


def file_names(stem):
    """Names the files of a table can have, one per format"""
    return [f'{stem}{extension}' for extension in FORMATS]


def _existing(folder, stem):
    """Files of a table in the folder, the most recently written first"""
    paths = [Path(folder) / name for name in file_names(stem) if (Path(folder) / name).is_file()]
    return sorted(paths, key=lambda path: path.stat().st_mtime_ns, reverse=True)


# # Reading ----------------------------------------------------------------------------------------
def _records_of_grid(grid, column):
    """Records of an older CSV file (laid out as a grid: row = origin, column = destination; blank cells and, for the
    volumes, zeros are not records; the profiles that are not 0 are)"""
    grid.index = grid.index.astype(int)
    grid.columns = grid.columns.astype(float).astype(int)
    values = grid.to_numpy(dtype=float)
    keep = ~np.isnan(values) & (values != 0)
    rows, columns = np.nonzero(keep)
    return pd.DataFrame({ORIGIN: grid.index.to_numpy()[rows], DESTINATION: grid.columns.to_numpy()[columns],
                         column: values[rows, columns]})


def read_records(path, column):
    """Records of a file: DataFrame ``origin``, ``destination``, ``column`` (volume or profile_id)
    :return: (records, True if the file is an older CSV grid)"""
    path = Path(path)
    if path.suffix == PARQUET:
        table, legacy = pd.read_parquet(path, engine=PARQUET_ENGINE), False
    else:
        table = pd.read_csv(path)
        legacy = not {ORIGIN, DESTINATION, column} <= set(table.columns)
        if legacy:
            table = _records_of_grid(pd.read_csv(path, index_col=0), column)
    table = table[[ORIGIN, DESTINATION, column]].dropna()
    table = table.astype({ORIGIN: np.int64, DESTINATION: np.int64,
                          column: np.int64 if column == PROFILE_ID else float})
    return table.reset_index(drop=True), legacy


def _dense(volumes, profiles):
    """(matrix, profile ids) from the records: origins and destinations of both tables, ascending; missing pairs are
    NaN in the matrix and profile 0"""
    origins = np.union1d(volumes[ORIGIN].to_numpy(), profiles[ORIGIN].to_numpy())
    destinations = np.union1d(volumes[DESTINATION].to_numpy(), profiles[DESTINATION].to_numpy())
    if not len(origins) or not len(destinations):
        return pd.DataFrame(), None
    matrix = np.full((len(origins), len(destinations)), np.nan)
    ids = np.zeros(matrix.shape, dtype=np.int64)
    for records, array, column in ((volumes, matrix, VOLUME), (profiles, ids, PROFILE_ID)):
        array[np.searchsorted(origins, records[ORIGIN].to_numpy()),
              np.searchsorted(destinations, records[DESTINATION].to_numpy())] = records[column].to_numpy()
    return (pd.DataFrame(matrix, index=pd.Index(origins), columns=pd.Index(destinations)),
            pd.DataFrame(ids, index=pd.Index(origins), columns=pd.Index(destinations)))


def _read_table(folder, stem, column):
    """(records, format of the file read, if any, True if it is an older CSV grid or if there are other files)"""
    paths = _existing(folder, stem)
    if not paths:
        return pd.DataFrame({ORIGIN: [], DESTINATION: [], column: []}).astype(
            {ORIGIN: np.int64, DESTINATION: np.int64, column: np.int64 if column == PROFILE_ID else float}), None, False
    records, legacy = read_records(paths[0], column)
    return records, paths[0].suffix, legacy or len(paths) > 1


def wanted_format(count, csv_below=None):
    """CSV below ``csv_below`` records (default ``cfg.MATRIX_CSV_BELOW``), else Parquet"""
    csv_below = cfg.MATRIX_CSV_BELOW if csv_below is None else csv_below
    return CSV if count < csv_below else PARQUET


def load(folder, csv_below=None):
    """
    Matrix and OD profiles of a scenario folder, converted first if their files are not in the format wanted: the new
    files are written, read back and checked, then the old ones deleted (a file that cannot be converted is kept and
    read as it is).
    :return: (matrix, profile ids): DataFrames of origins x destinations (the ids of both tables), the matrix with
        NaN where a pair has no record, the profile ids with 0; (empty DataFrame, None) without records
    """
    folder = Path(folder)
    (volumes, volume_format, volume_old), (profiles, profile_format, profile_old) = (
        _read_table(folder, stem, column) for stem, column in TABLES.items())
    wanted = wanted_format(len(volumes), csv_below)
    if any(found is not None and (found != wanted or old)
           for found, old in ((volume_format, volume_old), (profile_format, profile_old))):
        try:
            _write(folder, volumes, profiles, wanted)
        except (OSError, ValueError, ImportError) as error:
            log.warning('OD files of %s not converted to %s: %s', folder, wanted, error)
    return _dense(volumes, profiles)


# # Writing ----------------------------------------------------------------------------------------
def matrix_records(matrix):
    """Records (``origin``, ``destination``, ``volume``) of a matrix: its cells that are not NaN"""
    return _records(matrix, VOLUME, lambda values: ~np.isnan(values))


def profile_records(profile_ids):
    """Records (``origin``, ``destination``, ``profile_id``) of the profile of each OD pair: those that are not 0"""
    return _records(profile_ids, PROFILE_ID, lambda values: values != 0)


def _records(table, column, keep):
    if table is None or table.empty:
        return pd.DataFrame({ORIGIN: np.empty(0, np.int64), DESTINATION: np.empty(0, np.int64),
                             column: np.empty(0, np.int64 if column == PROFILE_ID else float)})
    values = table.to_numpy(dtype=float)
    rows, columns = np.nonzero(keep(values))
    out = values[rows, columns]
    return pd.DataFrame({ORIGIN: table.index.to_numpy(dtype=np.int64)[rows],
                         DESTINATION: table.columns.to_numpy(dtype=np.int64)[columns],
                         column: out.astype(np.int64) if column == PROFILE_ID else out})


def _write_table(path, records):
    """Records written to a file (CSV or Parquet by its extension) through a temporary file, then checked"""
    temporary = path.with_name(path.name + '.tmp')
    try:
        if path.suffix == PARQUET:
            records.to_parquet(temporary, engine=PARQUET_ENGINE, index=False)
            check = pd.read_parquet(temporary, engine=PARQUET_ENGINE)
        else:
            records.to_csv(temporary, index=False)
            check = pd.read_csv(temporary)
        if len(check) != len(records):
            raise ValueError(f'{path.name}: {len(check)} records read back, {len(records)} written')
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _write(folder, volumes, profiles, extension):
    """The records written in the format ``extension``; the files of the other format and the files of empty tables
    deleted"""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for (stem, _), records in zip(TABLES.items(), (volumes, profiles)):
        if len(records):
            _write_table(folder / f'{stem}{extension}', records)
        for name in file_names(stem):
            if (len(records) == 0 or not name.endswith(extension)) and (folder / name).exists():
                (folder / name).unlink()


def save(folder, matrix, profile_ids, csv_below=None):
    """Matrix and OD profiles written in the folder, in the format their number of records asks for"""
    volumes, profiles = matrix_records(matrix), profile_records(profile_ids)
    _write(folder, volumes, profiles, wanted_format(len(volumes), csv_below))


# # Fingerprint ------------------------------------------------------------------------------------
_HASHES = {}        # {(folder, size and modification time of the files): hash}


def content_hash(folder):
    """Hash of the records of the OD matrix and OD profiles files (not of their bytes: the same records in CSV or
    Parquet give the same hash). Kept while the files do not change (reading a large matrix takes a second)"""
    stamp = (str(Path(folder).resolve()), tuple((path.name, path.stat().st_mtime_ns, path.stat().st_size)
                                                for stem in TABLES for path in _existing(folder, stem)))
    if stamp not in _HASHES:
        if len(_HASHES) >= 16:
            _HASHES.pop(next(iter(_HASHES)))
        _HASHES[stamp] = _content_hash(folder)
    return _HASHES[stamp]


def _content_hash(folder):
    digest = hashlib.sha1(usedforsecurity=False)     # change detection only
    for stem, column in TABLES.items():
        paths = _existing(folder, stem)
        if not paths:
            continue
        records, _ = read_records(paths[0], column)
        records = records.sort_values([ORIGIN, DESTINATION])
        digest.update(stem.encode())
        digest.update(pd.util.hash_pandas_object(records, index=False).to_numpy().tobytes())
    return digest.hexdigest()
