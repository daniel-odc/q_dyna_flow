"""
Import of OD matrix files.

A file is first read as a raw grid of cells (one reader per file format, :data:`READERS`, formats listed in
``cfg.MATRIX_IMPORT_FORMATS``), then turned into a matrix (index = origin ids, columns = destination ids,
values = volumes) according to its layout:

* **from, to, volume** (:data:`COLUMNS`): three columns of the file, chosen by the user (:func:`grid_to_matrix`) or
  guessed (:func:`guess_layout`: named as in ``cfg.MATRIX_COLUMNS``, or the first three); the volumes of a pair
  given twice are summed;
* **square** (:data:`SQUARE`): first column = origins, first row = destinations, cells = volumes (the top left cell is ignored).

To add a format: a reader ``path -> raw grid`` in :data:`READERS` and its extension in
``cfg.MATRIX_IMPORT_FORMATS``.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfg
from .errors import InputDataError
from .translation import tr

MAX_SHOWN = 5       # wrong values listed in the error messages
SMALL_GRID = 10000  # cells: blank texts cleaned (larger grids: as read)


# # Readers: path -> raw grid (DataFrame of the cells, the first row of the file included) -------------
def read_csv_grid(path):
    """Grid of a csv file (separator guessed: comma, semicolon, tab...)"""
    return pd.read_csv(path, sep=None, engine='python', header=None, dtype=str, skip_blank_lines=True,
                       encoding_errors='replace')


def read_excel_grid(path):
    """Grid of the first sheet of an Excel file (xls: xlrd, xlsx: openpyxl)"""
    try:
        return pd.read_excel(path, sheet_name=0, header=None, dtype=object)
    except ImportError as error:
        raise InputDataError(tr('Excel files cannot be read: {error}').format(error=error)) from error


def read_dbf_grid(path):
    """Grid of a dBase table: its field names as first row"""
    import pyogrio
    table = pyogrio.read_dataframe(path, read_geometry=False)
    return pd.DataFrame([list(table.columns)] + table.astype(object).values.tolist())


READERS = {'csv': read_csv_grid, 'xls': read_excel_grid, 'xlsx': read_excel_grid, 'dbf': read_dbf_grid}


# # Grid -> matrix -------------------------------------------------------------------------------------
COLUMNS, SQUARE = 'columns', 'square'       # layouts: "from, to, volume" columns, square matrix
KEYS = ('from', 'to', 'volume')


def read_grid(path):
    """Raw grid of a matrix file (reader of its extension), blank cells NaN, empty rows and columns dropped"""
    path = Path(path)
    extension = path.suffix.lower().lstrip('.')
    if extension not in cfg.MATRIX_IMPORT_FORMATS or extension not in READERS:
        raise InputDataError(tr('Unknown matrix file format: {extension} (formats: {formats}).').format(
            extension=path.suffix or path.name, formats=', '.join(cfg.MATRIX_IMPORT_FORMATS)))
    if not path.is_file():
        raise InputDataError(tr('File not found: {path}').format(path=path))
    return _prepared(READERS[extension](path))


def read_matrix(path, layout=None, columns=None):
    """
    OD matrix of a file (format of its extension)
    :param layout, columns: see :func:`grid_to_matrix` (default: guessed)
    :return: DataFrame, index = origin ids, columns = destination ids (int), values = volumes (float)
    """
    return grid_to_matrix(read_grid(path), layout, columns)


def _prepared(grid):
    if grid.size <= SMALL_GRID:         # large grids: empty cells already NaN (readers)
        grid = grid.mask(grid.map(_blank) if hasattr(grid, 'map') else grid.applymap(_blank))
    grid = grid.dropna(how='all').dropna(axis=1, how='all').reset_index(drop=True)
    grid.columns = range(grid.shape[1])
    return grid


def _blank(value):
    return isinstance(value, str) and not value.strip()


def has_header(grid):
    """First row of a "from, to, volume" grid: names (not all numbers)"""
    return not pd.Series(_numbers(grid.iloc[0].to_numpy())[0]).notna().all()


def column_names(grid):
    """Name of each column of the grid: its first row if it is a header, else 'Column n'"""
    if grid.empty:
        return []
    header = has_header(grid)
    return [str(grid.iat[0, j]).strip() if header and pd.notna(grid.iat[0, j]) else
            tr('Column {number}').format(number=j + 1) for j in range(grid.shape[1])]


def guess_layout(grid):
    """
    Layout of a grid and its columns: (COLUMNS, {'from': column, 'to': column, 'volume': column}) or (SQUARE, None).
    Columns named as in cfg.MATRIX_COLUMNS, or 3 columns of numbers, or a first row of names: "from, to, volume"
    (first 3 columns by default); a first row of OD ids: square.
    """
    if grid.empty:
        return SQUARE, None
    named = _named_columns(grid.iloc[0])
    if named is not None:
        return COLUMNS, named
    header = pd.Series(_numbers(grid.iloc[0].to_numpy())[0])
    if grid.shape[1] == 3 and header.notna().all():
        return COLUMNS, dict(zip(KEYS, range(3)))
    if grid.shape[1] >= 2 and header.iloc[1:].notna().all():
        return SQUARE, None
    if grid.shape[1] >= 3 and header.isna().all():
        return COLUMNS, dict(zip(KEYS, range(3)))
    return SQUARE, None


def grid_to_matrix(grid, layout=None, columns=None):
    """
    Matrix of a raw grid
    :param layout: COLUMNS or SQUARE (None: guessed, see :func:`guess_layout`)
    :param columns: COLUMNS layout: {'from': column, 'to': column, 'volume': column} (numbers of the grid columns;
        None: guessed); a first row of names is skipped
    """
    grid = _prepared(grid)
    if grid.empty or (grid.shape[0] < 2 and grid.shape[1] < 2):
        raise InputDataError(tr('The matrix file is empty.'))
    if layout is None:
        layout, guessed = guess_layout(grid)
        columns = columns or guessed
    if layout == SQUARE:
        return _from_square(grid)
    columns = columns or dict(zip(KEYS, range(3)))
    if len({columns[key] for key in KEYS}) < 3:
        raise InputDataError(tr('Choose 3 different columns for the origins, destinations and volumes.'))
    if max(columns.values()) >= grid.shape[1]:
        raise InputDataError(tr('The matrix file has only {count} columns.').format(count=grid.shape[1]))
    return _from_long(grid.iloc[1:] if has_header(grid[[columns[key] for key in KEYS]]) else grid, columns)


def _named_columns(header):
    """{'from': column, 'to': column, 'volume': column} if the header names them (cfg.MATRIX_COLUMNS), else None"""
    names = {str(name).strip().casefold(): column for column, name in header.items() if pd.notna(name)}
    found = {}
    for key, aliases in cfg.MATRIX_COLUMNS.items():
        column = next((names[a] for a in aliases if a in names), None)
        if column is None:
            return None
        found[key] = column
    return found if len(set(found.values())) == 3 else None


def _numbers(values):
    """
    Numbers of cells (parsed at once; cells not read as numbers parsed again stripped, with a decimal comma)
    :return: float array (NaN: not a number or empty), bool array of the empty cells
    """
    cells = pd.Series(np.asarray(values, dtype=object))
    numbers = pd.to_numeric(cells, errors='coerce').astype(float)
    empty = cells.isna()
    again = numbers.isna() & ~empty
    if again.any():
        text = cells[again].astype(str).str.strip()
        empty[again] = text == ''
        numbers[again] = pd.to_numeric(text.str.replace(',', '.', regex=False), errors='coerce')
    return numbers.to_numpy(), empty.to_numpy()


def _shown(values, wrong):
    return ', '.join(str(v) for v in np.asarray(values, dtype=object)[wrong][:MAX_SHOWN])


def _ids(values, what):
    """Integer OD ids (error listing the values which are not)"""
    numbers, _ = _numbers(values)
    wrong = np.isnan(numbers) | (np.nan_to_num(numbers) % 1 != 0)
    if wrong.any():
        raise InputDataError(tr('{what}: {count} values are not OD ids (integers): {values}').format(
            what=what, count=int(wrong.sum()), values=_shown(values, wrong)))
    return numbers.astype(int)


def _volumes(values):
    """Volumes: numbers (empty cells: 0), not negative"""
    numbers, empty = _numbers(values)
    wrong = np.isnan(numbers) & ~empty
    if wrong.any():
        raise InputDataError(tr('{count} volumes are not numbers: {values}').format(
            count=int(wrong.sum()), values=_shown(values, wrong)))
    numbers = np.nan_to_num(numbers, nan=0.0)
    if (numbers < 0).any():
        raise InputDataError(tr('{count} volumes are negative.').format(count=int((numbers < 0).sum())))
    return numbers


def _from_long(rows, columns):
    """Matrix of "from, to, volume" rows (rows without origin or destination skipped)"""
    rows = rows.dropna(subset=[columns['from'], columns['to']])
    if rows.empty:
        raise InputDataError(tr('The matrix file has no OD pair.'))
    pairs = pd.DataFrame({'from': _ids(rows[columns['from']].to_numpy(), tr('Origins')),
                          'to': _ids(rows[columns['to']].to_numpy(), tr('Destinations')),
                          'volume': _volumes(rows[columns['volume']].to_numpy())})
    matrix = pairs.groupby(['from', 'to'])['volume'].sum().unstack(fill_value=0.0)
    return _named(matrix.astype(float))


def _from_square(grid):
    """Matrix of a square grid: first column = origins, first row = destinations"""
    if grid.shape[0] < 2 or grid.shape[1] < 2:
        raise InputDataError(tr('The matrix file has no OD pair.'))
    destinations = _ids(grid.iloc[0, 1:].to_numpy(), tr('Destinations (first row)'))
    origins = _ids(grid.iloc[1:, 0].to_numpy(), tr('Origins (first column)'))
    for what, ids in ((tr('Origins'), origins), (tr('Destinations'), destinations)):
        twice = pd.Series(ids)[pd.Series(ids).duplicated()].unique()
        if len(twice):
            raise InputDataError(tr('{what} given twice: {ids}').format(
                what=what, ids=', '.join(map(str, twice[:MAX_SHOWN]))))
    block = grid.iloc[1:, 1:].to_numpy()
    values = _volumes(block.ravel()).reshape(block.shape)
    return _named(pd.DataFrame(values, index=origins, columns=destinations))


def _named(matrix):
    matrix.index = pd.Index(matrix.index.astype(int), name=None)
    matrix.columns = pd.Index(matrix.columns.astype(int), name=None)
    return matrix
