#!/usr/bin/env python3
"""Exercise release preparation against isolated copies, without publishing."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import runpy
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
	"release_tools", ROOT / "scripts/validate-release.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)
extract_spec = importlib.util.spec_from_file_location(
	"release_note_extractor", ROOT / "scripts/extract-release-notes.py"
)
extractor = importlib.util.module_from_spec(extract_spec)
extract_spec.loader.exec_module(extractor)


class ReleaseToolsTests(unittest.TestCase):
	def setUp(self):
		self.temp = tempfile.TemporaryDirectory(prefix="raikeep-release-tests-")
		self.addCleanup(self.temp.cleanup)
		self.root = Path(self.temp.name)
		manifest_path = ROOT / "scripts/release-manifest.json"
		self.manifest = json.loads(manifest_path.read_text())
		self.version = self.manifest["current_version"]
		paths = {target["path"] for target in self.manifest["targets"]}
		paths.update(
			note.format(version=self.version, major=self.version.split(".", 1)[0])
			for note in self.manifest["release_notes"]
		)
		paths.update(f"{repo}/README.md" for _, repo, _ in tools.PACKAGE_REPOS)
		paths.update(
			[
				"README.md",
				"doc/README.md",
				"scripts/release-manifest.json",
				"Amafu/amafu/AmafuApplication.cs",
			]
		)
		for relative in paths:
			destination = self.root / relative
			destination.parent.mkdir(parents=True, exist_ok=True)
			shutil.copyfile(ROOT / relative, destination)

	def validate(self):
		validator = tools.ReleaseValidator(self.root, self.version, run_external_checks=False)
		with contextlib.redirect_stdout(io.StringIO()):
			success = validator.run_all_validations([])
		return success, validator.errors

	def test_current_release_and_repeated_bump_preserve_literal_expressions(self):
		self.assertEqual((True, []), self.validate())
		before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
		bumper = tools.ReleaseBumper(
			self.root,
			self.root / "scripts/release-manifest.json",
			self.version,
			run_external_checks=False,
		)
		with contextlib.redirect_stdout(io.StringIO()):
			self.assertTrue(bumper.bump())
		for path, contents in before.items():
			self.assertEqual(
				contents, path.read_bytes(), str(path.relative_to(self.root))
			)
		source = (self.root / "Amafu/amafu/AmafuApplication.cs").read_text()
		self.assertIn('WriteLine($"amafu v{Version()}");', source)
		installer = (self.root / "scripts/install-clis.sh").read_text()
		self.assertIn(
			'DEFAULT_VERSION="${DEFAULT_VERSION:-' + self.version + '}"', installer
		)

	def test_stale_conditional_fallback_is_rejected(self):
		project = self.root / "JsonPit/JsonPit.csproj"
		text = project.read_text()
		text = text.replace(
			f">{self.version}</OsLibPackageVersion>", ">0.0.1</OsLibPackageVersion>"
		)
		project.write_text(text)
		success, errors = self.validate()
		self.assertFalse(success)
		self.assertEqual(1, len(errors))
		self.assertIn("fallback property <OsLibPackageVersion> is 0.0.1", errors[0])

	def test_candidate_dependency_and_cli_names_are_verified(self):
		project = self.root / "umgodi-json/pyproject.toml"
		project.write_text(project.read_text().replace("inqaba>=", "inqaba<"))
		success, errors = self.validate()
		self.assertFalse(success)
		self.assertTrue(any("coordinated Inqaba dependency" in error for error in errors))
		project.write_text(project.read_text().replace("inqaba<", "inqaba>=").replace("jpit =", "jsonpit ="))
		self.assertTrue(any("entry points" in error for error in self.validate()[1]))

	def test_vikela_gate_version_and_release_order_are_verified(self):
		project = self.root / "umgodi-json/pyproject.toml"
		original = project.read_text()
		project.write_text(original.replace(f"vikela[pylint]=={self.version}", "vikela[pylint]==0.0.1"))
		self.assertTrue(any("Vikela test gate dependency" in error for error in self.validate()[1]))
		project.write_text(original)
		manifest_path = self.root / "scripts/release-manifest.json"
		manifest = json.loads(manifest_path.read_text())
		package = next(item for item in manifest["packages"] if item["name"] == "umgodi-json")
		package["dependencies"].remove("vikela")
		manifest_path.write_text(json.dumps(manifest))
		self.assertTrue(any("must wait for Vikela" in error for error in self.validate()[1]))

	def test_major_rollover_preserves_history_and_targets_nemo(self):
		version = f"{int(self.version.split('.')[0]) + 1}.0.0"
		previous = self.root / tools.release_note_path("RAIkeep", self.version)
		before = previous.read_bytes()
		bumper = tools.ReleaseBumper(self.root, self.root / "scripts/release-manifest.json", version, run_external_checks=False)
		output = io.StringIO()
		with contextlib.redirect_stdout(output):
			ok = bumper.bump()
		self.assertTrue(ok, output.getvalue()[-1500:])
		self.assertEqual(before, previous.read_bytes())
		nemo = runpy.run_path(str(ROOT / "scripts/nemo-release-docs.py"))
		components = list(nemo["components"](self.root, version))
		self.assertEqual(len(self.manifest["release_notes"]), len(components))
		for name, _, relative in components:
			self.assertEqual(Path(tools.release_note_path(name, version)), relative)
			self.assertIn(f"## {version}", (self.root / relative).read_text())
		for name in ("lastro", "bitola", "cava-json"):
			meta = json.loads((self.root / name / "package.json").read_text())
			self.assertEqual(version, meta["version"])
			if name != "lastro":
				self.assertEqual(version, meta["dependencies"]["@raikeep/lastro"])

	def test_next_bump_excludes_frozen_project_and_updates_active_python(self):
		frozen = self.root / "JsonPit.Python"
		frozen.mkdir()
		metadata = frozen / "pyproject.toml"
		metadata.write_text('version = "4.6.3"')
		major, minor, patch = map(int, self.version.split("."))
		next_version = f"{major}.{minor}.{patch + 1}"
		bumper = tools.ReleaseBumper(self.root, self.root / "scripts/release-manifest.json", next_version, run_external_checks=False)
		with contextlib.redirect_stdout(io.StringIO()):
			self.assertTrue(bumper.bump())
		self.assertEqual(metadata.read_text(), 'version = "4.6.3"')
		self.assertFalse(any(p["name"] == "JsonPit.Python" for p in self.manifest["packages"]))
		for repo in tools.PYTHON_MODULES:
			self.assertIn(f'version = "{next_version}"', (self.root / repo / "pyproject.toml").read_text())

	def test_amafu_package_readme_rejects_html_folding(self):
		readme = self.root / "Amafu/README.md"
		readme.write_text(readme.read_text().replace("## Previous Versions", "<details>\n## Previous Versions"))
		success, errors = self.validate()
		self.assertFalse(success)
		self.assertEqual(1, len(errors))
		self.assertIn("Amafu README contains collapsible HTML tags not supported by NuGet", errors[0])

	def test_versioned_provider_report_is_allowed_but_flat_major_history_is_rejected(self):
		report = self.root / "doc/RAIkeep_RELEASE_NOTES_v4.6.2.md"
		report.write_text("# Release Notes: RAIkeep v4.6.2\n" + "".join(f"\n## {i}. Section\n" for i in range(1, 7)))
		_, errors = self.validate()
		self.assertFalse(any("Flat major-version" in error for error in errors))
		(self.root / "doc/Legacy_RELEASE_NOTES_4.x.md").write_text("# Old rolling history\n")
		_, errors = self.validate()
		self.assertTrue(any("Flat major-version" in error for error in errors))

	def test_amafu_local_release_notes_match_current_umbrella_section(self):
		local_notes = self.root / "Amafu/RELEASE_NOTES.md"
		workflow = self.root / "Amafu/.github/workflows/publish-nuget.yaml"
		workflow.parent.mkdir(parents=True, exist_ok=True)
		workflow.write_text('RELEASE_BODY="RELEASE_NOTES.md"\n', encoding="utf-8")
		success, errors = self.validate()
		self.assertFalse(success)
		self.assertTrue(any("requires project-local release notes" in error for error in errors))

		consolidated = self.root / tools.release_note_path("Amafu", self.version)
		expected = tools.current_release_section(consolidated, self.version)
		local_notes.write_text(expected, encoding="utf-8")
		self.assertEqual((True, []), self.validate())

		local_notes.write_text("## stale\n", encoding="utf-8")
		success, errors = self.validate()
		self.assertFalse(success)
		self.assertTrue(any("Current notes differ" in error for error in errors))

		bumper = tools.ReleaseBumper(
			self.root,
			self.root / "scripts/release-manifest.json",
			self.version,
			run_external_checks=False,
		)
		with contextlib.redirect_stdout(io.StringIO()):
			self.assertTrue(bumper.bump())
		self.assertEqual(expected, local_notes.read_text(encoding="utf-8"))

	def test_new_release_is_prepended_once(self):
		note = self.root / tools.release_note_path("RAIkeep", self.version)
		major, minor, patch = map(int, self.version.split("."))
		next_version = f"{major}.{minor}.{patch + 1}"
		self.assertTrue(tools.ReleaseBumper.prepend_release_section(note, next_version))
		text = note.read_text()
		self.assertLess(text.index(f"## {next_version}"), text.index(f"## {self.version}"))
		self.assertFalse(tools.ReleaseBumper.prepend_release_section(note, next_version))
		self.assertEqual(1, len(re.findall(rf"^## {re.escape(next_version)}$", note.read_text(), re.MULTILINE)))

	def test_release_body_contains_only_requested_version(self):
		note = self.root / tools.release_note_path("RAIkeep", self.version)
		body = extractor.extract(note, self.version)
		self.assertTrue(body.startswith(f"## {self.version}\n"))
		major, minor, patch = map(int, self.version.split("."))
		self.assertNotIn(f"## {major}.{minor}.{patch - 1}", body)
		with self.assertRaisesRegex(ValueError, "Expected exactly one"):
			extractor.extract(note, "4.9.9")


if __name__ == "__main__":
	unittest.main()
