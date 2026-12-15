"""Run writer, peer recovery and bilateral verification with isolated CR101 builds."""
import datetime
import json
import re
import subprocess
import sys
import time
from pathlib import Path


def output(*cmd):
    return subprocess.check_output(cmd, text=True, timeout=90).strip()


phase, token, writer, binaries = sys.argv[1:]
assert re.fullmatch("[a-zA-Z0-9-]{8,50}", token)
assert writer in ("pits", "jpit")
assert output("amafu", "list", "test-data") == "DropboxData"
cloud = Path(output("amafu", "list", "cloud", "test-data")).resolve(strict=True)
root = cloud / f"CR101-{token}-{writer}"
folder = root / "Driver"
assert folder == folder.resolve()
canonical = folder / "Driver.pit"
peer = "jpit" if writer == "pits" else "pits"


def run(cli, verb, *args):
    return json.loads(output(Path(binaries) / cli, verb, "Driver", "-n", "-r", root, "--json", *args))


def receipts():
    return {p.name: p.read_text().strip() for p in folder.glob("*.receipt")}


def count():
    return len(list(folder.glob("*.json")))


def decisions():
    return {r["Id"]: r["$JsonPitDecision"]["DecisionId"]
            for group in json.loads(canonical.read_text())["Histories"] for r in group if "$JsonPitDecision" in r}


def verify(expected):
    assert decisions() == expected and set(expected) == {"A", "B"}
    for cli in (writer, peer):
        assert run(cli, "get") == []
        for key in expected:
            history = run(cli, "history", key, "--revisions")
            assert len(history["Decisions"]) == 1 and history["Revisions"][0]["Status"] == "Revoked"


if phase in ("fork", "failure"):
    root.mkdir()
    folder.mkdir()
    original = json.dumps(dict(Format="JsonPit/4.8", Histories=[
        [dict(Id=k, Modified="2026-01-01T00:00:00Z", Deleted=False, Value=1)] for k in "AB"]))
    canonical.write_text(original)
    if phase == "failure":
        # Restrict only this subprocess. The ticket fits, its immutable ChangeFile cannot.
        import resource
        import signal

        target = run(writer, "history", "A", "--revisions")["Revisions"][0]["RevisionId"]
        with subprocess.Popen([Path(binaries) / writer, "revoke", "Driver", "A", target,
                               "-n", "-r", root, "--json", "--reason", "x" * 16000],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                              preexec_fn=lambda: signal.signal(signal.SIGXFSZ, signal.SIG_IGN)) as proc:
            deadline = time.monotonic() + 20
            while not (folder / "Master.flag").exists():
                assert time.monotonic() < deadline and proc.poll() is None
                time.sleep(.05)
            resource.prlimit(proc.pid, resource.RLIMIT_FSIZE, (8192, 8192))
            stdout, stderr = proc.communicate(timeout=90)
            print("Publication failure", proc.returncode, stderr[:400], flush=True)
            assert proc.returncode and "Outcome" not in stdout
            assert "could not make 1 accepted fragment" in stderr or "verification failed" in stderr or "File too large" in stderr or proc.returncode == -signal.SIGXFSZ
        assert canonical.read_text() == original and not receipts()
        assert len(run(peer, "get")) == 2
        print("No false acknowledgement or visible decision", flush=True)
        sys.exit()
    for key, outcome in zip("AB", ["Wrote", "PublishedAsChanges"]):
        target = run(writer, "history", key, "--revisions")["Revisions"][0]["RevisionId"]
        result = run(writer, "revoke", key, target, "--reason", "Track limits")
        print(result, flush=True)
        assert result["Outcome"] == outcome
    assert count() == 2 and len(receipts()) == 1 and set(decisions()) == {"A"}
    canonical.write_text(original)
    print("Fork injected after writer exit", receipts(), flush=True)
elif phase == "recover":
    assert count() == 2 and len(receipts()) == 1 and not decisions()
    before = receipts()
    run(peer, "maintain", "--apply")
    stamps = receipts()
    assert len(stamps) == 2 and before.items() <= stamps.items()
    expected = decisions()
    verify(expected)
    print("Recovery verified", expected, stamps, flush=True)
    deadline = max(datetime.datetime.fromisoformat(s).timestamp() for s in stamps.values()) + 605
    time.sleep(18)
    run(peer, "maintain", "--apply")
    assert receipts() == stamps and decisions() == expected
    print("Replay preserved receipts", flush=True)
    time.sleep(max(0, deadline - time.time()))
    start = time.monotonic()
    run(peer, "maintain", "--apply")
    elapsed = time.monotonic() - start
    assert elapsed < 30 and not count() and not receipts()
    verify(expected)
    print("Clean", elapsed, flush=True)
elif phase == "verify":
    assert not count() and not receipts()
    verify(decisions())
    print("Verified canonical", decisions())
else:
    raise ValueError(phase)
