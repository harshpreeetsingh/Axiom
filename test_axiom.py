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
