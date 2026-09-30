"""
Numeric and text-conversion helpers reproducing the behaviour of the original C++ code.

The legacy engine used C conventions (``round`` half away from zero, ``int`` truncation,
``strtod`` returning 0 on trailing characters, ...). These helpers are the single place
where those conventions live, so the rest of the engine can stay readable.
"""
import math

import numpy as np

INT_MAX = 2147483647.0


def c_round(value):
    """Round half away from zero (C ``round``), scalar or array."""
    if np.isscalar(value):
        return float(math.copysign(math.floor(abs(value) + 0.5), value))
    arr = np.asarray(value, dtype=float)
    return np.sign(arr) * np.floor(np.abs(arr) + 0.5)


def c_trunc(value):
    """Truncation towards zero (C cast from double to int)."""
    return int(math.trunc(value))


def seconds_to_hhmmss(seconds):
    """Format a number of seconds as ``HH:MM:SS`` (the value is first truncated to an int)."""
    total = c_trunc(seconds)
    hours = total // 3600 if total >= 0 else -((-total) // 3600)
    minutes = (total - hours * 3600) // 60
    secs = total - hours * 3600 - minutes * 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def fmt(value, precision=6):
    """Fixed-point formatting (``std::fixed << setprecision``)."""
    return f"{value:.{precision}f}"


def legacy_float(text):
    """``strtod`` semantics: the whole string must be a number, otherwise 0."""
    if text is None:
        return 0.0
    if isinstance(text, (int, float, np.integer, np.floating)):
        return 0.0 if (isinstance(text, float) and math.isnan(text)) else float(text)
    text = str(text)
    if text == "" or text != text.rstrip():
        return 0.0
    try:
        return float(text)
    except ValueError:
        return 0.0


def legacy_int(text):
    """``istringstream >> int`` semantics: parse a leading integer, 0 if none."""
    if text is None:
        return 0
    if isinstance(text, (int, np.integer)):
        return int(text)
    if isinstance(text, (float, np.floating)):
        return 0 if math.isnan(text) else c_trunc(text)
    text = str(text)
    if text.startswith('"'):
        text = text[1:]
    text = text.lstrip()
    digits = ""
    for i, char in enumerate(text):
        if char.isdigit() or (i == 0 and char in "+-"):
            digits += char
        else:
            break
    try:
        return int(digits)
    except ValueError:
        return 0


def is_legacy_numeric(text):
    """Legacy ``estNumerique``: only digits, dots and minus signs, not empty."""
    return bool(text) and all(char in "-.0123456789" for char in text)


def is_empty(value):
    """True for None, NaN and empty strings (the GIS 'NULL' values)."""
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return isinstance(value, str) and value == ""
