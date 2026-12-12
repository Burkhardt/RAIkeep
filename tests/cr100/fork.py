"""CR100 opt-in, two-host proof. Run on the named test hosts with isolated CLI builds.
For each direction run fork on the writer, recover on its peer, then verify on both.
Supply a unique run token and the writer's evidence JSON to subsequent steps.
Never edit roles, timing, tickets or receipt ages.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time


def command(*args, data=None):
    result = subprocess.run(args, input=data, text=True, capture_output=True, timeout=90)
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return result.stdout.strip()


def normalize(item):
    ts = item["Modified"].replace("+00:00", "Z")
    assert ts.endswith("Z")
    base, _, frac = ts[:-1].partition(".")
    item["Modified"] = base + "." + frac.ljust(7, "0") + "Z"


def histories(path):
    rows = json.loads(path.read_text())
    result = {}
    for group in rows:
        for item in group:
            normalize(item)
            result.setdefault(item["Id"], []).append(item)
    return result


def digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["fork", "recover", "verify"])
    parser.add_argument("token")
    parser.add_argument("writer", choices=["pits", "jpit"])
    parser.add_argument("binaries", type=Path)
    parser.add_argument("--expected")
    args = parser.parse_args()
    assert re.fullmatch(r"[a-zA-Z0-9-]{8,60}", args.token)
    assert command("amafu", "list", "test-data") == "DropboxData"
    cloud = Path(command("amafu", "list", "cloud", "test-data")).resolve(strict=True)
    root = cloud / f"CR100-{args.token}-{args.writer}"
    directory = root / "RegressionPit"
    pit = directory / "RegressionPit.pit"
    assert directory.resolve() == directory and directory.is_relative_to(cloud)
    peer = "jpit" if args.writer == "pits" else "pits"
    for cli in (args.writer, peer):
        assert "4.7.7" in command(args.binaries / cli, "--version")

    def run(cli, verb, *options, data=None):
        start = time.monotonic()
        command(args.binaries / cli, verb, "RegressionPit", "-r", str(root), "-n", *options, data=data)
        return round(time.monotonic() - start, 3)

    def changes():
        return sorted(directory.glob("*.json"))

    def receipts():
        return {p.name: p.read_text().strip() for p in directory.glob("*.receipt")}

    def measure():
        files = changes() + list(directory.glob("*.receipt"))
        return dict(changes=len(changes()), receipts=len(receipts()), bytes=sum(p.stat().st_size for p in files))

    def baseline(i):
        return dict(Id=f"seed-{i:04d}", Kind="Object", Name=f"Baseline regression record {i}", Payload="x"*320)

    lost = "Themba-pits-1"
    instant = "2026-12-11T22:55:12.4557769Z"
    if args.phase == "fork":
        root.mkdir()
        directory.mkdir()
        # The losing writer exits before an ordinary competing snapshot arrives.
        first = run(args.writer, "seed", "--source", "-", data=json.dumps([dict(Id=lost, Value=1)]))
        original = histories(pit)[lost]
        assert len(changes()) == len(receipts()) == 1
        single = measure()
        # The immediate follow-up is inside the returned machine's cooldown.
        bulk = run(args.writer, "seed", "--source", "-",
                   data=json.dumps([baseline(i) for i in range(1, 1201)]))
        assert len(changes()) == 6 and len(receipts()) == 1
        assert list(histories(pit)) == [lost]
        expected = {lost: original}
        for file in changes():
            content = file.read_bytes()
            sha = file.stem.split("_")[-1]
            assert hashlib.sha256(content).hexdigest().startswith(sha)
            if len(sha) == 64:
                batch = json.loads(content)
                assert len(content) <= 256 * 1024 and 1 <= len(batch) <= 256
                for row in batch:
                    assert row["Id"] not in expected
                    normalize(row)
                    expected[row["Id"]] = [row]
        assert len(expected) == 1201
        for i in range(1, 1201):
            assert baseline(i).items() <= expected[f"seed-{i:04d}"][0].items()
        winner = {}
        for i in range(2, 53):
            key = f"Later-{i}"
            winner[key] = [dict(Id=key, Modified=instant, Deleted=False, Value=i)]
        # Exercise sparse updates, a property tombstone and an entity tombstone.
        winner["Later-2"].insert(0, dict(Id="Later-2", Modified="2026-12-11T22:55:13.4557769Z",
                                         Deleted=False, Value=None))
        winner["Later-3"].insert(0, dict(Id="Later-3", Modified="2026-12-11T22:55:14.4557769Z", Deleted=True))
        pit.write_text(json.dumps(list(winner.values())))
        assert lost not in histories(pit)
        expected.update(winner)
        print(json.dumps(dict(expected=digest(expected), lost=original[0]["Modified"],
                              single_s=first, single=single, bulk_s=bulk, total=measure(), receipts=receipts())))
        return

    assert args.expected
    if args.phase == "recover":
        assert len(changes()) == 6 and len(receipts()) == 1 and len(histories(pit)) == 51
        before = receipts()
        duration = run(peer, "maintain", "--apply", "--json")
        assert len(receipts()) == 6 and before.items() <= receipts().items()
        assert digest(histories(pit)) == args.expected
        accounted = receipts()
        print(json.dumps(dict(recovery_s=duration, **measure(), timestamps=accounted)), flush=True)
        # No test clock or shortened cleanup window.
        expiry = max(dt.datetime.fromisoformat(ts).timestamp() for ts in accounted.values()) + 605
        time.sleep(17)
        run(peer, "maintain", "--apply", "--json")
        assert receipts() == accounted and digest(histories(pit)) == args.expected
        print("Idempotent replay verified", flush=True)
        time.sleep(max(0, expiry-time.time()))
        duration = run(peer, "maintain", "--apply", "--json")
        print(json.dumps(dict(cleanup_s=duration, **measure())), flush=True)
        assert duration < 30

    assert not changes() and not receipts()
    rows = histories(pit)
    assert len(rows) == 1252 and digest(rows) == args.expected
    files = set(root.rglob("*"))
    run(peer, "export", "--json")
    run(args.writer, "export", "--json")
    assert set(root.rglob("*")) == files
    print(json.dumps(dict(canonical=digest(rows), lost=rows[lost][0]["Modified"],
                          baseline=1200, recovered=52, new_files=0, **measure())))


if __name__ == "__main__":
    main()
