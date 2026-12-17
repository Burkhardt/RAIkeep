# Release Notes: RAIkeep v4.9.0 candidate

Provider report for [AIA CR102](https://github.com/Burkhardt/AIA/blob/b7a6a64/doc/CR102_AIA_to_RAIkeep_ItemTree_Resolver_and_Bitola_TypeScript_Guard.md),
accepted at `dc2b069` with clarifications at `b7a6a64` and the [npm scope amendment](https://github.com/Burkhardt/AIA/commit/092b5cd) at `092b5cd`. **Under verification.**
The [CLI decision](DECISION_CR102_Native_TypeScript.md) describes migration,
the two new executables and why the proposed resolver subprocess was dropped.

## 1. Lastro naming and storage identity

**R1–R2, AC-1.** Native TypeScript handles parsing, composition, rendition
paths and read-only ambiguity checks. An explicit storage ID stays separate
from the filename fields. The shared fixture checks eight directory cases,
seven filenames and six invalid IDs. C# and TypeScript exercise NFC, NFD,
multi-codepoint graphemes, album sidecars, dotted IDs and structured media.
For Show_201 the C# test compares two possible homes and Lastro reports
ambiguity. No directory relocation is implied.

## 2. Lastro paths and configuration

**R1–R2, AC-2.** Lastro exports Os, RaiBasePath, RaiPath, RaiRelPath,
ItemTreePath, RaiFile, TextFile, ItemTreeTextFile, ImageFile and ImageTreeFile.
CR099 recognizes legacy LiveCloud only in the absence of LiveDataCloud.
Neither test role defaults to live. Tests read the active configuration.
Exclusive creation flushes the new file. Replicated pit and flag writes use
TextFile.writeInPlace to preserve file identity. Tests verify collision refusal and preservation
of the old snapshot on failure. Four Lastro tests passed on Node.

## 3. Cava persistence

**R3, AC-3.** Native JsonPitBase, Pit, PitFile, PitItem, PitItems, PitSaveResult
and PitTiming support sparse writes, read-only queries, revision decisions
and maintenance. Cava implements all twelve command names documented by pits.
The [interface decision](DECISION_CR102_Native_TypeScript.md#shared-cli-presentation-and-command-compatibility)
covers aliases, the two meanings of -e and migration for scripted callers. No external pit executable runs inside the engine.

Seven engine tests passed on both Node and Deno. They cover identity vectors,
sparse edits, detached reads, historical projection, nested history, competing
master evidence, a disappearing canonical file and 1,200 changes in five
batches. Expired receipt timestamps in a disposable local fixture exercise
cleanup logic. Actual elapsed grace and cloud ticket behavior remain open.
The local three-writer test checks replay through all four CLI entry points.

### Local command contract

The [quartet patch decision and runnable regression](CR102_Quartet_Seed_and_Strict_Patch.md)
show why strict seed targets one pit. The [migration notes](DECISION_CR102_Native_TypeScript.md#command-validation-and-audit-retention)
cover Python option parsing, missing deletes, event archival and clean JSON export.
Release validation runs the [twelve-command suite](../tests/cr102/test_cli_contract.py)
against pits, umgodi, jpit and cava using separate local roots. It checks
successful writes, rejected operations, projected reads and archive recovery.
This suite does not exercise live cloud propagation.

### Required CLI checks

Lastro supplies CliHelpStyle to Cava and Bitola. Release validation now
requires the Node suites, ANSI comparison with OsLib, matching redirected
help for all twelve commands and the top-level screen, thirteen shared
options, three export fixtures and local cross-engine behavior. The local
checks passed, including fourteen syntax cases, a Bitola stdin check in
the compiled macOS binary, and Cava ZIP archive replay by all four CLIs.
The published bootstrap packages predate this interface. Live cloud
maintenance, unusual legacy files and other binary targets remain unverified.

The [local CLI contract](DECISION_CR102_Native_TypeScript.md#repeat-writes-and-local-command-results)
has matching C#, Python and TypeScript regression cases. Cava now suppresses
an identical latest fragment on repeat seed and reports written and unchanged
counts. A missing grep target fails. An existing pit with no matches returns
an empty array. Local bundled listings identify the directory in all engines.
The tests also cover scalar reads, invalid query combinations, unsupported
list output, history length and deletion. Both Python entry points run the case.

## 4. Cross-engine recovery

**R5, AC-4 remains open.** Run `.release-venv/bin/python tests/cr102/parity.py`
after building Release pits and the npm packages. Cava, pits and jpit wrote
one shared local pit. All four CLI entry points agreed on projection, audit
history, revision exclusion, revocation and reinstatement. First activation
was refused without opt-in. Flat and nested A1, B1, A2 ChangeFiles preserved
both A revisions, including the earlier time projection. Directory contents
and bytes were unchanged by reads.

[Rita's Engenho handoff](PROMPT_RITA_CR102_Cava_Recovery.md) specifies the
Themba ↔ Ixhiba evidence on DropboxData. Receipt
`engenho_regression_pit_sync_1797473033701.json` for build `945c198` passed
all six CR091 gates, with 19/19 acknowledged writes converged, maintenance
in 16.417 seconds and zero pending changes or receipts after expiry.
The overall run failed because Ixhiba-cava-3 reported EACCES removing
`.cava-claim`. Keep the original run for diagnosis.

[Optimistic ticket arbitration](DECISION_CR102_Native_TypeScript.md#optimistic-ticket-arbitration)
supersedes the proposed TempDir workaround. Cava and Python no longer
create or unlink auxiliary claim files. C# no longer takes a named claim
mutex. Cava writes the ticket, process flag and pit in place. Tests cover
stale auxiliary files, changed ownership, competing copies and preservation
of file identity. Lastro passed 4 Node tests, Cava passed 17 Node and 10
Deno tests, and JsonPit passed 48 MasterTicketTests. AC-4 remains open
until a fresh Engenho run passes with zero write errors and post-grace
canonical verification.

## 5. Bitola, RaiGuard and Vikela

**R4, AC-5–AC-7.** Bitola exposes a Deno lint plugin and a standalone
checker. RAI024 warns on ItemTree surgery. RAI025 covers recognizable direct
pit access in all three languages. Exceptions need a local, reviewed reason.
Use the standalone threshold during E1–E6 migration.

**RAI026 is an error in rail, Vikela and Bitola.** The
[optimistic ticket policy](DECISION_CR102_Native_TypeScript.md#optimistic-ticket-arbitration)
also applies to the provider implementations. The
[release check](../scripts/check-pit-coordination.py) requires each candidate CLI
to reject known violations before scanning JsonPit, umgodi and Cava.
RaiGuard checks the JsonPit assembly too. The Pylint code is E9026,
the Deno lint rule is bitola/rai026 and the Monaco rule ID is RAI026.

RAI026 complements RAI019 ticket lifecycle checks and RAI011 detached
item checks. It recognizes common lock calls, auxiliary claim names,
path bindings and staged file replacement. Review wrappers, indirect
calls and dynamically generated names manually. No automatic fix is safe.

Working-tree tests passed for Bitola (23), rail and RaiGuard (223), Vikela
(155) and the Python filesystem boundary (3). The earlier macOS arm64
binary check verified Monaco JSON output. The new rule was checked via
the Node stdin interface, Deno lint and Pylint. The repository-wide Python
scan still fails with 121 other findings, including 113 in the legacy
JsonPit.Python tree, two in inqaba tests and six in parity fixtures.
No RAI026 finding remains.

## 6. Packaging and outstanding release work

**R6, AC-8 remains open.** The manifest lists 16 packages.
The public npm packages are `@raikeep/lastro`, `@raikeep/cava-json` and
`@raikeep/bitola`. Cava and Bitola depend on the matching scoped Lastro version.
Use scoped imports and retain the existing `cava` and `bitola` commands.
Working public preview archives use `0.0.0-bootstrap.0` separately from the
release. An offline installation verified filename parsing, local pit save
and reopen, both CLI versions and Bitola stdin diagnostics. The original
metadata-only archives are withdrawn from the publishing instructions. Run
`python3 tests/cr102/packaging.py` for badge, version, dependency and
workflow checks. The three candidate npm packs installed together offline
and both executables reported 4.9.0. The SVG assets stay in GitHub.
The initial public commits below predate the local CLI changes.
All nine GitHub-hosted SVGs match the local files. The umbrella submodule
pointers require coordinated publication. No consumer repository was changed.

| Component | GitHub commit | Candidate |
| --- | --- | --- |
| Lastro | [5dd97a9](https://github.com/Burkhardt/lastro/commit/5dd97a9fe9e5e4e9b786ec796a5eedb511c11de2) | 4.9.0 |
| Cava | [6f02880](https://github.com/Burkhardt/cava-json/commit/6f02880faf39169bca30aa156f8f525445abbc42) | 4.9.0 |
| Bitola | [ef9d61b](https://github.com/Burkhardt/bitola/commit/ef9d61b6653838312e94437dacdb8d31ff87467f) | 4.9.0 |

On December 16, npm reported no pending stages. All three public bootstrap
checksums matched the tested archives. A fresh registry install with
`@bootstrap` verified both CLI versions. During this check `latest` still
resolved to npm's `0.0.0-stage` placeholder. Use the explicit preview tag
until the coordinated release. The updated READMEs ship with the next pack.

Before release, verify [Trusted Publishing](CR102_NPM_SETUP.md), the GitHub
binary matrix and Engenho dispatch and indexing. Lastro must precede Cava.
Coordinate the other 13 version bumps from 4.8.0 and full release validation
with Nemo after acceptance. No 4.9.0 release tag or final acceptance is claimed.

### Local regression evidence

| Scope | Passed | Skipped | Failed |
| --- | ---: | ---: | ---: |
| .NET Release, 11 projects excluding CloudEffect, Integration and SSH | 1,379 | 0 | 0 |
| inqaba | 31 | 0 | 0 |
| umgodi-json, four workers | 273 | 1 | 0 |
| vikela | 145 | 0 | 0 |
| Node, three packages | 30 | 0 | 0 |
| Deno, same Cava engine tests | 7 | 0 | 0 |

The Python sequence suite requires explicit opt-in. It was skipped.
The .NET count already includes the 215 analyzer and rail tests. Two existing
RAI015 warnings remain in OsLib CloudRoleTests. Bitola found no violations
in the three TypeScript package source directories.

### Local CLI verification

The local contract run passed 59 tests and 16 subtests across the three
engines. The dedicated strict-patch example uses four existing IDs, one
per pit. The [timing decision](DECISION_CR102_Native_TypeScript.md#local-ticket-timing)
documents process cooldown and the limits of the concurrency coverage.
The same 50-test subset with six workers took 162.11 seconds before the
Python local-wait correction and 10.16 seconds afterward on this host.
