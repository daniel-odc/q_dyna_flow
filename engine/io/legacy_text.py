"""
Low-level reading and writing of the legacy SENSE text files.

All SENSE files are semicolon-separated text tables without quoting rules: a value is simply
the text between two separators (WKT geometries contain commas, never semicolons). Every
written row ends with a trailing separator.

Files are read and written as UTF-8 with ``surrogateescape`` so that any byte sequence
(e.g. Latin-1 section names) round-trips unchanged.
"""
from pathlib import Path

ENCODING = "utf-8"
ERRORS = "surrogateescape"
SEPARATOR = ";"


def read_lines(path):
    """Return the lines of a text file without line terminators."""
    with open(path, "r", encoding=ENCODING, errors=ERRORS, newline=None) as handle:
        return handle.read().splitlines()


def _split(line, n_columns=None, sep=SEPARATOR):
    values = line.split(sep)
    if n_columns is None:
        return values
    if len(values) < n_columns:
        values += [""] * (n_columns - len(values))
    return values[:n_columns]


def count_fields(line, sep=SEPARATOR):
    """Number of fields of a line; a trailing separator does not create an extra empty field."""
    if line == "":
        return 0
    return line[:-1].count(sep) + 1


def read_table(path, first_line=1, first_column=1, sep=SEPARATOR, max_rows=None):
    """Read a table of strings like the legacy ``chargeTab_str``.

    :param first_line: 1-based line where the table starts (it defines the number of columns).
    :param first_column: 1-based first column kept.
    :param max_rows: maximum number of rows to read (``None`` = all).
    """
    lines = read_lines(path)[first_line - 1:]
    if not lines:
        return [[]]
    n_columns = count_fields(lines[0], sep)
    rows = []
    for line in lines:
        rows.append(_split(line, n_columns, sep)[first_column - 1:])
        if max_rows is not None and len(rows) == max_rows:
            break
    return rows or [[]]


def find_column(header, name, required=True):
    """Index of ``name`` in ``header`` (case insensitive), ``-1`` if absent and not required."""
    target = (name or "").lower()
    for index, title in enumerate(header):
        if title.lower() == target:
            return index
    if required:
        raise KeyError(name)
    return -1


def write_table(path, rows, sep=SEPARATOR):
    """Write rows of strings, each value followed by the separator (legacy ``tabStr_versFich``)."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=ENCODING, errors=ERRORS, newline="\n") as handle:
        for row in rows:
            handle.write("".join(f"{value}{sep}" for value in row) + "\n")


def write_csvt(path, types):
    """Write the QGIS ``.csvt`` companion file giving the field types."""
    write_table(path, [types], sep=",")
