"""Local CR102 parity. No provider, clock, or user configuration mutations."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
from local_pit_root import local_pit_root

tools = {
    "pits": ["dotnet", root / "PitSeeder/pits/bin" / ("Debug" if "--debug-build" in sys.argv else "Release") / "net11.0/pits.dll"],
    "umgodi": [Path(sys.executable).parent / "umgodi"],
    "jpit": [Path(sys.executable).parent / "jpit"],
    "cava": ["node", root / "cava-json/dist/cli.js"],
}
assert (root / "lastro/tests/golden.json").read_bytes() == (root / "RaiImage/RaiImage.Tests/cr102.json").read_bytes()
assert (root / "cava-json/tests/identity.json").read_bytes() == (root / "JsonPit/JsonPit.Tests/cr101-identity.json").read_bytes()


def invoke(tool, verb, *args, activate=False, fail=False):
    env = os.environ.copy()
    env.pop("RAIKEEP_ENABLE_REVOCATIONS", None)
    if activate:
        env["RAIKEEP_ENABLE_REVOCATIONS"] = "1"
    result = subprocess.run([*tools[tool], verb, "Driver", *args, "-n", "-r", base + os.sep, *([] if verb == "seed" else ["--json"])],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == int(fail), (tool, verb, result.stderr[:500], result.stdout[:200])
    if not fail and verb != "seed":
        return json.loads(result.stdout)


def compare(*args):
    values = {tool: invoke(tool, *args) for tool in tools}
    assert all(v == values["pits"] for v in values.values()), values
    return values["pits"]


with local_pit_root(prefix="cr102-") as base:
    directory = Path(base) / "Driver"
    directory.mkdir()
    source = Path(base) / "seed.json"
    for name in ("cava", "pits", "jpit"):
        source.write_text(json.dumps({"Id": "Max", "Who": {name: name}}))
        invoke(name, "seed", "--source", source)
    before = {p: p.read_bytes() for p in directory.iterdir()}
    result = compare("get", "--where", "Who.cava == 'cava'", "--select", "Id,Who")
    assert set(result[0]["Who"]) == {"cava", "pits", "jpit"}
    history = compare("history", "Max", "--revisions")["Revisions"]
    key = history[-1]["RevisionId"]
    assert "cava" not in compare("get", "Max", "--without", key)["Who"]
    invoke("cava", "revoke", "Max", key, "--reason", "locked", fail=True)
    assert before == {p: p.read_bytes() for p in directory.iterdir()}
    print("Three writers, four readers, projection, preview and activation lock passed", flush=True)
    invoke("cava", "revoke", "Max", key, "--reason", "Review", activate=True)
    assert "cava" not in compare("get", "Max")["Who"]
    invoke("pits", "reinstate", "Max", key, "--reason", "Appeal")
    assert compare("get", "Max")["Who"]["cava"] == "cava"
    assert len(compare("history", "Max", "--revisions")["Decisions"]) == 2
    print("Cava activation and revocation, pits reinstatement and four-way audit passed")

# Feed the same on-disk flat and nested changes to every engine. Avoid a
# canonical side effect that could hide a reader's inability to replay them.
for nested in (False, True):
    with local_pit_root(prefix="cr102-replay-") as base:
        directory = Path(base) / "Driver"
        directory.mkdir()
        (directory / "Driver.pit").write_text("[]")
        rows = [
            {"Id": key, "Modified": f"2026-01-01T00:00:0{i}.0000000Z", "Deleted": False, "Lap": i}
            for i, key in enumerate(("A", "B", "A"), 1)
        ]
        payload = json.dumps([[r] for r in rows] if nested else rows, separators=(",", ":")).encode()
        digest = hashlib.sha256(payload).hexdigest()
        change = directory / f"639028224010000000_Peer-cava-1_{digest}.json"
        change.write_bytes(payload)
        before = {p: p.read_bytes() for p in directory.iterdir()}
        assert compare("get", "A", "--select", "Lap") == 3
        assert compare("get", "A", "--at", rows[0]["Modified"], "--select", "Lap") == 1
        assert len(compare("history", "A", "--revisions")["Revisions"]) == 2
        assert before == {p: p.read_bytes() for p in directory.iterdir()}
        print(f"All readers replayed {'nested' if nested else 'flat'} A1, B1, A2 without writes")

# Exercise a Cava-written event archive through the C# and Python audit readers.
with local_pit_root(prefix="cr102-events-") as base:
    source = Path(base) / "seed.json"
    source.write_text('{"Id":"A","Team":"Blue"}')
    invoke("cava", "seed", "--source", source)
    events = Path(base) / "Driver" / "Events"
    events.mkdir(exist_ok=True)
    event = {"SchemaVersion":"1", "EventId":"local-check", "Machine":"fixture",
             "Level":"Warning", "UtcTime":"2020-01-01T00:00:00Z", "Message":"Archive round trip"}
    (events / "local.event").write_text(json.dumps(event))
    assert compare("audit", "--machine", "fixture") == [event]
    assert invoke("cava", "maintain", "--archive-events", "--apply")["EventFilesArchived"] == 1
    assert not (events / "local.event").exists()
    assert compare("audit", "--machine", "fixture") == [event]
    print("Loose and Cava-archived events agree in all four readers")
