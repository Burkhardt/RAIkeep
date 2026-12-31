# CR102 — Why a strict patch targets one pit

**Decision for RAIkeep 4.9.0.** Reject `seed --wwwa --patch` before opening a writer. The same restriction applies to `add`, `-x` and `--id-exists`. Exit with code 1, explain the invalid combination and leave all four pit directories unchanged.

## What went wrong

I built Cava commit `47aa227` separately and ran the test below against it. The source directory contained Person.json5, Object.json5, Place.json5 and Activity.json5. Each supplied the same sparse change to an existing, living item A.

```json
[{"Id":"A","Name":"After"}]
```

| Invocation on a fresh local fixture | Exit | Person | Object | Place | Activity |
|---|---:|---|---|---|---|
| Initial state | — | Before | Before | Before | Before |
| pits seed --wwwa --patch | 1 | Before | Before | Before | Before |
| cava seed --wwwa --patch at 47aa227 | 0 | After | After | After | After |
| Required result on all engines | 1 | Before | Before | Before | Before |
| Positive control, seed Person --patch | 0 | After | Before | Before | Before |

Old Cava reported one written and zero unchanged for each pit. It accepted the combination and processed the four sources. A fixture with a missing ID could have hidden this bug. An ordinary strict patch could reject that ID even when the command parser incorrectly allows quartet mode.

## Which operation to choose

A normal seed merges supplied properties and preserves omitted properties. It can create new items. A strict patch additionally requires every supplied ID to exist in living state in the named pit. Quartet seeding reads four files and processes four independent pits. Checking each file as it is reached would allow earlier writes to survive a later validation failure. A pre-scan alone would still leave concurrent changes and partial write failures to handle.

We keep the existing [pits contract](../PitSeeder/pits/Program.cs) and [Python guard](../umgodi-json/umgodi/cli.py) in [Cava](../cava-json/src/cli.ts). Silently ignoring the switch would permit inserts. Extending strict semantics across four pits would require a separate failure and recovery contract.

For a local scratch root and input directory, choose the command that expresses your intent. Substitute any of `pits`, `umgodi`, `jpit` or `cava` for the executable.

```sh
# Require existing living IDs in Person only
cava seed Person --source "$source/Person.json5" --patch -r "$root/"

# Allow ordinary merges and inserts across the quartet
cava seed --wwwa --source "$source" -r "$root/"
```

Callers migrating from the early Cava build can issue four named strict patches if separate outcomes are acceptable. Check each exit status. Stopping at the first error does not roll back earlier successful commands.

## Run the regression

From the umbrella checkout with the release virtual environment, Python CLI entry points and npm dependencies installed, build the local candidates first.

```sh
dotnet build PitSeeder/pits/pits.csproj -p:UseLocalRAIkeepSources=true
npm --prefix lastro run build
npm --prefix cava-json run build
.release-venv/bin/python tests/cr102/test_quartet_patch.py
```

The [executable test](../tests/cr102/test_quartet_patch.py) uses Python's standard unittest runner to launch the actual programs. This is a CLI integration test across three engines and four executable names. Each gets its own temporary directory. It compares relative paths and bytes after every rejection, including any remaining flags, receipts and change files. It checks the projected values after a successful named patch too. A final snapshot cannot detect transient writes that were removed during execution. No cloud sync is required.

## Complete test code

```python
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
```
