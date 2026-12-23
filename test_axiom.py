import unittest
from axiom import check, concrete, parse


class Rewrite(unittest.TestCase):
    def test_strength_reduction(self):
        self.assertEqual(check("x x add", "x 2 mul")["status"], "equivalent")

    def test_bad_rewrite(self):
        result = check("x 1 sub", "x 1 add")
        self.assertNotEqual(result["expected"], result["actual"])

    def test_wraparound(self):
        self.assertEqual(check("9223372036854775807 1 add", "-9223372036854775808")["status"], "equivalent")

    def test_compiler_input(self):
        self.assertEqual(concrete("x 2 mul", -7), "-7 2 mul\n")

    def test_invalid(self):
        for source in ("x add", "x x", "exec", "9223372036854775808"):
            with self.assertRaises(ValueError):
                parse(source)

    def test_non_equivalent_cli_fails_before_compilation(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import subprocess
        import sys
        with TemporaryDirectory() as folder:
            out = Path(folder) / "candidate"
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("axiom.py")),
                 "x", "x 1 add", "--exprc", "missing", "--out", str(out)],
                capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 1)
            self.assertIn("counterexample", result.stdout)
            self.assertFalse(out.exists())

    def test_concrete_bounds(self):
        for n in (2**63, -2**63 - 1):
            with self.assertRaises(ValueError):
                concrete("x", n)

    def test_token_budget(self):
        with self.assertRaises(ValueError):
            parse("x " + "neg " * 128)
