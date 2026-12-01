# RAIkeep 4.7.4 candidate preflight

**Candidate signed off on December 1, 2026.** Rainer reported that all 146 release checks passed for 4.7.4 in his interactive shell. The patch adds support for importing a named album catalog with `iorg organize`.

| Check | December 1, 2026 result |
| --- | --- |
| Version availability | No v4.7.4 tag on the umbrella or its 13 component remotes. Exact-version lookups returned HTTP 404 for all 11 NuGet packages and three PyPI distributions. No Engenho checkpoint existed for 4.7.4. |
| Coordinated metadata | All 129 metadata checks passed for candidate 4.7.4 against 4.7.3. |
| Release build | Built the solution using local RAIkeep sources with zero warnings and zero errors. |
| ImgSeeder tests | All 95 tests passed in the Release build, with zero skips. |
| NuGet artifacts | All 11 packages declared version 4.7.4 and included their README. Installed the five CLI tools from the local candidate feed into an isolated tool directory. Each reported version 4.7.4. |
| Packaged album import | The installed `iorg` copied `PointL26_album.json` to `Vanguard/PointL26/PointL26/PointL26_album.json`. With `--item-id PointL26`, it copied bare `album.json` to `Vanguard/PointL26/album.json`. Both receipts reported the expected item and destination, and both destination files matched their source bytes. |
| Python artifacts | Built three wheels and three source archives. All six passed strict Twine checks. The wheels installed together in a clean environment, `pip check` passed, and `umgodi`, `jpit` and `vikela` reported 4.7.4. |
| Python guardrails | Vikela checked 99 files, with three expected findings and zero unexpected findings. |
| C# guardrails | Rail reported zero findings across the inspected projects. |
| Additional solution tests | With `Category!=CloudEffect`, 1,285 passed and five PitSeeder cases failed. All five failed at the same assertions when rerun from the released v4.7.3 PitSeeder, JsonPit, OsLib and RaiUtils tags. |
| Full release validator in Codex | Exited 1. The process encountered a macOS permission denial reading the configured TestCloud’s `JsonPit/timing.json5`. Four checks failed: the umgodi-json suite (177 passed, 50 failed, one skipped), CLI theme/export parity, and the local and WWWA parity fixture seeds. The inqaba and vikela suites passed. |
| Full release validator in iTerm | Rainer reported all 146 coordinated metadata and candidate checks passed for 4.7.4. |

The five baseline failures cover the three retained-window option spellings, CLI/API ticket ownership after a save, and directory creation after strict patch rejects an unknown ID. They remain open on 4.7.4. The named and bare album import paths both passed in the packaged tool.

Rainer ran the validator from the umbrella checkout.

```zsh
.release-venv/bin/python -u scripts/validate-release.py 4.7.4 4.7.3
```
