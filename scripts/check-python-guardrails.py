"""Run Vikela across tracked umbrella and submodule Python sources."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

from guardrail_sources import sources


def main():
    root = Path(__file__).resolve().parents[1]
    files = sources(root, "*.py", "*.ipynb")
    if not files:
        raise RuntimeError("No Python sources found")

    run = subprocess.run([sys.executable, "-m", "vikela", "--json", *files],
                         cwd=root / "vikela", stdout=subprocess.PIPE)
    if run.returncode not in (0, 1):
        return run.returncode
    return check_findings(root, json.loads(run.stdout), len(files))


# These tests deliberately exercise the wire format. Keep every occurrence
# explicit. The scanner must still emit an error for each operation.
RAW_FIXTURES = {
    # Overwrite the winner to inject a stale replica.
    "tests/cr100/fork.py": (
        'pit.write_text(json.dumps(list(winner.values())))',
    ),
    # Inspect decisions without replay. Install the original envelope twice for fork injection.
    "tests/cr101/fork.py": (
        'for group in json.loads(canonical.read_text())["Histories"] for r in group if "$JsonPitDecision" in r}',
        'canonical.write_text(original)',
        'assert canonical.read_text() == original and not receipts()',
        'canonical.write_text(original)',
    ),
    # Import exact identity vectors, a 100-revision envelope and legacy tombstone history.
    "tests/cr101/parity.py": (
        'pit.write_text(json.dumps([[first], [vectors[0]["Fragment"]], *[[lap] for lap in laps]]))',
        'pit.write_text(json.dumps({"Format": "JsonPit/4.8", "Histories": [rows]}))',
        'pit.write_text(json.dumps([[fragment(1, Old=42), fragment(2, Deleted=True), fragment(3, New=7)]]))',
    ),
    # Verify physical writes or unchanged bytes independently of pending ChangeFiles.
    "tests/cr102/test_cli_contract.py": (
        'assert "Patched" in (ticket.parent / "Person.pit").read_text(encoding="utf-8-sig")',
        'original = canonical.read_bytes()',
        'assert canonical.read_bytes() == original and ticket.read_text() == held',
        'assert "TicketOnly" in canonical.read_text(encoding="utf-8-sig")',
    ),
}


def check_findings(root, findings, file_count):
    expected = Counter(("RAI025", path, op)
                       for path, operations in RAW_FIXTURES.items() for op in operations)
    # ProtectedAttributeError negative tests.
    for op in ('item["Id"] = "Other"', 'del item["Id"]',
               'item.set_property({"Status": "Bad", "Modified": "invalid"})'):
        expected["RAI012", "umgodi-json/tests/test_live_references.py", op] += 1
    total = expected.total()
    failures = 0
    for finding in findings:
        path = Path(finding["path"])
        relative = path.relative_to(root)
        line = finding["line"]
        rule = finding["rule"]
        if rule in ("RAI012", "RAI025"):
            operation = path.read_text(encoding="utf-8").splitlines()[line - 1].strip()
            if rule == "RAI012":
                operation = operation.removesuffix("# vikela-expected: RAI012").rstrip()
            key = (rule, relative.as_posix(), operation)
            if expected[key]:
                expected[key] -= 1
                continue
        print(f"{relative}:{line}: {finding['rule']} {finding['reason']}")
        failures += 1
    missing = expected.total()
    print(f"Vikela checked {file_count} files: {failures} unexpected findings, "
          f"{total - missing} expected test findings.")
    for rule, path, operation in sorted(expected.elements()):
        print(f"Expected {rule} diagnostic missing in {path}: {operation}")
    return int(bool(failures or missing))


if __name__ == "__main__":
    sys.exit(main())
