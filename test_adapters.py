"""Automated verification suite for FlatDiff adapters and CLI exit codes."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import flatdiff


class AdapterContractTests(unittest.TestCase):
    def test_every_adapter_satisfies_contract_and_cases(self) -> None:
        discovered = flatdiff.discover_adapters()
        self.assertGreaterEqual(len(discovered), 1)
        for spec in discovered:
            with self.subTest(adapter=spec.name):
                self.assertTrue(spec.description, f"{spec.name} missing one-line docstring")
                self.assertIsInstance(spec.extensions, tuple)
                cases = getattr(spec.module, "CASES", None)
                self.assertIsInstance(cases, list)
                self.assertGreaterEqual(len(cases), 2, f"{spec.name} must define >=2 CASES")
                for item in cases:
                    left, right, expected = item[0], item[1], item[2]
                    key = item[3] if len(item) > 3 else None
                    diffs = flatdiff.diff_texts(left, right, format_name=spec.name, key=key)
                    actual = [(d.kind, d.path) for d in diffs]
                    self.assertEqual(actual, expected)

    def test_type_distinction_bool_vs_int(self) -> None:
        diffs = flatdiff.diff_texts('{"flag": 1}', '{"flag": true}', format_name="json_doc")
        self.assertEqual([(d.kind, d.path) for d in diffs], [("~", "$.flag")])

    def test_cli_exit_codes_and_json_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(flatdiff.main(["--list"]), 0)
        self.assertIn("json_doc", buf.getvalue())

        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.json"
            b = Path(tmp) / "b.json"
            a.write_text('{"x": 1, "y": 2}', encoding="utf-8")
            b.write_text('{"y": 2, "x": 1}', encoding="utf-8")
            out_same = io.StringIO()
            with redirect_stdout(out_same):
                self.assertEqual(flatdiff.main([str(a), str(b)]), 0)

            b.write_text('{"y": 3, "x": 1}', encoding="utf-8")
            out_diff = io.StringIO()
            with redirect_stdout(out_diff):
                self.assertEqual(flatdiff.main(["--json", str(a), str(b)]), 1)
            self.assertIn('"$.y"', out_diff.getvalue())


if __name__ == "__main__":
    unittest.main()
