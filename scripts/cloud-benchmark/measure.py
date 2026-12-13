"""Measure content arrival on the four Nkosikazi fleet routes."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import socket
import subprocess
import sys
import time
import uuid
from tempfile import NamedTemporaryFile

from inqaba import InqConfig
from inqaba.json5 import loads_json5

PARSER = Path(__file__).resolve().parents[2] / "inqaba/inqaba/json5.py"
WORKER = PARSER.read_text() + "\n" + Path(__file__).with_name("worker.py").read_text()
HUB = "Nkosikazi"
PEERS = ("Mzansi", "Themba")
DRIVES = ("OneDrive", "Dropbox", "GoogleDrive", "ICloudDrive")
ROUTES = [(a, b) for peer in PEERS for a, b in ((HUB, peer), (peer, HUB))]


def request(host, target, op, provider, **params):
	payload = json.dumps(dict(op=op, provider=provider, **params))
	command = [sys.executable, "-"]
	if host != HUB:
		command = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", "--", target, "python3 -"]
	# Feed source and data on stdin so SSH and WSL never reinterpret multiline Python.
	source = WORKER + "\nrespond(json.loads(" + repr(payload) + "))\n"
	result = subprocess.run(command, input=source, text=True, capture_output=True,
		timeout=params.get("timeout", 0) + 30)
	if result.returncode:
		raise RuntimeError(result.stderr.strip() or f"{host} exited {result.returncode}")
	answer = json.loads(result.stdout)
	if "error" in answer:
		raise RuntimeError(answer["error"])
	return answer["value"]


def scenarios(round_no, args):
	# Stable flag and pit names exercise in-place updates; deltas always have fresh names.
	yield "flag", {"Master.flag": 160}
	yield "delta", {f"change-{round_no * (args.burst + 1)}.json": 1024}
	yield "pit", {"Snapshot.pit": args.pit_kib * 1024}
	yield "pit-large", {"Snapshot.pit": args.large_pit_kib * 1024}
	yield "burst", {f"change-{round_no * (args.burst + 1) + i + 1}.json": 1024 for i in range(args.burst)}


def measure(provider, writer, reader, targets, args, row):
	directory = "RAIkeep-measure-" + uuid.uuid4().hex
	row["directory"] = directory
	request(writer, targets[writer], "create", provider, directory=directory)
	try:
		for n in range(args.rounds):
			for kind, files in scenarios(n, args):
				row["stage"] = f"round {n + 1} {kind}"
				print(f"{provider} {writer} -> {reader} {row['stage']}", file=sys.stderr, flush=True)
				start = time.monotonic()
				payload = request(writer, targets[writer], "write", provider, directory=directory, files=files)
				request(reader, targets[reader], "wait", provider, directory=directory,
					files=payload["digests"], timeout=args.timeout, poll=args.poll)
				row["samples"].append(dict(kind=kind, round=n+1, bytes=sum(files.values()),
					seconds=time.monotonic()-start, write_s=payload["write_s"]))
	finally:
		request(writer, targets[writer], "cleanup", provider, directory=directory)


def proposal(rows, rounds):
	if rounds < 3 or len(rows) != len(ROUTES) or any(r["status"] != "ok" for r in rows):
		return None
	samples = [s for r in rows for s in r["samples"]]
	flag = math.ceil(max(s["seconds"] for s in samples if s["kind"] == "flag"))
	pit = math.ceil(max(s["seconds"] for s in samples if s["kind"] != "flag"))
	buffer = max(5, math.ceil(max(flag, pit) * 0.25))
	write = max(5, math.ceil(max(s["write_s"] for s in samples)))
	return dict(TicketDurationSeconds=flag + pit + buffer + write + 1,
		SyncPitDurationSeconds=pit, SyncFlagDurationSeconds=flag, BufferSeconds=buffer)


def report(data):
	print("| Cloud | " + " | ".join(f"{a} → {b}" for a,b in ROUTES) + " |")
	print("| --- " * 5 + "|")
	ranking = {}
	for drive in data["providers"]:
		rows = [r for r in data["routes"] if r["provider"] == drive]
		cells = []
		for writer, reader in ROUTES:
			row = next((r for r in rows if (r["writer"], r["reader"]) == (writer, reader)), None)
			if row is None:
				cells.append("pending")
			elif row["status"] != "ok":
				cells.append(row["status"])
			else:
				cells.append(" / ".join(f"{max(s['seconds'] for s in row['samples'] if s['kind']==k):.1f}"
					for k in ("flag", "delta", "pit", "pit-large", "burst")))
		print("| " + " | ".join([drive, *cells]) + " |")
		settings = proposal(rows, data["rounds"])
		if settings:
			ranking[drive] = settings
	if data.get("inventory"):
		for peer, reason in data["discovery_errors"].items():
			print(f"- {peer}: {reason}")
		return
	print("\nCells show worst observed seconds for flag / delta / pit / large pit / change burst.")
	for r in data["routes"]:
		if r["status"] != "ok":
			print(f"- {r['provider']} {r['writer']} → {r['reader']}: {r.get('stage','discovery')} — {r['reason']}")
	for drive, settings in ranking.items():
		print(f"- {drive} candidate: {json.dumps(settings)}")
	if ranking:
		score = lambda drive: ranking[drive]["SyncPitDurationSeconds"] + ranking[drive]["SyncFlagDurationSeconds"]
		best = min(ranking, key=score)
		print(f"Multi-host test drive candidate: {best}. Combined worst windows: {score(best)} s across the four measured routes.")
		live = data["test_cloud"]
		if live in ranking and score(best) < score(live):
			print(f"For multi-host tests consider a {best} pilot in place of TestCloud {live}; confirm the advantage in a second independent run.")
	if not ranking:
		print("Timing proposals require at least three complete rounds on every requested route.")


def snapshot(path, data):
	"""Preserve the last completed route if the next route is interrupted."""
	with NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
		json.dump(data, tmp, indent=2)
	Path(tmp.name).replace(path)


def positive(value):
	number = int(value)
	if number < 1:
		raise argparse.ArgumentTypeError("must be positive")
	return number


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--rounds", type=positive, default=3)
	parser.add_argument("--timeout", type=positive, default=180, help="reader polling budget per scenario in seconds")
	parser.add_argument("--poll", type=positive, default=2)
	parser.add_argument("--pit-kib", type=positive, default=256)
	parser.add_argument("--large-pit-kib", type=positive, default=4096)
	parser.add_argument("--burst", type=positive, default=16)
	parser.add_argument("--provider", choices=DRIVES, action="append")
	destination = parser.add_mutually_exclusive_group(required=True)
	destination.add_argument("--output", type=Path, help="new local JSON report")
	destination.add_argument("--report", type=Path, help="render a saved JSON report without contacting the fleet")
	parser.add_argument("--inventory", action="store_true", help="resolve drives without writing samples")
	args = parser.parse_args()
	if args.report:
		report(json.loads(args.report.read_text()))
		return
	if socket.gethostname().split(".")[0].casefold() != HUB.casefold():
		parser.error(f"run on {HUB}")
	config = loads_json5((Path.home()/".config/RAIkeep.json5").read_text())
	roles = InqConfig(config)
	targets = {o["Name"]: o["SshTarget"] for o in config["Observers"] if o.get("Name") in PEERS}
	targets[HUB] = None
	data = dict(started_utc=datetime.now(timezone.utc).isoformat(), inventory=args.inventory, discovery_errors={}, rounds=args.rounds, providers=list(dict.fromkeys(args.provider or DRIVES)), routes=[],
		test_cloud=roles.test_data_cloud, live_cloud=roles.live_data_cloud, timeout=args.timeout,
		poll=args.poll, pit_kib=args.pit_kib, large_pit_kib=args.large_pit_kib, burst=args.burst)
	with args.output.open("x") as output:
		json.dump(data, output)
	for provider in data["providers"]:
		errors = {}
		for host in (HUB, *PEERS):
			try:
				request(host, targets[host], "probe", provider)
			except (KeyError, OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
				errors[host] = str(exc)
				data["discovery_errors"][f"{host}/{provider}"] = str(exc)
		for writer, reader in ROUTES:
			row = dict(provider=provider, writer=writer, reader=reader, samples=[])
			data["routes"].append(row)
			reasons = [f"{h}: {errors[h]}" for h in (writer,reader) if h in errors]
			if reasons or args.inventory:
				row.update(status="unavailable" if reasons else "available", reason="; ".join(reasons) or "inventory only")
				snapshot(args.output, data)
				continue
			try:
				measure(provider, writer, reader, targets, args, row)
				row["status"] = "ok"
			except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
				row.update(status="failed", reason=str(exc))
			snapshot(args.output, data)
	report(data)


if __name__ == "__main__":
	main()
