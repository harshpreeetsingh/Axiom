import json
import subprocess
import sys
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def test_machine_readable_verdicts(self):
        for candidate, status, code in [
            ("x x add", "equivalent", 0),
            ("x 1 add", "counterexample", 1),
        ]:
            with self.subTest(candidate=candidate):
                result = subprocess.run(
                    [sys.executable, Path(__file__).with_name("axiom.py"),
                     "x 2 mul", candidate],
                    capture_output=True, text=True, timeout=15,
                )
                self.assertEqual(result.returncode, code, result.stderr)
                verdict = json.loads(result.stdout)
                self.assertEqual(verdict["status"], status)
                if code:
                    self.assertNotEqual(verdict["expected"], verdict["actual"])
