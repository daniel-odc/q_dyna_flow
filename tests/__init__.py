"""Tests of Q Dyna Flow (run with ``run_tests.bat`` or ``python -m unittest discover -s q_dyna_flow/tests -t .``
from the QGIS plugins folder)."""
import pyogrio     # noqa: F401  GDAL before pyarrow (loaded by pandas), as in QGIS (see engine/__init__.py)
