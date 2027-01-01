"""Local CR102 parity. No provider, clock, or user configuration mutations."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
sys.path.insert(0, str(root / "umgodi-json" / "tests"))
from pit_fixtures import snapshot_bytes, install_history
from umgodi.canonical import format_iso_timestamp, parse_iso_timestamp
from local_pit_root import local_pit_root, seed_local_pit

tools = {
    "pits": ["dotnet", root / "PitSeeder/pits/bin" / ("Debug" if "--debug-build" in sys.argv else "Release") / "net11.0/pits.dll"],
    "umgodi": [Path(sys.executable).parent / "umgodi"],
    "jpit": [Path(sys.executable).parent / "jpit"],
    "cava": ["node", root / "cava-json/dist/cli.js"],
}
assert (root / "lastro/tests/golden.json").read_bytes() == (root / "RaiImage/RaiImage.Tests/cr102.json").read_bytes()
assert (root / "cava-json/tests/identity.json").read_bytes() == (root / "JsonPit/JsonPit.Tests/cr101-identity.json").read_bytes()


assert len({(root / d / "cr124.json").read_bytes() for d in
            ("JsonPit/JsonPit.Tests", "umgodi-json/tests", "cava-json/tests")}) == 1


def invoke(tool, verb, *args, activate=False, fail=False):
    env = os.environ.copy()
    env.pop("RAIKEEP_ENABLE_REVOCATIONS", None)
    if activate:
        env["RAIKEEP_ENABLE_REVOCATIONS"] = "1"
    machine = verb not in ("seed", "delete-property")
    result = subprocess.run([*tools[tool], verb, "Driver", *args, "-n", "-r", base + os.sep, *(["--json"] if machine else [])],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == int(fail), (tool, verb, result.stderr[:500], result.stdout[:200])
    if not fail and machine:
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
        seed_local_pit(directory)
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

# CR124: real writes by every engine, inspected through all four CLI names.
# Use a new directory per writer so no prior history can mask a missing change.
for writer in ("pits", "jpit", "cava"):
    with local_pit_root(prefix="cr124-delete-") as base:
        source = Path(base) / "source.json"
        source.write_text(json.dumps({"Id": "A", "School": "CMS", "SchoolName": "Old",
                                      "Who": {"A": ["p1"], "B": ["p2"]}}))
        invoke(writer, "seed", "--source", source)
        for step, path in enumerate((None, "SchoolName", "Who.A")):
            if path:
                invoke(writer, "delete-property", "A", path)
            row = compare("get", "A")
            assert row["School"] == "CMS" and row["Who"]["B"] == ["p2"]
            assert ("SchoolName" in row) == (step == 0)
            assert ("A" in row["Who"]) == (step < 2)
            history = compare("history", "A", "--revisions")["Revisions"]
            assert len(history) == step + 1
            if path:
                fragment = history[0]["Fragment"]
                sparse = {k: v for k, v in fragment.items() if k not in ("Id", "Modified", "Deleted")}
                assert sparse == ({"SchoolName": None} if step == 1 else {"Who": {"A": None}})
        print(f"{writer}: four readers agree on both deletions and all revisions", flush=True)

# Historical tombstones must pass through both CR100 input formats.
for single in (True, False):
    with local_pit_root(prefix="cr124-replay-") as base:
        directory = Path(base) / "Driver"
        directory.mkdir()
        first = dict(Id="A", Modified="2026-01-01T00:00:01.0000000Z", Deleted=False, Who={"A": 1, "B": 2})
        last = dict(Id="A", Modified="2026-01-01T00:00:02.0000000Z", Deleted=False, Who={"A": None})
        seed_local_pit(directory, [first] if single else [])
        payload = json.dumps([[last]] if single else [first, last], separators=(",", ":")).encode()
        digest = hashlib.sha256(payload).hexdigest()
        change = directory / f"639028224020000000_Peer-cava-1_{digest[:4] if single else digest}.json"
        change.write_bytes(payload)
        assert compare("get", "A")["Who"] == {"B": 2}
        assert compare("get", "A", "--at", first["Modified"])["Who"] == first["Who"]
        key = next(r["RevisionId"] for r in compare("history", "A", "--revisions")["Revisions"]
                   if r["Fragment"]["Who"] == last["Who"])
        assert compare("get", "A", "--without", key)["Who"] == first["Who"]
        assert change.read_bytes() == payload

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

# CR127. Use a fresh process on every read. Inspect both sparse revision
# payloads and the actual canonical rows before enabling the CR101 envelope.
for writer in ("pits", "jpit", "cava"):
    with local_pit_root(prefix="cr127-note-") as base:
        source = Path(base) / "note.json"

        def seed_note(**fields):
            source.write_text(json.dumps({"Id": "A", **fields}))
            invoke(writer, "seed", "--source", source)

        seed_note(Votes={"7011": 1})
        row = compare("get", "A")
        assert row["Note"] == "" and row["Deleted"] is False and row["Votes"]["7011"] == 1
        seed_note(Note="original")
        original = compare("get", "A")["Modified"]
        seed_note(School="PLHS")
        assert compare("get", "A")["Note"] == "original"
        source.write_text('{"Id":"A","Note":null,"School":"bad"}')
        invoke(writer, "seed", "--source", source, fail=True)
        for core in ("Id", "Modified", "Deleted"):
            invoke(writer, "delete-property", "A", core, fail=True)
        invoke(writer, "delete-property", "A", "Note")
        cleared = compare("get", "A")
        assert cleared["Note"] == "" and cleared["School"] == "PLHS"
        assert compare("get", "A", "--at", original)["Note"] == "original"
        history = compare("history", "A", "--revisions")["Revisions"]
        assert len(history) == 4
        rows = json.loads(snapshot_bytes(Path(base) / "Driver"))
        assert isinstance(rows, list) and len(rows) == 1
        for raw, entry in zip(rows[0], history, strict=True):
            raw["Modified"] = format_iso_timestamp(parse_iso_timestamp(raw["Modified"]))
            assert raw == entry["Fragment"], (raw, entry)
        for frag, fields in zip(rows[0], [{"Note": ""}, {"School": "PLHS"}, {"Note": "original"}, {"Votes": {"7011": 1}}]):
            assert set(frag) == {"Id", "Modified", "Deleted", *fields}
            assert all(frag[k] == v for k, v in fields.items())
        key = history[0]["RevisionId"]
        invoke(writer, "revoke", "A", key, "--reason", "Review", activate=True)
        assert compare("get", "A")["Note"] == "original"
        invoke(writer, "reinstate", "A", key, "--reason", "Confirmed")
        assert compare("get", "A")["Note"] == ""
        seed_note(Note="new")
        seed_note(Note="")
        assert compare("get", "A")["Note"] == ""
        again = compare("history", "A", "--revisions")["Revisions"]
        assert [r["Fragment"]["Note"] for r in again[:2]] == ["", "new"]
        assert again[2:] == history
        print(f"{writer}: four readers verified CR127 sparse wire, time travel and decisions", flush=True)

with local_pit_root(prefix="cr127-legacy-") as base:
    directory = Path(base) / "Driver"
    directory.mkdir()
    legacy = [dict(Id="A", Modified=f"2026-01-01T00:00:0{i}.0000000Z", Deleted=False, Note=value)
              for i, value in [(2, None), (1, "before")]]
    canonical = install_history(directory, [legacy])
    before = canonical.read_bytes()
    assert compare("get", "A")["Note"] == ""
    history = compare("history", "A", "--revisions")["Revisions"]
    assert [r["Fragment"] for r in history] == legacy
    key = history[0]["RevisionId"]
    assert compare("get", "A", "--without", key)["Note"] == "before"
    assert canonical.read_bytes() == before
    invoke("pits", "revoke", "A", key, "--reason", "Review", activate=True)
    assert compare("get", "A")["Note"] == "before"
    invoke("jpit", "reinstate", "A", key, "--reason", "Confirmed")
    assert compare("get", "A")["Note"] == ""
    assert compare("history", "A", "--revisions")["Revisions"] == history
    print("Legacy Note tombstone retains its original fragment and revision identity")
