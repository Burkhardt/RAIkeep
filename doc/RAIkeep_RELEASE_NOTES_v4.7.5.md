# RAIkeep v4.7.5 candidate · Query pit items with get

**Provider decision, December 8, 2026.** RAIkeep accepts CR098 R1–R6. The implementation and non-cloud verification are complete. Release sign-off is open pending the cloud-backed checks and coordinated version validation. [Adele’s CR098 request](https://github.com/Burkhardt/AIA/blob/0b7eacf0135e237a1ddf01cbf3a091059f21c8b8/doc/CR098_AIA_to_RAIkeep_Pits_and_Jpit_Get_With_Where_and_Select.md) · [Public CLI decision and migration rationale](DECISION_Pit_Item_Get.md)

## Using get

The same commands work with C# `pits`, Python `jpit` and its sibling `umgodi`. The first example prints the ZIP value that Max had at the given instant. The second prints an array of matching records containing only the requested fields.

```sh
pits get Person Max -r ./tenant --at 2026-12-01T10:00:00Z --select Address.Zip
jpit get Person -r ./tenant --where "Address.Zip == '8001'" --select Id,Email,Address.Zip
```

## Requirements and caller impact

| Requirement | Delivered behavior |
| --- | --- |
| R1 · Read contract | An exact ID returns one JSON value. A missing or hidden deleted ID returns exit 1 with a diagnostic on stderr. Omitting the ID returns an array, including `[]` when nothing matches. An ID combined with `--where` is a usage error. Both engines open the pit read-only and unflagged. |
| R2 · Evaluation order | Aggregate fragments and pending change files at the requested cutoff, apply deletion visibility, filter records, then select fields. `--with-deleted` exposes tombstones. `--at` requires an explicit UTC designator or offset and respects the seventh fractional digit used by .NET ticks. |
| R3 · Projection | `Address.Zip` and `.Address.Zip` return a scalar or JSON null for a missing path. A comma-separated list such as `Id,Email,Address.Zip` returns a sparse object preserving the nested Address shape. Selection uses LINQ to JSON in C# and dictionary traversal in Python. |
| R4 · Filtering | Both parsers support typed strings, numbers, booleans and null, comparisons, `contains`, `startswith`, logical AND/OR/NOT and parentheses. Missing paths evaluate to null. Predicates run in-process. |
| R5 · Parity and migration | `--wwwa` groups arrays under Person, Object, Place and Activity. Use `-r`, `-c` and `-n` as usual. The embedded `--jq` option is retired on grep and history. For arbitrary jq expressions use `pits grep … --json \| jq '…'` or `jpit history … \| jq '…'` in the shell. |
| R6 · Help and short options | All ten canonical commands have contextual argument and option descriptions. Within grep, `-e` selects regex matching and `-p` scopes it to a property. The legacy top-level `-e` export spelling remains available. |

### Whole-record write-back

After reading a record, send an update as a fragment containing the ID and the intended changes, for example `{"Id":"Max","Email":"max@example.org"}`. Replaying every field could overwrite someone else’s intervening edit. RaiGuard (`rail`) and Vikela issue **RAI011** for recognizable whole-record read/edit/resubmit flows. Coverage includes a C# `PitsCommand.Run` response decoded with `JObject.Parse` and resubmitted via `PitsSeedRequest.FromStandardInput`, and Python `subprocess` output decoded with `json.loads` and passed back to `add --source -`. The analyzers can follow data flow within the inspected code. Separate shell invocations have no shared analysis state.

## CR098 acceptance evidence

| Acceptance criterion | Verification result |
| --- | --- |
| 1 · Matching reads and exits | Passed. Twelve paired CLI invocations used the same pit and checked complete JSON records, selected values, error exits, a pending change, historical values one tick apart, deleted records and grouped WWWA queries. The Python entry-point tests also exercised both installed entry points. |
| 2 · Help parity | Passed. The release parity check compared the documented argument and option labels across ten commands, checked that rows had descriptions, and compared 13 shared top-level options. The PitSeeder regression exercised an actual `grep -e` query. Both languages tested rejection of `--jq` on get, grep and history. |
| 3 · Zero-flag reads | Passed. The CLI tests inspected the fixture after reads, including unsuccessful lookups. The canonical pit and pending change were preserved. No flag was left behind. Both get implementations explicitly select the unflagged read path. |
| 4 · Test suites | All new CR098 tests and the requested non-cloud suites passed. Full cloud-inclusive sign-off remains open. |

| December 8 verification | Result |
| --- | --- |
| Release build of `RAIkeep.slnx`, `Category!=CloudEffect`, local component sources | 1,312 passed, 0 failed, 0 skipped. Includes 136 PitSeeder, 137 RaiGuard analyzer, and 54 rail tests. An independent PitSeeder run on the final help formatter also passed all 136. |
| Python 3.14.8 non-cloud tests | umgodi-json passed 72. The run deselected 175 tests whose fixture dependencies include the configured TestCloud. Vikela passed 123. The separate inqaba suite passed all 22. |
| CR098 and canonical timestamp tests | 26 passed, including the shared-fixture cross-engine check. These overlap with the suite counts above. |
| CLI theme and export parity with explicit local roots | Passed 14 syntax cases, banner, badges, formatted rows, ten contextual help screens, 13 shared options and three directory exports (single pit, WWWA, historical). The Amafu/OsLib style-source sync check passed. |
| Configured Dropbox and full Python suite | The standalone release parity check verified help and skipped the three cloud-root exports because macOS denied the timing-file read. The complete umgodi-json run reported 196 passed, 50 failed and one opt-in sequence-suite skip. Failures include access to the same timing file in cloud-backed writes. |
| Coordinated release preflight | The manifest still identifies 4.7.4. Version synchronization, candidate validation and publication of 4.7.5 are pending. |

For the remaining runtime evidence, use the project environment in a shell that can read the configured TestCloud timing file. The parity script must report the three directory exports for the default cloud-root run.

```sh
.release-venv/bin/python -m pytest umgodi-json/tests -n 4 -q -rs
.release-venv/bin/python -u scripts/test-cli-style.py
```

After version synchronization, the coordinated candidate gate is `.release-venv/bin/python -u scripts/validate-release.py 4.7.5 4.7.4`.
