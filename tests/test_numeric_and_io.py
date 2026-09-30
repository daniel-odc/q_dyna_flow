"""Legacy numeric conventions and text file helpers."""
import tempfile
import unittest
from pathlib import Path

from q_dyna_flow.engine._numeric import c_round, legacy_float, legacy_int, seconds_to_hhmmss
from q_dyna_flow.engine.io.legacy_inputs import ArgFile
from q_dyna_flow.engine.io.legacy_text import count_fields, read_table, write_table


class NumericTest(unittest.TestCase):

    def test_round_half_away_from_zero(self):
        self.assertEqual(c_round(2.5), 3.0)
        self.assertEqual(c_round(-2.5), -3.0)
        self.assertEqual(c_round(0.49), 0.0)

    def test_hhmmss_truncates(self):
        self.assertEqual(seconds_to_hhmmss(3661.9), "01:01:01")
        self.assertEqual(seconds_to_hhmmss(0), "00:00:00")

    def test_legacy_parsing(self):
        self.assertEqual(legacy_float("1.5"), 1.5)
        self.assertEqual(legacy_float('"1.5"'), 0.0)      # strtod stops at the quote
        self.assertEqual(legacy_float(""), 0.0)
        self.assertEqual(legacy_int('"12"'), 12)
        self.assertEqual(legacy_int("3.9"), 3)
        self.assertEqual(legacy_int("abc"), 0)


class TextFileTest(unittest.TestCase):

    def test_trailing_separator_is_not_a_field(self):
        self.assertEqual(count_fields("a;b;"), 2)
        self.assertEqual(count_fields("a;b"), 2)
        self.assertEqual(count_fields(""), 0)

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            write_table(path, [["A", "B"], ["1", "é"]])
            self.assertEqual(path.read_text(encoding="utf-8"), "A;B;\n1;é;\n")
            self.assertEqual(read_table(path), [["A", "B"], ["1", "é"]])
            self.assertEqual(read_table(path, first_line=2, first_column=2), [["é"]])

    def test_arg_file_first_occurrence_wins(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ARG.arg"
            path.write_text("PARAM_NAME;PARAM_VALUE;COMMENTS\nsect_name;NAME;x\nsect_name;OTHER;y\ntimeStep;60;\n")
            arg = ArgFile(path)
            self.assertEqual(arg.text("sect_name"), "NAME")
            self.assertEqual(arg.number("timeStep"), 60.0)
            self.assertIsNone(arg.text("missing"))


if __name__ == "__main__":
    unittest.main()
