# Release Notes: RAIkeep v4.7.7 — CR100

## 1. Provider decision

RAIkeep accepts [CR100_AIA_to_RAIkeep_Unified_Batched_ChangeFiles_and_Cross_Engine_Parity.md](https://github.com/Burkhardt/AIA/blob/9ff344596f1ceb47bfcef44adb767c4e6cc7f3ba/doc/CR100_AIA_to_RAIkeep_Unified_Batched_ChangeFiles_and_Cross_Engine_Parity.md) at AIA commit `9ff3445` as written. This candidate addresses the [acknowledged write lost during a cloud fork](CR091_Gate5_Acknowledged_Cloud_Write.md). Adele’s formal acceptance is pending. Coordinated versioning, validation and publication remain separate.

## 2. R1–R5 implementation

| Requirement | Delivered behavior |
| --- | --- |
| R1 · One publication path | On flagged cloud pits, JsonPit and umgodi-json exclusively create, flush and verify ordinary ChangeFiles for the accepted dirty fragments before acknowledging a save. An existing file must match exactly. Publication failure raises an error. A non-owner stops after publication. The owner rechecks its ticket before writing the canonical file. Loss of ownership leaves validated evidence for another owner. Clean saves and disposal do not republish it. Local and unflagged saves retain their prior paths. Reads create no flags. |
| R2 · Wire compatibility | A one-fragment save retains each engine’s existing representation and four-digit checksum prefix. Multi-fragment saves use flat arrays with full SHA-256 filenames, including a one-row final chunk. Each file holds at most 256 rows and 262,144 UTF-8 bytes including brackets and commas. A row too large to fit goes alone. Existing 4.7.6 readers accept flat arrays. Upgrade every writer for full protection. |
| R3 · Retirement | The exact ticket holder issues one separate receipt per fully accounted file, including its own. Replays preserve first accounting time. Cleanup after ten minutes checks ownership, content and canonical accounting before removing the ChangeFile then its receipt. The grace period is independent of timing.json5. Provider conflict .pit copies stay available for forensic inspection. Neither engine imports or deletes them automatically. |
| R4 · Interoperation | Both engines replay individual revisions by ID, preserving sparse updates, property and item tombstones and 100 ns timestamps. Python’s flagged cloud writers now retain unlimited history by default to avoid trimming long C# histories during maintenance. Explicit retention limits still apply. |
| R5 · Nested history | C# now merges each fragment into its own ID’s history. A later group for an existing ID can add revisions. Repeated identical revisions are idempotent. The same rule covers canonical data and pending ChangeFiles. |

A valid ChangeFile contains a nonempty JSON array. Each element is either a fragment object or a nonempty array of fragment objects, one nesting level deep. A fragment has a nonblank string `Id`, a boolean `Deleted` if supplied, and a parseable timestamp if `Modified` is supplied. Writers emit UTC timestamps. Groups may overlap or mix IDs. Both `[A1, B1, A2]` and `[[A1], [B1], [A2]]` give A its two revisions in newest-first order and B one. An invalid row defers the whole file. The canonical pit remains grouped by ID.

Acknowledgement confirms local publication. Cloud delivery can still be delayed, and a provider that loses every copy of the evidence cannot be repaired by replay.

## 3. AC-1 and AC-2 · Fork recovery and idempotence

The [two-host harness](../tests/cr100/fork.py) ran both directions on the real DropboxData test drive with isolated 4.7.7 candidate CLIs, run token `b52afork02`. Each writer exited successfully after saving `Themba-pits-1`. A subsequent non-owner seed published 1,200 baseline records. The harness replaced the canonical file with 51 later IDs, including sparse and deletion revisions, so normal readers could no longer see the losing canonical file. This recreated the failure condition with fresh fixture timestamps.

The other engine ran `maintain --apply`, verified every history and the original receipt, and repeated maintenance. All six receipt timestamps and the complete normalized history digest stayed unchanged. After waiting at least 605 seconds from the newest receipt, cleanup removed all six ChangeFiles and all six receipts. Direct parsing of each canonical file on **both** machines then produced the following results. Both CLI exports created zero additional files.

| Writer → recovering peer | Themba | Ixhiba | Original acknowledged timestamp (UTC) | Recovery | Post-grace cleanup |
| --- | --- | --- | --- | ---: | ---: |
| Themba pits → Ixhiba jpit | 52/52 + 1,200/1,200 | 52/52 + 1,200/1,200 | 2026-12-12T05:26:59.3358926Z | 16.546 s | 16.110 s |
| Ixhiba jpit → Themba pits | 52/52 + 1,200/1,200 | 52/52 + 1,200/1,200 | 2026-12-12T05:27:00.6132150Z | 15.994 s | 14.235 s |

Normalized history SHA-256 values matched the precomputed expectations on both hosts.

- C# writer — `458d455ceef2cfb5444364b6befaa82b51d9504cbbf7a768c118cb308ef53fd7`
- Python writer — `c3605094f3180b8d8f75e714feff45140112c1717330a3d658e48f4216876eee`

## 4. AC-3 · Failure cases

`ChangeBatchTests`, `CR090Tests`, `SplitMasterRecoveryTests`, `test_cr100_batches.py` and `test_maintain.py` exercise a truncated second batch, retry with an existing first batch, a conflicting target, invalid rows and hashes, ticket loss during a save, and loss of canonical evidence before retirement. Incomplete publication cannot report success. A changed ticket prevents unauthorized canonical persistence or cleanup. A partial file cannot supply a valid prefix for replay. Once complete, it is eligible for a later pass.

## 5. AC-4 · Measured costs

Single observations from the fork runs, including CLI startup. Bytes count ChangeFiles and receipts only. The single-item owner save includes its receipt. The bulk figures exclude that prior save.

| Writer | Single, 1 change + 1 receipt | 1,200-row non-owner seed, 5 changes | Bulk bytes with 5 receipts |
| --- | ---: | ---: | ---: |
| pits | 11.606 s / 121 B | 2.214 s / 559,166 B | 559,306 B |
| jpit | 12.164 s / 122 B | 5.165 s / 559,298 B | 559,443 B |

The five batches contain 256, 256, 256, 256 and 176 rows. Including receipts gives **10 files versus 2,400** under the per-fragment model, a **99.58% reduction**. The comparison uses the old file-count rule. It does not estimate a latency speedup. Both cleanup times above meet the 30-second limit.

## 6. AC-5 · Cross-engine input tests

`ReceiptMaintenanceTests.ChangeFile_RepeatedIdSurvivesReceiptCleanupAndCanonicalReopen` covers flat and nested input through canonical reopen, including the seventh fractional digit. `NestedHistoryTests` covers repeated keys and mixed groups. `test_nested_history.py` compares the complete JSON histories returned by pits and jpit for flat, nested, mixed-ID and overlapping input, normalizing only the UTC suffix.

## 7. AC-6 · Live CR091 soak

Engenho regression source `09d56d2` ran against isolated 4.7.7 candidates on Themba and Ixhiba, with `--verify-expiry --keep-artifacts`. A temporary launcher selected the staged binaries and checked versions and TestDataCloud. It retained Engenho’s gate logic and default duration. The later Mac timing fallback and Python ownership diagnostic wording were outside this Linux soak. The hosts read DropboxData timing directly. Ticket, pit sync, flag sync and buffer were 29, 13, 8 and 2 seconds respectively.

**All six gates passed** in run `8a23cec0-badf-4cf1-865f-33a45008bb9f`. The 705-second write phase logged 21 pits and 21 jpit successes, zero write errors and 27 reads. Measured flag propagation was 8.866 s and the 500 KB pit took 2.278 s. No read flags appeared. After expiry, both Master tickets were returned with zero conflict flags, unaccounted changes, retained changes, error events or routine events. The longer maintenance pass took **22.529 s**.

| Host | Exported acknowledged IDs | Direct canonical IDs | ChangeFiles / receipts | Provider conflict .pit names and SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Themba | 42/42 | 1,242 | 0 / 0 | None observed |
| Ixhiba | 42/42 | 1,242 | 0 / 0 | None observed |

Separate post-cleanup inventories of `CR100-b52a-V3/run-2026-12-12T05-24-09` found only `RegressionPit.pit` on each host. Both canonical files contained `Themba-pits-1`, occupied 573,852 bytes and had SHA-256 `9ad8aa93efb799955db46299bbf2cbccacf62269b09b4ab3d7b083b850f7de50`. The provider inventory supplements the Engenho receipt. Automatic conflict hashing in Engenho belongs to Rita.

Receipt on Nkosikazi — `~/temp/engenho_regression_pit_sync_1797054469379.json`, SHA-256 `1bba2290e7f845f25db0935016f0b2ceefb516cfd032e52ae3f82ff8502ef275`.

## 8. Test coverage and operational limits

- On Nkosikazi, the complete JsonPit.Tests Release run passed 272 tests with two skips. Both skipped cases require unattended SSH to Mzansi, which the test process could not establish. The separate CloudEffect run passed 15 with the same two skips.
- On Nkosikazi and Themba, umgodi-json pytest passed 260 tests on each machine. The one skip on each was the opt-in sequence suite (`RAIKEEP_RUN_SEQUENCE_SUITES`). The Mac run used four workers and took 171.79 seconds.
- Mac CLI parity passed 10 help screens, 13 shared options, 14 syntax cases and three directory exports. The release validator’s list and WWWA help checks, including both fixture seeds, passed independently. This is provider evidence ahead of coordinated validation.
- On Ixhiba’s Windows-mounted WSL drive, the isolated .NET cloud subset passed 13 of 14. The native watcher case failed twice. A separate notification probe also saw no filesystem event there. Operation-boundary recovery passed on that mount. Both the native watcher and operation-boundary tests passed on the Mac. Immediate recovery from a watcher event remains unverified on that WSL mount.
- The Mac tests read the configured timing file first. On access denial, the test process can request the same TestDataCloud file through Engenho at `127.0.0.1:4042/timing`. The readers check the active configuration path, provider, role, root, file path and presence before applying timing validation. This requires a running local daemon with file access. The Mac response matched the readings on both hosts. No timing values or provider mappings were overridden.

**Handoff to Adele** — Please review R1–R5 and AC-1–AC-6 against this evidence, including the WSL limitation. On acceptance, Nemo can run the coordinated documentation and validation pass with `engenho prepare 4.7.7` on Ingwe.
