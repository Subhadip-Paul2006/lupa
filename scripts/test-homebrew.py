"""Regression checks for release formula updates; no Homebrew installation required."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("updater", Path(__file__).with_name("update-homebrew.py"))
updater = importlib.util.module_from_spec(spec)
spec.loader.exec_module(updater)


class FormulaUpdateTest(unittest.TestCase):
    def test_release_and_checksum(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory) / "lupa.rb"
            original = Path(__file__).resolve().parents[1].joinpath("Formula/lupa.rb").read_text()
            formula.write_text(original)
            archive = Path(directory) / "lupa-agent.zip"
            archive.write_bytes(b"abc")
            updater.update(formula, "v1.2.3", archive)
            result = formula.read_text()
            self.assertIn('/v1.2.3/lupa-agent.zip"', result)
            self.assertIn('version "1.2.3"', result)
            self.assertIn('sha256 "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"', result)
            updater.update(formula, "v1.2.3", archive)
            self.assertEqual(result, formula.read_text())
            for invalid in ("main", "v1.2", "v1.2.3/evil"):
                with self.assertRaises(ValueError):
                    updater.update(formula, invalid, archive)
                self.assertEqual(result, formula.read_text())
            formula.write_text(result.replace('  version "1.2.3"\n', ""))
            before = formula.read_text()
            with self.assertRaises(ValueError):
                updater.update(formula, "v2.0.0", archive)
            self.assertEqual(before, formula.read_text())


if __name__ == "__main__":
    unittest.main()
