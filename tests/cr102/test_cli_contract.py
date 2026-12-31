"""Run the PitSeeder CLI contract against each checked-out engine, on local data only."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from local_pit_root import local_pit_root, seed_local_pit

TOOLS = {
    "pits": ["dotnet", ROOT / "PitSeeder/pits/bin/Debug/net11.0/pits.dll"],
    "cava": ["node", ROOT / "cava-json/dist/cli.js"],
    **{
        name: [Path(sys.executable).parent / (name + (".exe" if os.name == "nt" else ""))]
        for name in ("jpit", "umgodi")
    },
}
NAMES = ("Person", "Object", "Place", "Activity")
AT = "2020-01-01T02:00:00+02:00"


def snapshot(folder):
    return {
        p.relative_to(folder): hashlib.sha256(p.read_bytes()).digest()
        for p in folder.rglob("*")
        if p.is_file()
    }


@pytest.fixture
def local_root():
    with local_pit_root("cr102-cli-") as directory:
        yield Path(directory)


@pytest.fixture(params=TOOLS)
def cli(request, local_root):
    """Real console entry points, separate temp roots and fixed UTC history per test."""
    name = request.param
    root = local_root / "data"
    for pit in NAMES:
        directory = root / pit
        directory.mkdir(parents=True)
        history = [
            [
                {
                    "Id": "A",
                    "Name": label,
                    "Address": {"Zip": code},
                    "Deleted": False,
                    "Modified": f"{year}-01-01T00:00:00.0000000Z",
                }
                for year, label, code in [(2021, "Max", "8001"), (2019, "Ana", "4001")]
            ]
        ]
        seed_local_pit(directory, history[0])

    def invoke(*args, reject=False, stdin="", activate=False, root_flag="-r", logo=False):
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(str(ROOT / d) for d in ("umgodi-json", "inqaba"))
        env.pop("RAIKEEP_ENABLE_REVOCATIONS", None)
        if activate:
            env["RAIKEEP_ENABLE_REVOCATIONS"] = "1"
        cmd = [*TOOLS[name], *args, root_flag, str(root) + os.sep]
        if not logo:
            cmd.append("--nologo")
        read = args[0] in ("list", "ls", "get", "grep", "history", "audit", "export") or (
            args[0] == "maintain" and "--apply" not in args
        )
        before = snapshot(root) if read or reject else None
        result = subprocess.run(
            cmd, cwd=local_root, input=stdin, text=True, capture_output=True, env=env, timeout=15
        )
        if before is not None:
            assert snapshot(root) == before, (name, args)
        assert result.returncode in ((1, 2) if reject else (0,)), (cmd, result.stdout, result.stderr)
        assert "\033" not in result.stdout
        if reject:
            assert result.stderr.strip() or result.stdout.strip()
            return
        return json.loads(result.stdout) if "--json" in args else result.stdout

    return invoke


def test_list(cli):
    for alias, flag in (("list", "-la"), ("ls", "--long")):
        result = cli(alias, flag, root_flag="--pitroot")
        assert "local directory" in result and "KB" in result
        assert all(n in result for n in NAMES)
    cli("list", "-c", "invalid-provider-cr102", "--all", reject=True)
    cli("list", "--window", reject=True)


def test_seed(cli, local_root):
    src = local_root / "input"
    src.mkdir()
    for name in NAMES:
        (src / (name + ".json5")).write_text("[{Id:'B',Name:'New'}]")
    cli("seed", "--wwwa", "--source", src, "--patch", reject=True)
    cli("seed", "--wwwa", "--source", src)
    ticket = local_root / "data" / "Person" / "Master.flag"
    state, owner, *_ = ticket.read_text(encoding="utf-8-sig").split("|")
    assert state == "Returned"
    grouped = cli("get", "--wwwa", "--select", "Id", "--json")
    assert grouped == {name: ["A", "B"] for name in NAMES}
    cli(
        "add",
        "Person",
        "-s",
        "-",
        "--id-exists",
        "--debug",
        "--window",
        stdin='{"Id":"B","Name":"Patched"}',
    )
    state, next_owner, *_ = ticket.read_text(encoding="utf-8-sig").split("|")
    assert state == "Returned" and owner != next_owner
    assert "Patched" in (ticket.parent / "Person.pit").read_text(encoding="utf-8-sig")
    cli("seed", "Person", "-s", "-", "-x", stdin='[{"Id":"B","Name":"X"},{"Id":"C"}]', reject=True)
    assert cli("get", "Person", "B", "--select", "Name", "--json") == "Patched"
    cli("seed", "Person", "--json", "-s", "-", stdin='{"Id":"D"}', reject=True)


def test_get(cli):
    assert cli(
        "get",
        "Person",
        "--where",
        "Address.Zip == '8001'",
        "--select",
        "Id,Address.Zip",
        "--json",
        logo=True,
    ) == [{"Id": "A", "Address": {"Zip": "8001"}}]
    assert cli("get", "Person", "A", "--at", AT, "--select", "Name", "--json") == "Ana"
    cli("get", "--wwwa", "--without", "r1-" + "a" * 64, "--json", reject=True)
    cli("get", "Person", "--at", "2020-01-01", "--json", reject=True)
    cli("get", "Person", "--select", "--json", reject=True)
    cli("get", "Person", "--wh", "Name == 'Max'", "--json", reject=True)


def test_grep(cli):
    rows = cli("grep", "^aNa$", "Person", "-e", "-i", "-p", "Name", "--at", AT, "--json")
    assert [(r["_pit"], r["Id"]) for r in rows] == [("Person", "A")]
    assert len(cli("grep", "^8001$", "--regex", "--property", "Address.Zip", "--json")) == 4
    assert "[Person : A]" in cli("grep", "max", "Person", "--ignore-case")
    cli("grep", "Max", "Person", "--jq", ".", reject=True)
    cli("grep", "[", "Person", "-e", reject=True)


def test_export(cli, local_root):
    cli("export", "Person", reject=True)
    cli("export", "Person", "--json", "--out-dir", local_root, reject=True)
    cli("export", "Person", "--wwwa", "--json", reject=True)
    assert cli("export", "Person", "--json", logo=True)[0]["Name"] == "Max"
    out = local_root / "export"
    cli("export", "--wwwa", "--at", AT, "--out-dir", out)
    result = json.loads((out / "wwwa.json").read_text(encoding="utf-8-sig"))
    assert result["_export"]["at"].startswith("2020-01-01T00:00:00")
    assert all(result["data"][n][0]["Name"] == "Ana" for n in NAMES)


def test_history(cli):
    assert len(cli("history", "Person", "A", "--json")) == 2
    revs = cli("history", "Person", "A", "--revisions", "--json")["Revisions"]
    assert len(revs) == 2
    for r in revs:
        key = r["RevisionId"]
        assert key.startswith("r1-") and len(key) == 67
    assert (
        cli(
            "get",
            "Person",
            "--without",
            revs[0]["RevisionId"],
            "--without",
            revs[1]["RevisionId"],
            "--json",
        )
        == []
    )
    cli("history", "Person", "A", "--jq", ".", reject=True)
    cli("history", "Person", "Unknown", "--json", reject=True)


def test_revoke_and_reinstate(cli):
    revs = cli("history", "Person", "A", "--revisions", "--json")["Revisions"]
    key = next(r["RevisionId"] for r in revs if r["Fragment"]["Name"] == "Max")
    cli("revoke", "Person", "A", key, "--reason", "Locked", "--json", reject=True)
    for verb, status, projected in (("revoke", "Revoked", "Ana"), ("reinstate", "Active", "Max")):
        cli(verb, "Person", "A", key, "--json", reject=True)
        cli(verb, "Person", "A", key[:12], "--reason", "Incomplete", "--json", reject=True)
        result = cli(verb, "Person", "A", key, "--reason", "Test", "--json", activate=True, logo=True)
        assert result["Status"] == status and result["RevisionId"] == key
        assert cli("get", "Person", "A", "--select", "Name", "--json") == projected
        assert cli(verb, "Person", "A", key, "--reason", "Repeat", "--json")["Outcome"] == "Unchanged"
    assert len(cli("history", "Person", "A", "--revisions", "--json")["Decisions"]) == 2


def test_independent_set_and_deletion(cli):
    cli("seed", "Person", "--source", "-", stdin='{"Id":"A","Status":"Doing"}')
    cli("del-prop", "Person", "A", "Address.Zip")
    history = cli("history", "Person", "A", "--revisions", "--json")["Revisions"]
    assert len(history) == 4
    for field in ("Status", "Address"):
        key = next(r["RevisionId"] for r in history if r["Fragment"].get(field) in ("Doing", {"Zip": None}))
        for verb in ("revoke", "reinstate"):
            cli(verb, "Person", "A", key, "--reason", "G07", "--json", activate=True)
            row = cli("get", "Person", "A", "--json")
            assert row.get("Status") == (None if verb == "revoke" and field == "Status" else "Doing")
            assert row.get("Address", {}).get("Zip") == ("8001" if verb == "revoke" and field == "Address" else None)


def test_delete_property(cli):
    cli("delete-property", "Person", "A", "Address..Zip", reject=True)
    cli("del-prop", "Person", "A", "Address.Zip")
    row = cli("get", "Person", "A", "--json")
    assert row["Name"] == "Max" and "Zip" not in row.get("Address", {})
    cli("delete-property", "Person", "A", "Name")
    assert "Name" not in cli("get", "Person", "A", "--json")


def test_delete_item(cli):
    cli("delete-item", "Person", "Missing", reject=True)
    cli("del", "Person", "A")
    assert cli("get", "Person", "--json") == []
    assert cli("get", "Person", "A", "--with-deleted", "--json")["Deleted"]
    assert cli("grep", "A", "Person", "-p", "Id", "--with-deleted", "--json")[0]["Deleted"]
    cli("delete-item", "Person", "A", reject=True)


def test_audit(cli, local_root):
    folder = local_root / "data" / "Person" / "Events"
    folder.mkdir()
    for i, level in enumerate(("Information", "Error")):
        event = dict(
            Level=level,
            Machine="RemoteFixture",
            EventId=str(i),
            UtcTime="2020-01-01T00:00:00Z",
            SchemaVersion="1",
            Message="test",
        )
        (folder / f"{i}.event").write_text(json.dumps(event))
    assert len(cli("audit", "Person", "--machine", "all", "--json")) == 2
    assert cli("audit", "Person", "--machine", "local", "--json") == []
    assert [
        r["Level"]
        for r in cli("audit", "--wwwa", "--machine", "remotefixture", "--level", "Warning", "--json")
    ] == ["Error"]
    cli("audit", "Person", "--level", "unknown", reject=True)
    original = {p.name: p.read_bytes() for p in folder.glob("*.event")}
    preview = cli("maintain", "Person", "--archive-events", "--json")
    assert preview["EventFilesEligible"] == 2 and not list(folder.glob("*.zip"))
    report = cli("maintain", "Person", "--archive-events", "--apply", "--json")
    assert report["EventFilesArchived"] == report["EventFilesRemoved"] == 2
    assert not list(folder.glob("*.event"))
    with zipfile.ZipFile(folder / report["EventArchiveName"]) as archive:
        assert {name: archive.read(name) for name in original} == original
        assert json.loads(archive.read("Events.metadata.json"))["EventCount"] == 2
    assert cli("maintain", "Person", "--archive-events", "--apply", "--json")["EventFilesArchived"] == 0
    assert len(cli("audit", "Person", "--json")) == 2


def test_maintain(cli, local_root):
    assert len(cli("maintain", "--wwwa", "--json")) == 4
    for args in (
        ["--older-than", "01:00:00"],
        ["--prune-process-flags"],
        ["--repair-legacy-extensions"],
        ["--apply", "--prune-process-flags", "--older-than", "00:00:00"],
    ):
        cli("maintain", "Person", *args, "--json", reject=True)
    flag = local_root / "data" / "Person" / "Host-Cli-123.flag"
    flag.write_text("Host:Cli:123|2020-01-01T00:00:00.0000000Z")
    assert cli("maintain", "Person", "--archive-events", "--json")["ProcessFlagsExpired"] == 1
    report = cli(
        "maintain",
        "Person",
        "--prune-process-flags",
        "--older-than",
        "01:00:00",
        "--repair-legacy-extensions",
        "--apply",
        "--json",
    )
    assert report["ProcessFlagsPruned"] == 1 and not flag.exists()


def test_command_version(cli):
    assert cli("get", "--version").strip() == cli("-v").strip()


def test_quartet_example_is_executable_source():
    note = (ROOT / "doc/CR102_Quartet_Seed_and_Strict_Patch.md").read_text(encoding="utf-8")
    assert note.split("```python\n", 1)[1].split("```", 1)[0] == Path(__file__).with_name(
        "test_quartet_patch.py"
    ).read_text(encoding="utf-8")


def test_held_ticket_prevents_local_canonical_write(cli, local_root):
    person = local_root / "data" / "Person"
    canonical = person / "Person.pit"
    original = canonical.read_bytes()
    # Use the real writer's timestamp and identity to reserve a fresh ticket.
    cli("seed", "Object", "-s", "-", stdin='{"Id":"other"}')
    _, owner, claimed, *_ = (
        (person.parent / "Object" / "Master.flag").read_text(encoding="utf-8-sig").split("|")
    )
    held = f"Held|{owner}|{claimed}||"
    ticket = person / "Master.flag"
    ticket.write_text(held)
    cli("seed", "Person", "-s", "-", stdin='{"Id":"B","Name":"Pending"}')
    assert canonical.read_bytes() == original and ticket.read_text() == held
    assert any("Pending" in p.read_text(encoding="utf-8-sig") for p in person.glob("*.json"))


def test_ticket_only_and_in_place_write(cli, local_root):
    folder = local_root / "data" / "Person"
    obsolete = folder / ".cava-claim"
    obsolete.write_text("ignored")
    ticket = folder / "Master.flag"
    ticket.write_text(
        "Returned|Peer-app-1|2020-01-01T00:00:00.0000000Z|2020-01-01T00:00:01.0000000Z|Peer"
    )
    canonical = folder / "Person.pit"
    before = [p.stat() for p in (ticket, canonical)]
    cli("seed", "Person", "-s", "-", stdin='{"Id":"B","Name":"TicketOnly"}')
    assert ticket.read_text(encoding="utf-8-sig").startswith("Returned|")
    assert "TicketOnly" in canonical.read_text(encoding="utf-8-sig")
    assert obsolete.read_text() == "ignored"
    for p, old in zip((ticket, canonical), before):
        assert os.path.samestat(old, p.stat())


def test_competing_local_writers_replay_across_engines(local_root):
    """Start all three writers together, then verify the merged view on every CLI."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    root = local_root / "tenant"
    pit = root / "Person"
    pit.mkdir(parents=True)
    seed_local_pit(pit)
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(str(ROOT / d) for d in ("umgodi-json", "inqaba"))

    def run(tool, *args, payload=""):
        cmd = [*TOOLS[tool], *args, "-r", str(root) + os.sep, "-n"]
        result = subprocess.run(
            cmd, cwd=local_root, env=env, input=payload, capture_output=True, text=True, timeout=15
        )
        assert result.returncode == 0, (tool, result.stdout, result.stderr)
        return result.stdout

    writers = ("pits", "jpit", "cava")
    start = Barrier(len(writers))

    def write(tool):
        start.wait(timeout=5)
        run(tool, "seed", "Person", "-s", "-", payload=json.dumps({"Id": tool}))

    with ThreadPoolExecutor(max_workers=len(writers)) as pool:
        list(pool.map(write, writers))
    for tool in TOOLS:
        assert sorted(json.loads(run(tool, "get", "Person", "--select", "Id", "--json"))) == sorted(
            writers
        )
    assert not (pit / ".cava-claim").exists()
