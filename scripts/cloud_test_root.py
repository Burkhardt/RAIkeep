"""Resolve the configured data-test drive without replacing configuration."""
import os
from pathlib import Path
import runpy
import subprocess
import sys


def test_environment() -> dict[str, str]:
	env = os.environ.copy()
	if sys.platform == "darwin":
		env["RAIKEEP_TEST_ENGENHO_TIMING"] = "1"
	return env


class CloudUnavailable(Exception):
	pass


def data_test_root(project_root: Path) -> tuple[Path, dict]:
	config = Path.home() / ".config" / "RAIkeep.json5"
	overrides = (os.environ.get(name) for name in ("JSONPIT_CONFIG", "RAIKEEP_CONFIG"))
	if not config.is_file() or any(value and Path(value).expanduser().resolve() != config.resolve() for value in overrides):
		raise CloudUnavailable("the real RAIkeep configuration is unavailable or overridden")
	loads = runpy.run_path(str(project_root / "inqaba/inqaba/json5.py"))["loads_json5"]
	settings = loads(config.read_text(encoding="utf-8"))
	provider = settings.get("TestDataCloud")
	if not isinstance(provider, str) or not provider.strip():
		raise CloudUnavailable("TestDataCloud is unavailable")
	try:
		result = subprocess.run(["amafu", "list", "cloud", provider], capture_output=True, text=True, check=True)
	except (OSError, subprocess.CalledProcessError) as error:
		raise CloudUnavailable(f"cannot resolve {provider} through amafu: {error}") from error
	lines = result.stdout.splitlines()
	if len(lines) != 1 or not Path(lines[0]).is_absolute():
		raise ValueError("amafu did not return one absolute test root")
	root = Path(lines[0]).resolve()
	configured = settings.get("Cloud", {}).get(provider)
	if not isinstance(configured, str) or not configured:
		raise CloudUnavailable(f"Cloud.{provider} is not configured")
	if Path(configured).expanduser().resolve() != root:
		raise ValueError("amafu test root differs from the provider root in the real configuration")
	if not root.is_dir():
		raise CloudUnavailable("the configured TestDataCloud root is unavailable")
	return root, settings
