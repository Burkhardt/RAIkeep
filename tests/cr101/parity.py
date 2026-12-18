"""From the umbrella checkout, use .release-venv Python and locally built Release pits."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
from local_pit_root import local_pit_root

commands = {
    "pits": ["dotnet", root / "PitSeeder/pits/bin/Release/net11.0/pits.dll"],
    "jpit": [Path(sys.executable).parent / "jpit"],
    "umgodi": [Path(sys.executable).parent / "umgodi"],
}


def call(cli, verb, *args, fail=False, activate=False):
    env = os.environ.copy()
    env.pop("RAIKEEP_ENABLE_REVOCATIONS", None)
    if activate:
        env["RAIKEEP_ENABLE_REVOCATIONS"] = "1"
    proc = subprocess.run([*commands[cli], verb, "Driver", *args, "-n", "-r", base, "--json"],
                          text=True, timeout=30, capture_output=True, env=env)
    assert proc.returncode == int(fail), (cli, verb, proc.returncode, proc.stderr, proc.stdout[:300])
    if fail:
        assert proc.stderr
        return
    return json.loads(proc.stdout)


def compare(verb, *args, **options):
    values = [call(cli, verb, *args, **options) for cli in commands]
    assert values[0] == values[1] == values[2], values
    return values[0]


def fragment(tick, key="V", **fields):
    return dict({"Id": key, "Modified": f"2026-01-01T00:00:00.{tick:07}Z", "Deleted": False}, **fields)


def snapshot():
    return {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in folder.iterdir() if p.is_file()}


with local_pit_root(prefix="CR101-") as base:
    folder = Path(base) / "Driver"
    folder.mkdir()
    pit = folder / "Driver.pit"
    vectors = json.loads((root / "JsonPit/JsonPit.Tests/cr101-identity.json").read_text())
    first = fragment(1, BestLapTime=81430, Address={"Zip": 8001, "City": "X"})
    second = fragment(2, BestLapTime=80410, Address={"Zip": 8002})
    third = fragment(3, Address={"City": None}, Team="Blue", Email="later")
    fourth = fragment(4, Address={"Zip": 8003})
    laps = [fragment(i, f"L{i}", Lap=t) for i, t in enumerate((81430, 81650, 80410, 80530), 1)]
    pit.write_text(json.dumps([[first], [vectors[0]["Fragment"]], *[[lap] for lap in laps]]))
    for i, rows in enumerate(([second, third, vectors[1]["Fragment"]], [[fourth], [vectors[2]["Fragment"]]])):
        data = json.dumps(rows).encode()
        (folder / f"63932844345084463{i}_Test-pits-123_{hashlib.sha256(data).hexdigest()}.json").write_bytes(data)
    before = snapshot()
    audit = compare("history", "A", "--revisions")
    assert {r["RevisionId"] for r in audit["Revisions"]} == {v["RevisionId"] for v in vectors[:3]}
    history = compare("history", "V", "--revisions")["Revisions"]
    r4, r3, r2, r1 = [r["RevisionId"] for r in history]
    ordinary = {cli: call(cli, "history", "V") for cli in commands}
    assert all(len(value) == 4 for value in ordinary.values())
    ids = ["--without", r2, "--without", r4]
    assert compare("get", *ids, "--where", "Team == 'Blue'", "--select", "Email,Address") == [
        {"Email": "later", "Address": {"Zip": 8001}}]
    assert compare("get", "V", "--without", r2, "--select", "Address.Zip") == 8003
    assert compare("get", "V", "--without", r2, "--select", "BestLapTime") == 81430
    l3 = compare("history", "L3", "--revisions")["Revisions"][0]["RevisionId"]
    assert min(r["Lap"] for r in compare("get", "--without", l3) if "Lap" in r) == 80530
    compare("get", "L3", "--without", l3, fail=True)
    for wrong in (r1[:8], l3, "r1-" + "0"*64):
        compare("get", "V", "--without", wrong, fail=True)
    compare("get", "V", "--without", r2, "--at", first["Modified"], fail=True)
    compare("get", "V", "--without", r2, "--where", "Team == 'Blue'", fail=True)
    assert snapshot() == before
    print("Legacy canonical, flat and nested replay, projections, bad selectors and zero file changes passed", flush=True)
    compare("revoke", "V", r2, "--reason", "pre-flight", fail=True)
    assert snapshot() == before
    assert call("pits", "revoke", "V", r2, "--reason", "Track limits", activate=True)["Status"] == "Revoked"
    assert compare("get", "V", "--select", "BestLapTime") == 81430
    assert compare("revoke", "V", r2, "--reason", "repeat")["Outcome"] == "Unchanged"
    assert call("umgodi", "reinstate", "V", r2, "--reason", "Appeal")["Status"] == "Active"
    decisions = compare("history", "V", "--revisions")["Decisions"]
    assert [r["Reason"] for r in decisions] == ["Appeal", "Track limits"]
    for stamp, expected in zip((first, second, *reversed(decisions)), (81430, 80410, 81430, 80410)):
        assert compare("get", "V", "--at", stamp["Modified"], "--select", "BestLapTime") == expected
    assert {cli: call(cli, "history", "V") for cli in commands} == ordinary
    print("Activation, audit, legacy history, idempotence and all four inclusive cutoffs passed")


def measure(cli):
    from statistics import median
    from time import perf_counter
    target = call(cli, "history", "V", "--revisions")["Revisions"][0]["RevisionId"]
    samples = [[], []]
    for iteration in range(8):
        for exclude in (iteration % 2, 1 - iteration % 2):
            options = ["--without", target] if exclude else []
            start = perf_counter()
            result = call(cli, "get", "V", "--select", "Value", *options)
            duration = perf_counter() - start
            assert result == 100 - exclude
            if iteration:
                samples[exclude].append(duration * 1000)
    print(cli, "median ms, ordinary and without", *[round(median(s), 2) for s in samples])


with local_pit_root(prefix="CR101-bench-") as base:
    folder = Path(base) / "Driver"
    folder.mkdir()
    pit = folder / "Driver.pit"
    rows = [fragment(i, Value=i, Team="Blue") for i in range(1, 101)]
    pit.write_text(json.dumps({"Format": "JsonPit/4.8", "Histories": [rows]}))
    before = snapshot()
    for cli in commands:
        measure(cli)
    assert before == snapshot()

with local_pit_root(prefix="CR101-enable-") as base:
    folder = Path(base) / "Driver"
    folder.mkdir()
    pit = folder / "Driver.pit"
    pit.write_text(json.dumps([[fragment(1, Old=42), fragment(2, Deleted=True), fragment(3, New=7)]]))
    target = compare("history", "V", "--revisions")["Revisions"][1]["RevisionId"]
    assert compare("get", "V", "--without", target)["Old"] == 42
    assert compare("get", "V", "--at", fragment(2)["Modified"], "--with-deleted")["Deleted"]
    assert call("jpit", "revoke", "V", target, "--reason", "Review", activate=True)["Status"] == "Revoked"
    assert compare("get", "V")["Old"] == 42
    for cli, command in commands.items():
        exported = call(cli, "export")
        assert "42" in json.dumps(exported) and "$JsonPitDecision" not in json.dumps(exported)
        grep = subprocess.check_output([*command, "grep", "42", "Driver", "-n", "-r", base, "--json"], text=True, timeout=30)
        assert json.loads(grep)[0]["Old"] == 42
        proc = subprocess.run([*command, "get", "--wwwa", "--without", target, "-r", base, "-n"],
                              capture_output=True, text=True, timeout=30)
        assert proc.returncode == 1 and "--without" in proc.stderr
    assert call("pits", "reinstate", "V", target, "--reason", "Review closed")["Status"] == "Active"
    assert "Old" not in compare("get", "V")
    print("Python activation, deletion preview, recreation and C# reinstatement passed")
