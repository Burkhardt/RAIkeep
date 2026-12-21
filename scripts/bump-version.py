#!/usr/bin/env python3
"""
Convenience entry point for version bumping across the RAIkeep platform.
Delegates directly to validate-release.py --bump <version>.
"""

import subprocess
import sys
from pathlib import Path


def main():
	if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help", "help"}:
		print("Usage: python3 scripts/bump-version.py <new_version> [--versions-only] [--no-validate]")
		sys.exit(0 if len(sys.argv) >= 2 and sys.argv[1] in {"-h", "--help", "help"} else 1)

	version = sys.argv[1].lstrip("v")
	script = Path(__file__).resolve().parent / "validate-release.py"
	options = sys.argv[2:]
	allowed_options = {"--versions-only", "--no-validate"}
	if any(opt not in allowed_options for opt in options):
		raise SystemExit("Expected <version> [--versions-only] [--no-validate]")
	res = subprocess.run([sys.executable, str(script), "--bump", version, *options])
	sys.exit(res.returncode)


if __name__ == "__main__":
	main()
