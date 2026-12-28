"""Exercise the umbrella's diagnostic accounting with the real Vikela scanner."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
check = runpy.run_path(str(ROOT / "scripts/check-python-guardrails.py"))["check_findings"]


def scan(paths):
    proc = subprocess.run([sys.executable, "-m", "vikela", "--json", *paths],
                          cwd=ROOT / "vikela", stdout=subprocess.PIPE)
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.returncode)
    return json.loads(proc.stdout)


class Guardrails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = scan([ROOT / name for name in (
            "tests/cr100/fork.py", "tests/cr101/fork.py", "tests/cr101/parity.py",
            "tests/cr102/test_cli_contract.py", "umgodi-json/tests/test_live_references.py")])

    def verify(self, findings, exit_code, message, root=ROOT):
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(check(root, findings, len({f["path"] for f in findings})), exit_code)
        self.assertIn(message, output.getvalue())

    def test_exact_counts(self):
        self.verify(self.baseline, 0, "15 expected test findings")
        raw = next(f for f in self.baseline if f["rule"] == "RAI025")
        self.verify([*self.baseline, raw], 1, "1 unexpected findings")
        for rule in ("RAI012", "RAI025"):
            remaining = self.baseline.copy()
            remaining.remove(next(f for f in remaining if f["rule"] == rule))
            self.verify(remaining, 1, f"Expected {rule} diagnostic missing")

    def test_direct_access_in_new_code(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            paths = [root / name for name in ("tests/new.py", "umgodi-json/umgodi/new.py")]
            for path in paths:
                path.parent.mkdir(parents=True)
                path.write_text('from pathlib import Path\nPath("Other.pit").read_bytes()\n')
            findings = scan(paths)
            self.assertEqual({f["path"] for f in findings if f["rule"] == "RAI025"}, set(map(str, paths)))
            self.verify(findings, 1, "2 unexpected findings", root)


if __name__ == "__main__":
    unittest.main()
