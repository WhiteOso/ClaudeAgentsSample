import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from split_bill.cli import main

ROOT = Path(__file__).resolve().parent.parent


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class MainTests(unittest.TestCase):
    def test_example_from_spec(self):
        code, out, err = run_main(["60", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 20,00 €\nLuis: 20,00 €\nMarta: 20,00 €\n")
        self.assertEqual(err, "")

    def test_uneven_split(self):
        code, out, _ = run_main(["10", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 3,34 €\nLuis: 3,33 €\nMarta: 3,33 €\n")

    def test_decimal_amount(self):
        code, out, _ = run_main(["12,50", "Ana", "Luis"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 6,25 €\nLuis: 6,25 €\n")

    def test_missing_people(self):
        code, out, err = run_main(["60"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Uso:", err)

    def test_no_args(self):
        code, _, err = run_main([])
        self.assertEqual(code, 2)
        self.assertIn("Uso:", err)

    def test_invalid_amount(self):
        code, out, err = run_main(["abc", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Importe no válido", err)

    def test_duplicate_names(self):
        code, _, err = run_main(["10", "Ana", "Ana"])
        self.assertEqual(code, 2)
        self.assertIn("repetidos", err)


class ModuleEntryPointTests(unittest.TestCase):
    def test_python_dash_m(self):
        result = subprocess.run(
            [sys.executable, "-m", "split_bill", "60", "Ana", "Luis", "Marta"],
            cwd=ROOT,
            capture_output=True,
            encoding="utf-8",
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["Ana: 20,00 €", "Luis: 20,00 €", "Marta: 20,00 €"],
        )


if __name__ == "__main__":
    unittest.main()
