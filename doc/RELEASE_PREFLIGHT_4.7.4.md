# RAIkeep 4.7.4 candidate preflight

The original candidate added named album catalog imports to `iorg organize`. Rainer verified all 146 release checks in his interactive shell. The additional solution tests below led to a revised candidate that corrects PitSeeder behavior and adds Amafu cloud-role queries.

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

The five baseline failures cover the three retained-window option spellings, CLI/API ticket ownership after a save, and directory creation after strict patch rejects an unknown ID. The named and bare album import paths both passed in the packaged tool.

Rainer ran the validator from the umbrella checkout.

```zsh
.release-venv/bin/python -u scripts/validate-release.py 4.7.4 4.7.3
```

## Revised candidate

**Signed off on December 1, 2026.** Rainer reran the sole failed validator check from iTerm after the Python help correction.

| Check | Result |
| --- | --- |
| Five original failures | All five passed. A rejected strict patch leaves the absent directory untouched. All three window options retain a PID-specific activity flag after a successful write. Read-only exports create neither a process flag nor a master ticket. The API publishes its changes during cooldown and a separate CLI process merges them on its own turn. |
| Held writer ticket | Added a separate cross-process regression for a CLI seed while the API holds the ticket. It checks the ticket and canonical bytes and verifies that the CLI persists its edit as a change file. |
| Installed packages | Repacked all eleven NuGet packages and installed all five CLI tools from the isolated feed. Packaged `pits` rejected a strict patch without creating the missing target and retained a process flag after a write. A read-only export with `--window` preserved the master ticket bytes and created zero process flags. Packaged `iorg` copied both album layouts to the expected destinations. |
| Full local solution | All 1,297 tests selected by `Category!=CloudEffect` passed, including all 123 PitSeeder tests. Zero failed or skipped. |
| Revised release metadata | All 129 metadata checks passed. |
| Amafu role queries | All 120 Amafu tests passed. The installed 4.7.4 CLI returned Dropbox for `list test` and OneDrive for `list live` on Nkosikazi. Each `list cloud <role>` returned the same absolute path as the corresponding provider lookup. |
| Guardrails and build | Rail reported zero findings, the CLI style sources matched and the final Release solution built with zero warnings and errors. |
| Release validator after the role and ticket changes | Rainer reported a single failure. The CLI parity check stopped at the shared window option because the C# and Python help descriptions differed. |
| Window help correction | All 13 shared option rows matched in the parity script. Nine Python CLI style tests passed, Vikela reported zero unexpected findings, and both installed Python entry points printed the same window description as `pits`. The rebuilt wheel and source archive passed strict Twine checks. The Codex parity run then reached the configured Dropbox timing file and macOS denied the read. |
| Final interactive parity check | Rainer reported that `scripts/test-cli-style.py` passed all 14 syntax cases, the banner, cloud badges, rows, all 13 shared options and three directory exports. This targeted rerun cleared the sole failure from the full validator run. |
