# Release Notes: RAIkeep v5.2.2

## 1. Scope and compatibility

Local provider candidate for Vasco and Adele. [CR124 as approved at 88d6911](https://github.com/Burkhardt/AOAIM/blob/88d6911/doc/CR124_AOAIM_to_RAIkeep_Explicit_Deletion_and_Null_Properties.md) supersedes the withdrawn draft, removed in umbrella commit `7c711e8`. This candidate also covers [Vasco’s three loss reports](https://github.com/Burkhardt/AOAIM/blob/main/doc/PROMPT_VASCO_TO_SEBASTIAN_CR124_AND_LOST_VALUES.md).

**Caller behavior changes.** Null properties now fail public writes. Migrate callers before adopting the packages. Existing history and revision identifiers need no conversion. See the [API and CLI decision, migration examples and consumer audit](DECISION_CR124_Explicit_Deletion_and_Migration.md).

## 2. R1 and R2 · AC-1 and AC-2

JsonPit, umgodi-json and cava-json use byte-identical cr124.json fixtures. The native suites cover School introduction and update separately, the valid pair, mixed and nested nulls, deletion, raw removal, detached tombstones and nullable input. C# exercises both the anonymous payload and default-null DTO. Zero, false, empty text, lists, objects and nulls inside array data remain legal.

The four CLI names validate input before applying it. The single and grouped invalid-final-row tests check the diagnostic path and compare the destination snapshot. Rejected live edits restore accepted state. Cava checks direct assignments at flush. Validation cannot make multiple successful operations a distributed transaction.

## 3. R3 and R4 · AC-3 and AC-4

The [consumer guarantees](AIA_CONSUMER_GUARANTEES.md) now require a sparse nested deletion on the live item (G05) and independent set and delete revisions (G07). No combined overload. A literal dotted key and a nested path are distinct. CR015 §3.1 now links to the approved public contract.

- [Local parity](../tests/cr102/parity.py) passed. Each of pits, jpit and cava seeded a fresh local Pit, deleted SchoolName and then Who.A. All four readers including umgodi agreed on the full item and revision history after every step. Who.B survived. Each deletion fragment contained just its target and metadata.
- Historical single and batched ChangeFiles retained tombstone semantics. All readers agreed on the prior projection, current projection and revision exclusion. The [CLI contract](../tests/cr102/test_cli_contract.py) independently revoked and reinstated the set and deletion.
- No live timing run. Rita owns the Engenho runner.

## 4. Supplemental data-loss corrections

- Cava extendWith merges nested votes. After save and reopen, updating p1.Accepted preserves p1.Rejected and p2. Whole-value assignment deliberately replaces the assigned subtree across all three engines.
- Cava validates toJSON output, including Date as ISO UTC text. It refuses unsupported classes, Map, Set and undefined with a path. Previously accepted data survives rejection.
- JsonPit SetProperty(object) and PitItem(id, object) preserve ISO 8601 offsets on reopen. Python coverage includes ISO text and rejection of unsupported object and set patches. The candidate does not repair previously stored values.

## 5. R5 · AC-5

RAI049 is an error in RaiGuard and rail, Vikela and Pylint (E9049), and Bitola and its lint plugin. Tests include positive cases, array data, valid deletion and unrelated calls. Static analysis covers recognizable expressions. Runtime validation remains necessary.

Candidate scans counted RAI049 only. Rail found zero in AOAIM and one in AfricaStage, at AfricaStage.Api.Tests/PitMutationSemanticsTests.cs line 140. Sipho needs to replace the old null-clears-Namespace assertion. Rail warned of unresolved compilation context, so retain Vasco’s caller inventory. Bitola found zero in Engenho/src, aoaim-web and africastage-web/src. Vikela found zero in the tracked Python files inspected in AOAIM (1), AfricaStage (7) and umgodi-json (59). Engenho had no tracked Python files.

## 6. R6 · AC-6 evidence and handover

| Local component | Commit | Passed |
| --- | --- | ---: |
| JsonPit | f18caa5 | 271 |
| PitSeeder | a290bbc | 137 |
| umgodi-json | 1a3c476, then a340025 | 283 before follow-up, 5 focused tests after |
| cava-json | 0b1068e | 22 |
| RaiGuard and rail | 1796d19 | 176 + 56 |
| Vikela | e1d214e | 181 |
| Bitola | aa21255 | 97 |

The CLI contract and quartet suite passed 63 tests with 16 subtests. RAI026 passed all three engines and caught the eight negative controls. CLI style synchronization passed.

**Scope and skips.** One Python test was skipped. The opt-in sequence suite is destructive and cloud-backed, and its C# side would invoke installed pits 5.2.0. The local parity test used the candidate Debug pits, checkout Python modules and built Cava instead. JsonPit and PitSeeder counts exclude Cloud and CloudEffect categories. No fleet or release operations were performed.

Vasco and Adele [accepted CR124 and the three loss fixes](https://github.com/Burkhardt/AOAIM/blob/e0a1fdc/doc/CR124_Accepted_Explicit_Deletion_and_Null_Properties_v5_2_2.md) at umbrella commit `890b3a8`. Their requested Python follow-up verifies that rejected raw removals report `Who.A` and `Deep.B.C` and preserve the accepted state. No repeat acceptance was requested.

Two static checks remain for a later release. Rail does not yet diagnose a live bucket's `Remove("A")` and Bitola does not yet diagnose `delete item.F`. Runtime enforcement applies to both. Consumer owners should complete the migrations in the decision before adoption. RAI controls the release through Engenho.
