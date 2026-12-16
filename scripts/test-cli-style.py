#!/usr/bin/env python3
"""Verify C#/Python/TypeScript ANSI parity and shared pits/jpit/cava help options using local builds."""
import argparse
import difflib
from datetime import datetime, timezone
import json
import os
import platform
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

from cloud_test_root import CloudUnavailable, data_test_root, test_environment


def command_help_rows(output: str) -> dict[str, str]:
	"""Collect documented arguments and options from rendered, redirected help."""
	section = ""
	rows = {}
	for line in output.splitlines():
		if line in ("Arguments:", "Options:", "Global options:"):
			section = line
		elif section and line and not line.startswith("Aliases:"):
			label, glyph_and_text = line.split("  ", 1)
			glyph, description = glyph_and_text.split(None, 1)
			assert len(glyph) == 1 and description.strip(), line
			rows[label] = description
	return rows


def main() -> int:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--local", action="store_true", help="exercise explicit local pit roots for directory exports")
	args = parser.parse_args()
	root = Path(__file__).resolve().parent.parent
	sources = [str(root / "umgodi-json"), str(root / "inqaba")]
	sys.path[:0] = sources
	environment = {**test_environment(), "PYTHONPATH": os.pathsep.join(sources)}
	from umgodi import cli_style as style
	from umgodi.icons import Icons
	from inqaba.json5 import loads_json5

	for package in ("lastro", "cava-json", "bitola"):
		folder = root / package
		modules = folder / "node_modules"
		meta = json.loads((folder / "package.json").read_text())
		needs_install = any(not (modules / name).exists() for name in meta["dependencies"] | meta["devDependencies"])
		if package == "lastro":
			if needs_install:
				subprocess.run(["npm", "ci", "--ignore-scripts"], cwd=folder, check=True, timeout=120)
		elif needs_install or (modules / "@raikeep/lastro").resolve() != (root / "lastro").resolve():
			subprocess.run(["npm", "install", "--ignore-scripts", "--no-save", "--no-audit", "--no-fund",
				str(root / "lastro")], cwd=folder, check=True, timeout=120)
		subprocess.run(["npm", "test"], cwd=folder, check=True, timeout=90)
	cava = ["node", str(root / "cava-json/dist/cli.js")]
	bitola = ["node", str(root / "bitola/dist/cli.js")]
	assembly = root / "OsLib/bin/Debug/net10.0/OsLib.dll"
	if not assembly.is_file():
		parser.error("Build RAIkeep.slnx before running this check.")
	cases = [
		"<tenant|path>", "(<PitName>|--wwwa)", "(--out-dir <dir>|--json)",
		"[-a|--all]", "[-c <cloud>]", "[(-r|--pitroot) <dir>]",
		"e.g. 'pits seed Activity --source patch.json5 -r <root>' seeds Activity",
		"(for piping to jq, grep, etc.)", "-w, --window", "-x, --id-exists",
		"<ISO-8601 timestamp>", "<file|->", "'single-file.json'", "",
	]
	providers = ["OneDrive", "Dropbox", "GoogleDrive", "ICloudDrive", "GoogleDriveOther"]
	with tempfile.TemporaryDirectory(prefix="raikeep-cli-style-") as temporary:
		directory = Path(temporary)
		project = directory / "StyleProbe.csproj"
		project.write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType>'
			'<TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings>'
			'<UseAppHost>false</UseAppHost></PropertyGroup><ItemGroup><Reference Include="OsLib">'
			f'<HintPath>{escape(str(assembly))}</HintPath></Reference></ItemGroup></Project>')
		(directory / "Program.cs").write_text('''using System.Text.Json;
using OsLib;
var input = JsonSerializer.Deserialize<string[]>(Console.In.ReadToEnd())!;
var providers = new[] { "OneDrive", "Dropbox", "GoogleDrive", "ICloudDrive", "GoogleDriveOther" };
Console.Write(JsonSerializer.Serialize(new {
 syntax = input.Select(text => CliHelpStyle.Syntax(text, "36", true)).ToArray(),
 banner = CliHelpStyle.Banner("\\uea74 CLI (v1.2.3)", true),
 cloud = CliHelpStyle.CloudOptions(providers, true),
 rows = CliHelpStyle.Rows(new[] {
  new CliHelpStyle.Row("-c, --cloud", "\\uea83", "", providers),
  new CliHelpStyle.Row("--patch", "\\uea74", "alias for --id-exists") }, true).ToArray()
}));
''')
		build = subprocess.run(["dotnet", "build", str(project), "--nologo", "-v", "quiet"],
			capture_output=True, text=True, timeout=120)
		if build.returncode:
			raise RuntimeError(build.stdout + build.stderr)
		probe = subprocess.run(["dotnet", str(directory / "bin/Debug/net10.0/StyleProbe.dll")],
			input=json.dumps(cases), capture_output=True, text=True, check=True, timeout=30)
		actual = json.loads(probe.stdout)
		expected = {
			"syntax": [style.syntax(text) for text in cases],
			"banner": style.banner(f"{Icons.INFO} CLI (v1.2.3)", True),
			"cloud": style.cloud_options(providers, True),
			"rows": style.rows([style.Row("-c, --cloud", Icons.FOLDER, "", providers),
				style.Row("--patch", Icons.INFO, "alias for --id-exists")], True),
		}
		assert actual == expected, "C# and Python help styles differ"

		node = subprocess.run(["node", "--input-type=module", "-e", """
import {CliHelpStyle} from './lastro/dist/index.js';
import {readFileSync} from 'node:fs';
const {cases,providers}=JSON.parse(readFileSync(0,'utf8'));
const style=new CliHelpStyle(true,120);
console.log(JSON.stringify({
 syntax:cases.map(s=>style.syntax(s)),banner:style.banner("\uea74 CLI (v1.2.3)"),
 cloud:style.cloudOptions(providers),
 rows:style.rows([["-c, --cloud","\uea83","",providers],["--patch","\uea74","alias for --id-exists"]])
}));
"""], cwd=root, input=json.dumps(dict(cases=cases,providers=providers)),capture_output=True,text=True,check=True)
		rendered=json.loads(node.stdout)
		for key in actual:
			assert actual[key]==rendered[key], (key,actual[key],rendered[key])

	# Inspect the real executable headings, not only the shared formatter probe.
	# No install or mutating command is involved; machine output remains separate.
	cli_paths = ["Amafu/amafu", "PitSeeder/pits", "ImgSeeder", "RaidSeeder/raid", "RaiGuard/rail"]
	cli_assemblies = ["amafu", "pits", "ImgSeeder", "raid", "rail"]
	commands = [["dotnet", str(root / path / "bin/Debug/net10.0" / f"{assembly}.dll")]
		for path, assembly in zip(cli_paths, cli_assemblies)]
	commands.append([sys.executable, "-m", "umgodi.cli"])
	for command in [*commands, cava, bitola]:
		result = subprocess.run([*command, "-h"], cwd=root, env=environment,
			capture_output=True, text=True, check=True, timeout=30)
		top, heading, bottom = result.stdout.splitlines()[:3]
		assert heading.endswith(f" on {platform.node()}"), (command, heading)
		assert top == bottom and len(top) == len(heading), (command, top, heading, bottom)
		assert "\033" not in result.stdout, f"Redirected help contains ANSI: {command}"

	pits = subprocess.run(["dotnet", str(root / "PitSeeder/pits/bin/Debug/net10.0/pits.dll"), "-h", "-n"],
		capture_output=True, text=True, check=True, timeout=30).stdout
	# Import the checkout rather than an installed package. Neither help command mutates pits.
	python_help = subprocess.run([sys.executable, "-m", "umgodi.cli", "-h", "-n"],
		cwd=root, env=environment, capture_output=True, text=True, check=True, timeout=30).stdout
	labels = ["-h, --help", "-v, --version", "-n, --nologo", "-b, --debug", "-r, --pitroot",
		"-c, --cloud", "-s, --source", "--json", "--at", "--wwwa", "-w, --window", "-x, --id-exists", "--patch"]
	for label in labels:
		csharp = next(line for line in pits.splitlines() if line.startswith(label))
		python = next(line for line in python_help.splitlines() if line.startswith(label))
		assert csharp == python, f"Shared option differs: {label}\n{csharp}\n{python}"
	for output in [pits, python_help]:
		assert "\t" not in output and "\033" not in output
		assert "list (ls)" not in output
		for hidden in ["--retain-window", "--require-exist", "positional argument:"]:
			assert hidden not in output, f"Unadvertised alias/explanation leaked: {hidden}"

	# Export the same C#-written pits through both CLIs.
	python_command = [sys.executable, "-m", "umgodi.cli"]
	pits_command = ["dotnet", str(root / "PitSeeder/pits/bin/Debug/net10.0/pits.dll")]
	command_timeout = 30
	def invoke(command: list[str]) -> str:
		result = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=command_timeout)
		assert result.returncode == 0, f"{command}: {result.stdout}\n{result.stderr}"
		return result.stdout
	def normalize(document):
		# Newtonsoft and Python use equivalent +00:00/Z timestamp spellings.
		# Compare fixture timestamps as instants, while retaining every data field.
		if isinstance(document, list): return [normalize(item) for item in document]
		if not isinstance(document, dict): return document
		result = {key: normalize(value) for key, value in document.items()}
		for key in ["Modified", "at"]:
			if isinstance(result.get(key), str):
				result[key] = datetime.fromisoformat(result[key].replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
		return result
	verbs = ["revoke", "reinstate", "get", "grep", "history", "list", "seed", "export", "delete-item", "delete-property", "maintain", "audit"]
	for verb in ["", *verbs]:
		tail = ([verb] if verb else []) + ["-n", "-h"]
		expected_help = invoke([*pits_command, *tail]).replace("Usage: pits ", "Usage: cava ").replace("  pits ", "  cava ")
		rendered_help = invoke([*cava, *tail])
		help_args = [verb, "-h"] if verb else ["-h"]
		preview = invoke(["bash", str(root / "scripts/preview-cli-help.sh"), "cava", *help_args])
		assert preview == "\ncava local help preview\n\n" + invoke([*cava, *help_args]), verb
		if expected_help != rendered_help:
			raise AssertionError("".join(difflib.unified_diff(
				expected_help.splitlines(True), rendered_help.splitlines(True), fromfile="pits", tofile="cava")))
	assert "--stdin" in invoke([*bitola, "check", "-n", "-h"])
	for verb in verbs:
		csharp = command_help_rows(invoke([*pits_command, verb, "-n", "-h"]))
		python = command_help_rows(invoke([*python_command, verb, "-n", "-h"]))
		# pits also accepts the top-level version switch after a verb.
		assert csharp.keys() - {"-v, --version"} == python.keys(), (verb, csharp.keys() ^ python.keys())
		assert "--jq" not in " ".join(csharp), verb
	print(f"Help parity passed for {len(verbs)} commands and {len(labels)} shared top-level options.")
	fixture_parent = None
	if not args.local:
		try:
			fixture_parent, settings = data_test_root(root)
			timing_file = fixture_parent / "JsonPit" / "timing.json5"
			try:
				timing = loads_json5(timing_file.read_text(encoding="utf-8")) if timing_file.is_file() else {}
			except PermissionError:
				if sys.platform != "darwin":
					raise
				from umgodi._test_timing import read_timing
				timing = read_timing(settings["TestDataCloud"], fixture_parent, Path.home() / ".config" / "RAIkeep.json5")
		except (CloudUnavailable, PermissionError) as error:
			print(f"SKIPPED directory-export parity: {error}")
			return 0
		command_timeout = max(30, 2 * timing.get("TicketDurationSeconds", 120) + 30)
	with tempfile.TemporaryDirectory(prefix="raikeep-export-parity-", dir=fixture_parent) as temporary:
		fixture = Path(temporary)
		data = fixture / "data"
		data.mkdir()
		items = {
			"Person": {"Id": "Customer1"}, "Object": {"Id": "Order1"}, "Place": {"Id": "Office1"},
			"Activity": {"Id": "CreateOrder1", "Who": {"Owner": "Customer1"},
				"What": {"Orders": ["Order1"], "Missing": "Unknown"}, "Where": {"Office": "Office1"}},
		}
		for name, item in items.items():
			source = fixture / f"{name}.json"
			source.write_text(json.dumps([item]), encoding="utf-8")
			invoke([*pits_command, "seed", name, "--source", str(source), "-r", str(data), "-n"])
		for index, target in enumerate([["Person"], ["--wwwa"], ["Person", "--at", "2030-01-01T02:00:00+02:00"]]):
			name = "wwwa" if "--wwwa" in target else "Person"
			actual = []
			for implementation, command in [("csharp", pits_command), ("python", python_command), ("typescript", cava)]:
				destination = fixture / f"{implementation}-{index}"
				invoke([*command, "export", *target, "-r", str(data), "--out-dir", str(destination), "-n"])
				document = json.loads((destination / f"{name}.json").read_text(encoding="utf-8-sig"))
				if "_export" in document: document["_export"].pop("exported")
				actual.append(normalize(document))
			assert actual[0] == actual[1] == actual[2], f"Directory-export parity differs for {target}:\npits: {actual[0]!r}\njpit: {actual[1]!r}\ncava: {actual[2]!r}"
	print(f"CLI parity passed: {len(cases)} syntax cases, banner, cloud badges, rows, {len(labels)} shared options, and 3 directory exports.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
