"""One request executed locally or over SSH. Uses the controller-supplied Inqaba JSON5 parser."""
import hashlib
import json
from pathlib import Path
import os
import re
import time


def configured_clouds():
	return loads_json5((Path.home() / ".config/RAIkeep.json5").read_text(encoding="utf-8")).get("Cloud", {})


def run(req):
	provider = req["provider"]
	if provider not in ("Dropbox", "ICloudDrive", "GoogleDrive", "OneDrive"):
		raise ValueError("Unknown provider")
	mapping = configured_clouds()
	raw = next((v for k, v in mapping.items() if k.casefold() == provider.casefold()), None)
	if not isinstance(raw, str) or not raw:
		raise ValueError(f"{provider} is absent from this host's Cloud mapping")
	root = Path(raw).expanduser()
	if not root.is_absolute() or not root.is_dir():
		raise ValueError(f"Configured root unavailable: {root}")
	if req["op"] == "probe":
		return str(root)
	name = req["directory"]
	if not re.fullmatch(r"RAIkeep-measure-[a-f0-9]{32}", name):
		raise ValueError("Invalid run directory")
	directory = root / name
	if directory.is_symlink():
		raise ValueError("Probe directory is a symlink")
	if req["op"] == "create":
		directory.mkdir()
		return
	if req["op"] == "cleanup":
		# Only the creator calls cleanup. Leave unexpected entries for inspection.
		for entry in directory.iterdir():
			if not re.fullmatch(r"(Master\.flag|Snapshot\.pit|change-[0-9]+\.json)", entry.name):
				raise ValueError("Unexpected file in probe directory: " + entry.name)
		for entry in directory.iterdir():
			entry.unlink()
		directory.rmdir()
		return
	files = req["files"]
	for filename in files:
		if not re.fullmatch(r"(Master\.flag|Snapshot\.pit|change-[0-9]+\.json)", filename):
			raise ValueError("Invalid sample name")
		if (directory / filename).is_symlink():
			raise ValueError("Sample is a symlink")
	if req["op"] == "write":
		digests = {}
		start = time.monotonic()
		for filename, size in files.items():
			data = os.urandom(size)
			with (directory / filename).open("wb") as out:
				out.write(data)
				out.flush()
				os.fsync(out.fileno())
			digests[filename] = hashlib.sha256(data).hexdigest()
		return {"digests": digests, "write_s": time.monotonic() - start}
	if req["op"] != "wait":
		raise ValueError("Unknown operation")
	pending = dict(files)
	end = time.monotonic() + req["timeout"]
	while pending:
		for filename, expected in list(pending.items()):
			try:
				digest = hashlib.sha256((directory / filename).read_bytes()).hexdigest()
			except FileNotFoundError:
				continue
			if digest == expected:
				del pending[filename]
		if not pending:
			return
		if time.monotonic() >= end:
			raise TimeoutError("Content missing or stale: " + ", ".join(pending))
		time.sleep(req["poll"])


def respond(req):
	try:
		print(json.dumps({"value": run(req)}))
	except Exception as error:
		print(json.dumps({"error": str(error)}))
