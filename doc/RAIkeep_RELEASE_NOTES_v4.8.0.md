# Release Notes: RAIkeep v4.8.0 — Revision preview, revocation and reinstatement

## 1. Provider decision

RAIkeep accepts [CR101 at AIA commit 0ccab11](https://github.com/Burkhardt/AIA/blob/0ccab11b03753775e2ecc15f4e3a169bd1a03365/doc/CR101_AIA_to_RAIkeep_Revision_What_If_Revocation_and_Reinstatement.md) as one release covering Stages A and B. Adele's formal acceptance is pending. This candidate includes RaiGuard [96fa017](https://github.com/Burkhardt/RaiGuard/commit/96fa0172f49d4761743afe8ac9ee9e3e38a0b196), which recognizes the four CR099 data and media roles under RAI021. No intermediate release is needed.

A caller can preview the effect of withdrawing a whole revision, record a ruling and reverse it on appeal. Later independent edits survive. The [public decision and migration guide](DECISION_Revision_Queries_and_Decisions.md) gives matching CLI, C# and Python examples, alternatives and caller impact.

## 2. Stage A · R1 and R2

- **R1** — `history --revisions --json` exposes each original fragment, its status and full `r1-` SHA-256 ID. The [shared byte vectors](../JsonPit/JsonPit.Tests/cr101-identity.json) define the identity contract. Existing business properties named RevisionId stay inside Fragment. Ordinary history keeps the array shape and excludes decisions.
- **R2** — Repeat `get --without <RevisionId>` within a single named pit. The detached APIs are `GetWithout` and `Preview` in C#, `get_without` and `preview` in Python. Both engines apply the inclusive time cutoff to revisions and decisions, exclude revoked and requested revisions, fold surviving fragments, then filter and select. Wrong-item, future and unavailable targets fail. An exact ID cannot take `--where` and `--wwwa` cannot take exclusions.

## 3. Stage B and public safeguards · R3 through R6

- **R3** — `revoke` and `reinstate` require the full target and a nonblank reason. They append an immutable decision with its own ID, action, item, target, UTC time and process identity. The returned status is Active or Revoked. Outcomes distinguish Wrote, PublishedAsChanges and Unchanged. Original fragments, including deletion markers, remain intact.
- **R4** — Audit retains superseded decisions. The latest UTC tick wins per target. Revocation wins a tie and ordinal DecisionId resolves the remainder. Replay can receive the decision before the target. The effective business timestamp continues to come from the surviving business history.
- **R5** — A versioned JsonPit/4.8 envelope surrounds the histories. Decisions share CR100 publication, replay and receipt accounting. Activation is explicit and requires Master. Existing pits need no rewrite for read-only use. See section 6 before enabling decisions.
- **R6** — `pits`, `jpit` and `umgodi` share the query and decision contract. RaiGuard and vikela flag submitting detached previews to Add under RAI011. This includes extracting an item from an indexed collection preview. The guard is static analysis and cannot guarantee detection through arbitrary external code.

## 4. Local and cross-engine evidence · AC-1 through AC-6

The [C# tests](../JsonPit/JsonPit.Tests/RevisionTests.cs), [Python tests](../umgodi-json/tests/test_cr101_revisions.py) and [three-CLI parity script](../tests/cr101/parity.py) cover the following cases.

| Criterion | Observed result |
| --- | --- |
| **AC-1** | Identical bytes and IDs across reordered keys, Unicode, nested nulls, numbers and equivalent offsets. Distinct changes at the same 100 ns instant remained separate. Legacy canonical plus flat and nested pending files replayed consistently. Ordinary business history stayed identical across rulings. |
| **AC-2** | With only record improvements retained, excluding lap 3 returned 81,430 ms. With all laps retained, the fastest remaining lap was 80,530 ms. |
| **AC-3** | Excluding the Zip change restored 8001 with the later Email. A subsequent assignment of 8003 still won. Nested property deletion, repeated exclusions, filtering and selection passed. |
| **AC-4** | Exact cutoff, invalid and wrong-item targets, missing history, sole revision, duplicate exclusions, deletion and recreation passed. Read-only previews retained live references and clean state. File sets, modification times and bytes were unchanged with zero flags or tickets. |
| **AC-5** | Inclusive queries at the two revisions, revocation and appeal yielded R1, R2, R1, R2. Both reasons, original IDs and business timestamps survived reopen. |
| **AC-6** | Blank reasons and decision IDs as targets were rejected. Duplicate action returned Unchanged. Reversed delivery, a ruling preceding its target, replay of the original and an exact-tick tie selected the same effective state. |

## 5. Distributed evidence · AC-7 and AC-8

**AC-7** — [Two-host probe](../tests/cr101/fork.py) on configured DropboxData, run `c39trial01`. Each isolated writer exited after two decisions, one with Master and one during cooldown. A competing canonical snapshot then removed both decisions. The opposite engine recovered them from two ChangeFiles, preserved the first receipt and retained both timestamps across another maintenance pass. Cleanup waited the full ten-minute grace plus five seconds. No test clock or shortened timing was used.

| Writer | Recovery peer | Cleanup | Pending changes and receipts |
| --- | --- | ---: | ---: |
| Themba · pits | Ixhiba · jpit | 12.72 s | 0 |
| Ixhiba · jpit | Themba · pits | 11.37 s | 0 |

Separate failure probes limited only the writer child after ticket acquisition. Both writers reported failure on oversized publication, left the original canonical bytes intact and issued no success result. The peer still saw both original items.

**AC-8** — Both installed 4.7.7 clients rejected get and seed against isolated enabled pits with exit 1. Canonical checksums remained unchanged. Activation without opt-in was refused. Each new engine activated a legacy pit and the other engine could read and reverse its ruling. An enabled 15-fragment Python history retained all rows, refused an explicit finite cap and rejected an unavailable target.

## 6. AC-9, release boundaries and handoff

**AC-9** — [Help and style checks](../scripts/test-cli-style.py) passed for 12 commands, 13 shared options, 14 syntax cases and three local directory exports. The parity script verified JSON results, exit 1 for invalid selectors, legacy history, both activation directions, effective searches and exports, and rejection of cross-pit exclusions. Static guard coverage is in [RaiGuard](../RaiGuard/tests/RaiGuard.Tests/PitMutationSemanticTests.cs) and [vikela](../vikela/tests/test_analysis.py).

On Nkosikazi, seven measured invocations per mode after warm-up alternated ordinary and hypothetical reads of a 100-fragment enabled history. Times include process startup. File names, modification times and contents remained identical across the ordinary and hypothetical queries. These medians describe one run, with no performance guarantee.

| CLI | Ordinary get | Exclude latest |
| --- | ---: | ---: |
| pits | 158.18 ms | 164.32 ms |
| jpit | 214.93 ms | 211.44 ms |
| umgodi | 208.36 ms | 212.48 ms |

**Regression scope.** Release builds with local sources passed 1,356 .NET tests across 11 assemblies using `Category!=CloudEffect`, including 261 JsonPit, 136 pits and 144 RaiGuard tests. Build-time analyzers were disabled for that run. The analyzer test suites ran directly, including 126 passing vikela cases. The final umgodi-json run passed 266 tests in 173.32 seconds with one opt-in sequence suite skipped because RAIKEEP_RUN_SEQUENCE_SUITES was unset. The dedicated CR101 parity script ran separately and passed. Two help assertions now recognize numbered badges for configured account names such as SyncRootData. No provider settings changed.

**Boundaries.** Both hosts independently confirmed the recovered decision IDs and zero pending files after cleanup. The initial candidate ran the timed fork. After input and retention checks were tightened, both hosts repeated final canonical verification with the updated binaries. The test covered installed 4.7.7 clients. Older builds and processes with an already-open pit require operational isolation. Python preserves the existing ordinary legacy retention default. Revision-aware CLI operations read unlimited retained history, and enabled pits reject finite retention. History already pruned by older writers cannot be restored.

**Handoff.** Adele is asked to accept R1–R6 and AC-1–AC-9 for one 4.8.0 release. Version coordination, release validation and publication remain with the release team after acceptance. Run `engenho prepare 4.8.0` before release. Back up and quiesce writers, isolate offline clients, complete `engenho provision all --release 4.8.0` and upgrade embedded AIA readers before setting `RAIKEEP_ENABLE_REVOCATIONS=1` on the first revocation. An enabled pit requires compatible clients thereafter. Rollback requires a coordinated restore and reconciliation of subsequent writes.
