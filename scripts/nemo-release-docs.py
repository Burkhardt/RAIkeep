#!/usr/bin/env python3
"""
Fill RAIkeep coordinated release documentation using a local OpenAI-compatible
LLM (default: nemotron-3.5-super-vl on Ingwe:8000) — zero paid cloud tokens.

Usage:
    python3 scripts/nemo-release-docs.py 4.7.6
    python3 scripts/nemo-release-docs.py 4.7.6 --endpoint http://ingwe:8000/v1 --model nemotron-3.5-super-vl
    python3 scripts/nemo-release-docs.py 4.7.6 --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

PLACEHOLDER = "<!-- LLM / Author: summarize key architectural highlights and changes here -->"
DEFAULT_ENDPOINT = "http://ingwe:8000/v1"
DEFAULT_MODEL = "nemotron-3.5-super-vl"

# Files that only represent mechanical version bumps (not functional changes).
VERSION_ONLY_FILES = {
	"README.md",
	"API.md",
	"GettingStarted.md",
	"RELEASE_NOTES.md",
	"pyproject.toml",
	"packages/jpit/README.md",
	"docs/editors.md",
}

COMPONENTS = [
	("RAIkeep", Path("."), Path("doc/releases/v4.x/RAIkeep_RELEASE_NOTES_4.x.md")),
	("Amafu", Path("Amafu"), Path("doc/releases/v4.x/Amafu_RELEASE_NOTES_4.x.md")),
	("OsLib", Path("OsLib"), Path("doc/releases/v4.x/OsLib_RELEASE_NOTES_4.x.md")),
	("RaiUtils", Path("RaiUtils"), Path("doc/releases/v4.x/RaiUtils_RELEASE_NOTES_4.x.md")),
	("RaiImage", Path("RaiImage"), Path("doc/releases/v4.x/RaiImage_RELEASE_NOTES_4.x.md")),
	("RaiDiagram", Path("RaiDiagram"), Path("doc/releases/v4.x/RaiDiagram_RELEASE_NOTES_4.x.md")),
	("RaidSeeder", Path("RaidSeeder"), Path("doc/releases/v4.x/RaidSeeder_RELEASE_NOTES_4.x.md")),
	("JsonPit", Path("JsonPit"), Path("doc/releases/v4.x/JsonPit_RELEASE_NOTES_4.x.md")),
	("ImgSeeder", Path("ImgSeeder"), Path("doc/releases/v4.x/ImgSeeder_RELEASE_NOTES_4.x.md")),
	("PitSeeder", Path("PitSeeder"), Path("doc/releases/v4.x/PitSeeder_RELEASE_NOTES_4.x.md")),
	("RaiGuard", Path("RaiGuard"), Path("doc/releases/v4.x/RaiGuard_RELEASE_NOTES_4.x.md")),
	("inqaba", Path("inqaba"), Path("doc/releases/v4.x/inqaba_RELEASE_NOTES_4.x.md")),
	("umgodi-json", Path("umgodi-json"), Path("doc/releases/v4.x/umgodi-json_RELEASE_NOTES_4.x.md")),
	("vikela", Path("vikela"), Path("doc/releases/v4.x/vikela_RELEASE_NOTES_4.x.md")),
]


def git_output(repo: Path, *args: str) -> str:
	res = subprocess.run(
		["git", "-C", str(repo), *args],
		capture_output=True,
		text=True,
		check=False,
	)
	return res.stdout.strip()


def is_version_only_change(repo: Path, rel_path: str) -> bool:
	if rel_path.endswith(".csproj.lscache"):
		return True
	if rel_path in VERSION_ONLY_FILES or rel_path.endswith(".csproj") or rel_path.endswith("/__init__.py"):
		diff = git_output(repo, "diff", "--unified=0", "--", rel_path)
		changed_lines = [
			line[1:].strip()
			for line in diff.splitlines()
			if (line.startswith("+") or line.startswith("-"))
			and not line.startswith("+++")
			and not line.startswith("---")
		]
		# Version-only if every changed line mentions a 4.x.y version or PackageReference/Version/release text
		if changed_lines and all(re.search(r"4\.\d+\.\d+", ln) for ln in changed_lines):
			return True
	return False


def collect_functional_diff(root: Path, name: str, rel_repo: Path) -> str:
	repo = root / rel_repo
	if name == "RAIkeep":
		# Umbrella diff: focus on scripts/ and provider release notes
		changed = [
			f for f in git_output(repo, "diff", "--name-only", "--", "scripts/").splitlines()
			if f and not f.endswith("release-manifest.json") and not f.endswith(".sh")
		]
		if not changed:
			return ""
		return git_output(repo, "diff", "--", *changed)[:12000]

	changed = [f for f in git_output(repo, "diff", "--name-only").splitlines() if f]
	functional = [f for f in changed if not is_version_only_change(repo, f)]
	if not functional:
		return ""
	# Also check if a single test file only bumped an expected version string
	real_files = []
	for f in functional:
		diff = git_output(repo, "diff", "--unified=0", "--", f)
		lines = [
			ln[1:].strip()
			for ln in diff.splitlines()
			if (ln.startswith("+") or ln.startswith("-"))
			and not ln.startswith("+++")
			and not ln.startswith("---")
		]
		if lines and all(re.search(r"4\.\d+\.\d+", ln) for ln in lines):
			continue
		real_files.append(f)
	if not real_files:
		return ""
	return git_output(repo, "diff", "--", *real_files)[:16000]


def call_nemo(endpoint: str, model: str, system_prompt: str, user_prompt: str, timeout: int = 180) -> tuple[dict, float, dict]:
	url = endpoint.rstrip("/") + "/chat/completions"
	payload = {
		"model": model,
		"temperature": 0.1,
		"max_tokens": 2048,
		"chat_template_kwargs": {"enable_thinking": False},
		"messages": [
			{"role": "system", "content": system_prompt},
			{"role": "user", "content": user_prompt},
		],
	}
	req = urllib.request.Request(
		url,
		data=json.dumps(payload).encode("utf-8"),
		headers={"Content-Type": "application/json"},
		method="POST",
	)
	t0 = time.monotonic()
	with urllib.request.urlopen(req, timeout=timeout) as resp:
		body = json.loads(resp.read().decode("utf-8"))
	elapsed = time.monotonic() - t0
	msg = body["choices"][0]["message"]
	content = (msg.get("content") or "").strip()
	if not content:
		content = (msg.get("reasoning_content") or "").strip()
	usage = body.get("usage", {})
	# Strip thinking tags or markdown fences if present
	content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
	m = re.search(r"\{.*\}", content, flags=re.DOTALL)
	if not m:
		raise ValueError(f"Model did not return JSON:\n{content[:600]}")
	return json.loads(m.group(0)), elapsed, usage


def update_release_notes_file(notes_path: Path, highlights: list[str], dry_run: bool) -> bool:
	text = notes_path.read_text(encoding="utf-8")
	if PLACEHOLDER not in text:
		return False
	bullets = "\n".join(
		h if h.lstrip().startswith("- ") else f"- {h.strip()}"
		for h in highlights
		if h.strip()
	)
	updated = text.replace(PLACEHOLDER, bullets, 1)
	if not dry_run:
		notes_path.write_text(updated, encoding="utf-8")
	return True


def update_readme_current_section(readme_path: Path, version: str, summary: str, dry_run: bool) -> bool:
	if not readme_path.is_file() or not summary.strip():
		return False
	text = readme_path.read_text(encoding="utf-8")
	# Match `## [Amafu v|Latest Version ]4.7.6\n\n<old summary>\n\nLatest release notes:`
	pattern = re.compile(
		rf"(^## (?:[A-Za-z0-9_-]+ v|Latest Version )?{re.escape(version)}\s*\n\n)"
		rf"(.*?)"
		rf"(\n\nLatest release notes:)",
		re.MULTILINE | re.DOTALL,
	)
	m = pattern.search(text)
	if not m:
		return False
	updated = text[: m.start(2)] + summary.strip() + text[m.end(2) :]
	if updated == text:
		return False
	if not dry_run:
		readme_path.write_text(updated, encoding="utf-8")
	return True


def sync_amafu_local_notes(root: Path, highlights: list[str], dry_run: bool) -> bool:
	local_notes = root / "Amafu/RELEASE_NOTES.md"
	if not local_notes.is_file():
		return False
	return update_release_notes_file(local_notes, highlights, dry_run)


def main() -> int:
	parser = argparse.ArgumentParser(description="Draft RAIkeep release notes using local Nemo vLLM.")
	parser.add_argument("version", help="Release version, e.g. 4.7.6")
	parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help=f"OpenAI-compatible base URL (default: {DEFAULT_ENDPOINT})")
	parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL})")
	parser.add_argument("--provider-notes", default=None, help="Path to provider release notes markdown")
	parser.add_argument("--dry-run", action="store_true", help="Print proposed updates without writing files")
	args = parser.parse_args()

	version = args.version.lstrip("v")
	root = Path(__file__).resolve().parent.parent
	provider_path = (
		Path(args.provider_notes)
		if args.provider_notes
		else root / f"doc/RAIkeep_RELEASE_NOTES_v{version}.md"
	)
	provider_text = provider_path.read_text(encoding="utf-8") if provider_path.is_file() else ""

	system_prompt = (
		"You are a concise technical release-notes editor for the RAIkeep toolchain. "
		"Write strictly factual, crisp English grounded ONLY in the supplied git diff for THIS specific component. "
		"Do NOT pull changes belonging to other components from the shared provider notes. "
		"Never invent APIs, flags, or behaviors not present in the diff. "
		"Do not emit markdown links unless explicitly requested. "
		"Respond with ONLY a valid JSON object matching: "
		'{"highlights": ["bullet 1", ...], "readme_summary": "1-2 concise sentences for the README current-release section."}'
	)

	total_llm_calls = 0
	total_llm_sec = 0.0
	total_prompt_tok = 0
	total_comp_tok = 0

	print(f"=== Nemo Release Docs ({version}) via {args.endpoint} [{args.model}] ===")
	for name, rel_repo, rel_notes in COMPONENTS:
		notes_path = root / rel_notes
		diff = collect_functional_diff(root, name, rel_repo)
		if not diff:
			default_bullet = [f"Participates in the coordinated {version} release."]
			changed = update_release_notes_file(notes_path, default_bullet, args.dry_run)
			# For unchanged C# repos, keep README current-release blurb honest if it still describes an older version
			readme_changed = update_readme_current_section(
				root / rel_repo / "README.md",
				version,
				f"Coordinated {version} release; public behavior is aligned with the synchronized platform.",
				args.dry_run,
			) if name != "RAIkeep" else False
			print(f"  [deterministic] {name:12s} notes={'updated' if changed else 'unchanged'} readme={'updated' if readme_changed else '-'}")
			continue

		existing_head = notes_path.read_text(encoding="utf-8")[:1500] if notes_path.is_file() else ""
		user_prompt = (
			f"Component: {name}\n"
			f"Target release: {version}\n\n"
			f"--- Provider Release Notes (ground truth) ---\n{provider_text}\n\n"
			f"--- Existing {notes_path.name} (top, for style) ---\n{existing_head}\n\n"
			f"--- Functional git diff for {name} ---\n{diff}\n\n"
			"Produce 1-3 crisp factual highlight bullets for this component's 4.x release notes "
			"and a 1-2 sentence readme_summary for this component's README current-release section. "
			+ (f"For umbrella RAIkeep, include a link `[Provider report](../../RAIkeep_RELEASE_NOTES_v{version}.md)` in the first bullet." if name == "RAIkeep" and provider_path.is_file() else "")
		)

		try:
			result, elapsed, usage = call_nemo(args.endpoint, args.model, system_prompt, user_prompt)
		except (urllib.error.URLError, ValueError, KeyError, json.JSONDecodeError) as exc:
			print(f"  [ERROR] {name}: {exc}", file=sys.stderr)
			return 1

		total_llm_calls += 1
		total_llm_sec += elapsed
		total_prompt_tok += int(usage.get("prompt_tokens", 0))
		total_comp_tok += int(usage.get("completion_tokens", 0))

		highlights = result.get("highlights") or []
		if name == "RAIkeep" and provider_path.is_file() and highlights:
			link = f"[Release notes](../../RAIkeep_RELEASE_NOTES_v{version}.md)"
			if f"RAIkeep_RELEASE_NOTES_v{version}.md" not in highlights[0]:
				highlights[0] = f"{highlights[0].rstrip()} {link}"
		readme_summary = str(result.get("readme_summary") or "").strip()

		notes_updated = update_release_notes_file(notes_path, highlights, args.dry_run)
		readme_updated = (
			update_readme_current_section(root / rel_repo / "README.md", version, readme_summary, args.dry_run)
			if name != "RAIkeep"
			else False
		)
		amafu_synced = (
			sync_amafu_local_notes(root, highlights, args.dry_run)
			if name == "Amafu"
			else False
		)
		print(
			f"  [nemo {elapsed:4.1f}s] {name:12s} "
			f"notes={'updated' if notes_updated else 'unchanged'} "
			f"readme={'updated' if readme_updated else '-'} "
			f"{'local_notes=updated' if amafu_synced else ''}"
		)
		if args.dry_run:
			for b in highlights:
				print(f"      - {b}")
			if readme_summary:
				print(f"      README: {readme_summary}")

	print(
		f"\nDone: {total_llm_calls} Nemo calls in {total_llm_sec:.1f}s "
		f"(prompt={total_prompt_tok} tok, completion={total_comp_tok} tok, $0.00 paid API cost)."
	)
	return 0


if __name__ == "__main__":
	sys.exit(main())
