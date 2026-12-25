# Release Notes: RAIkeep v5.1.1

## 1. Engenho findings (AC-5)

**252 new recommendations, zero new warnings or errors.** Bitola candidate
`046ee36` scanned 101 source files at Engenho `63a41b3d5b071ce50e8c7a8968cdf4a44abd2ea9`.
The warning gate passed. The existing 144 findings bring the total to 396.

| Requirement | Rule | Signal | Count |
| --- | --- | --- | ---: |
| R1 | RAI032 | Shell interpreter dispatch | 14 |
| R2 | RAI033 | Cohesive groups with shared state parameters | 2 |
| R3 | RAI034 | Sequential awaits worth reviewing | 32 |
| R4 | RAI035 | Blocking operations reachable from async functions | 112 |
| R5 | RAI036 | Empty catches without comments | 0 |
| R6 | RAI037 | Five or more positional parameters | 19 |
| R7 | RAI038 | Complex pipelines | 73 |
| | | **CR118 total** | **252** |

Provider handover from Sebastian (7021) to RAI and Eliza (7000) for
`CR118_AfricaStage_to_RAIkeep_Bitola_Semantic_Architecture_and_AntiPattern_Rules.md`.
This patch changes Bitola alone. Existing consumers keep their default thresholds and Matiz contract.

## 2. Where to start the review (R2, R4, AC-5)

**RAI033** found two clusters. In `cli/ui.ts:638`, 13 functions overlap
on `enabled`, `noLogo` and `version`. The two spinner classes in the same
file do not disqualify the group. In `cli/regression.ts`, four functions
share `node` and `pitDirRel`. Each group produced one suggestion. Review
whether these parameters represent state with a shared lifetime before
introducing a class.

**RAI035** found 49 blocking sites directly inside async functions and 63 in
synchronous helpers reached by one direct call. Each site counts once.
For example, `daemon/diagnostics.ts` calls `findBinary` from `testTool`.
Bitola flags the filesystem probe and command execution at
`daemon/capabilities.ts:89` and `:93`. Review cold startup and cached paths
separately from frequent request handling before considering a severity change.

The CLI resolves relative imports among supplied sources. Browser callers can
pass multiple buffers to `analyzeFiles([{ file, source }, ...])`. Single-buffer
analysis sees only that buffer. Calls through dynamic dispatch or deeper
helper chains can escape detection. No dependency is fetched or executed.

## 3. Rule boundaries (R1–R7, AC-1)

All seven rules emit `recommendation` in the library, CLI JSON and terminal.

- RAI032 checks literal shell names in Deno commands and object dispatch,
  including `DeployApp.ts:579`, `:819` and `:839`.
- RAI033 requires four top-level functions sharing a pair of meaningful
  parameter names. It merges overlapping groups and excludes trivial names.
- RAI034 flags a loop once. It skips loops with early exits and recognizes
  loop-carried state through local initializers and assignments. The repository loop in
  `PrepareRelease.ts:438` merits review. Preserve transaction ordering,
  cloud propagation time, push order and service limits. No automatic
  parallelization is proposed.
- RAI035 covers synchronous Deno APIs and command output in async code
  and statically resolved direct helpers.
- RAI036 found zero qualifying blocks. An independent AST count found
  185 statement-free catches, all containing comments. Text inside embedded
  scripts is outside the host parser. A comment alone does not establish
  that ignoring an error is safe.
- RAI037 excludes TypeScript's `this` parameter and signatures without bodies.
- RAI038 uses existing measurements and emits once above 25 branches or at
  three or more stage banners, including when both conditions hold.

## 4. Compatibility (R8–R9, AC-3, AC-6)

All 803 Matiz measurement records matched installed Bitola 5.1.0 exactly,
including order and the fields `name`, `line`, `endLine`, `lines`, `depth`,
`branches` and `stages`. The original diagnostics also matched exactly
(RAI027 72, RAI028 27, RAI029 8, RAI030 37).

The new rules skip generated filenames and headers recognized by CR115.
Use `// bitola-ignore RAI034: ordered transaction` or
`// bitola-ignore RAI034 -- ordered transaction` above the reported line.
A reason is mandatory. Existing gates retain their
[CR115 semantics](DECISION_CR115_Bitola_Severity_and_Measurements.md).

RAI032–038 keep language-neutral meanings for future rail and vikela work.
They do not overlap CR116's RAI001, RAI002 or RAI024–026. CR116's
non-type-dependent changes were absent from this baseline. Coordinate
their integration separately and rerun the gate on the combined candidate.

## 5. Verification (AC-2, AC-4)

From the RAIkeep checkout, with the local Bitola build:

```sh
(cd bitola && npm test)
node bitola/dist/cli.js check --json --fail-on warning ../Engenho/src
node bitola/dist/cli.js check --json --fail-on recommendation ../Engenho/src
```

- 55 tests passed with zero skips or failures, including 20 CR118 tests.
  The browser bundle also passed an isolated VM smoke test. The three-engine
  RAI026 check rejected eight regressions and passed all provider scans.
- Engenho exited 0 at warning and 1 at recommendation. Both returned
  the same 396 diagnostics. The stricter threshold blocks advisory findings.
- Additional checks passed the warning gate on `africastage-web/src`
  (AfricaStage `b6fa820`). On AOAIM `ce67914`, scanning `aoaim-web/app`,
  `components` and `lib` exited 1 on both versions. The six existing RAI024
  warnings matched exactly in `VideoLab.tsx` (378, 2531), `lib/media.ts`
  (179, 180, 232) and `lib/useVideoBake.ts` (216). The wider goal of a
  green AOAIM warning gate still requires consumer changes.

## 6. Acceptance and publication (AC-7)

Eliza accepted AC-1 through AC-6 on candidate `577fadb`. The requested
RAI034 follow-up was checked against that build on the same Engenho snapshot.
Only the recommendation at `src/config/item_tree.ts:319` disappeared. The
ordered `ensureDirCaseAware` loop can keep its iterative form. All 803
measurements and all other diagnostics were unchanged. AC-7 remains open for
publication. The tested local build retains the 5.1.0 version stamp until
Engenho coordinates 5.1.1. No push, tag, version bump or publication was
performed by the provider.
