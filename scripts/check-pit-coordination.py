"""Prove each candidate CLI enforces RAI026, then scan the three storage providers."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "cs": (
        ["dotnet", "RaiGuard/rail/bin/Debug/net10.0/rail.dll", "check", "--rule", "RAI026", "--json"],
        "JsonPit",
        [
            'class Pit { void Save() { using var gate = new System.Threading.Mutex(false, "JsonPitClaim-" + hash); } }',
            'class Pit { void Save() { System.IO.File.Replace(tmp, "Person.pit", null); } }',
        ],
    ),
    "py": (
        [sys.executable, "-m", "vikela", "--json"],
        "umgodi-json/umgodi",
        [
            'gate = self.pit_dir / ".cava-claim"\nstream = gate.open("xb")',
            "os.replace(tmp, self.canonical_file)",
        ],
    ),
    "ts": (
        ["node", "bitola/dist/cli.js", "check", "--json"],
        "cava-json/src",
        [
            'const gate = new RaiFile(this.dir, ".cava-claim"); gate.writeNewDurable(owner);',
            'return new RaiFile(folder.mkdir(), key + ".cava-claim");',
            "this.master.writeAllText(ticket);",
            "new TextFile(this.directory, this.file.filename).writeAllText(text);",
        ],
    ),
}


def check(command, target, negative):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "vikela"))
    run = subprocess.run(
        [*command, str(target)], cwd=ROOT, env=env, text=True, capture_output=True, timeout=90
    )
    if run.returncode not in (0, 1):
        raise RuntimeError(f"{command} failed for {target}: {run.stderr} {run.stdout}")
    payload = json.loads(run.stdout)
    rows = payload["diagnostics"] if isinstance(payload, dict) else payload
    violations = []
    for row in rows:
        if (row.get("rule") or row.get("RuleId") or row.get("ruleId")) == "RAI026":
            violations.append(row)
    if negative:
        if run.returncode == 1 and any(
            (r.get("severity") or r.get("Severity", "")).lower() == "error" for r in violations
        ):
            return
        raise RuntimeError(f"Missing blocking RAI026 for {target.read_text()}: {payload}")
    if violations or run.returncode:
        raise RuntimeError(f"Provider scan failed for {target}: {payload}")


def main():
    with tempfile.TemporaryDirectory(prefix="raikeep-rai026-") as folder:
        for extension, (command, provider, examples) in TOOLS.items():
            probe = Path(folder) / f"Claim.{extension}"
            for source in examples:
                probe.write_text(source, encoding="utf-8")
                check(command, probe, True)
            check(command, ROOT / provider, False)
            print(f"RAI026 rejected {len(examples)} regressions and passed {provider}")


if __name__ == "__main__":
    main()
