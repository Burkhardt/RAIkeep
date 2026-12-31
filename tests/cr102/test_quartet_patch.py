"""A strict patch always targets exactly one pit. No cloud or clock dependencies."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from local_pit_root import seed_local_pit

BIN = Path(sys.executable).parent
TOOLS = {
    "pits": ["dotnet", ROOT / "PitSeeder/pits/bin/Debug/net11.0/pits.dll"],
    "umgodi": [BIN / ("umgodi.exe" if os.name == "nt" else "umgodi")],
    "jpit": [BIN / ("jpit.exe" if os.name == "nt" else "jpit")],
    "cava": ["node", ROOT / "cava-json/dist/cli.js"],
}


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None
            for p in root.rglob("*")}


class QuartetPatch(unittest.TestCase):
    def test_single_pit_only(self):
        for name, tool in TOOLS.items():
            with self.subTest(cli=name), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                data, source = base / "data", base / "source"
                source.mkdir()
                for pit in ("Person", "Object", "Place", "Activity"):
                    folder = data / pit
                    folder.mkdir(parents=True)
                    row = dict(Id="A", Name="Before", Deleted=False,
                               Modified="2020-01-01T00:00:00.0000000Z")
                    seed_local_pit(folder, [row])
                    (source / f"{pit}.json5").write_text('[{"Id":"A","Name":"After"}]')

                def run(*args):
                    env = os.environ.copy()
                    env["PYTHONPATH"] = os.pathsep.join(str(ROOT / d) for d in ("umgodi-json", "inqaba"))
                    return subprocess.run([*tool, *args, "-n", "-r", str(data) + os.sep],
                                          cwd=base, env=env, capture_output=True,
                                          text=True, timeout=60)

                before = snapshot(data)
                for switch in ("--patch", "--id-exists", "-x"):
                    with self.subTest(option=switch):
                        result = run("seed", "--wwwa", "--source", source, switch)
                        self.assertEqual(result.returncode, 1, result)
                        self.assertIn("--patch", result.stdout + result.stderr)
                        self.assertEqual(snapshot(data), before)

                # CR124: the last invalid entity must reject the whole quartet.
                bad = source / "Activity.json5"
                bad.write_text('[{"Id":"A","Name":"After"},{"Id":"Z","What":{"Target":null}}]')
                for mode in (("--wwwa", source), ("Activity", bad)):
                    result = run("seed", mode[0], "--source", mode[1])
                    self.assertNotEqual(result.returncode, 0, result)
                    self.assertIn("What.Target", result.stdout + result.stderr)
                    self.assertEqual(snapshot(data), before)

                # Positive control: exactly the same ID and payload in one named pit.
                result = run("seed", "Person", "--source", source / "Person.json5", "--patch")
                self.assertEqual(result.returncode, 0, result)
                result = run("get", "--wwwa", "--select", "Name", "--json")
                self.assertEqual(result.returncode, 0, result)
                self.assertEqual(json.loads(result.stdout), {
                    "Person": ["After"], "Object": ["Before"],
                    "Place": ["Before"], "Activity": ["Before"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
