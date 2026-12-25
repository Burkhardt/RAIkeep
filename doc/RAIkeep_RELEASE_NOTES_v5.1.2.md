# Release Notes: RAIkeep v5.1.2

## 1. CR116 Increment 1

Provider handover from Sebastian (7021) to RAI, Adele, Eliza and Alan for
`CR116_AOAIM_to_RAIkeep_Bitola_Type_Knowledge_ItemId_and_Raw_File_Access.md`.
This candidate delivers R1, R2 at recommendation severity and R5 Part 1.
See the [decision and migration guidance](DECISION_CR116_Direct_Pit_Access.md).

| Local candidate | Commit | Tests passed |
| --- | --- | ---: |
| Bitola | `1362b35` | 69 |
| RaiGuard including rail | `04ca065` | 175 analyzer and 55 CLI |
| Vikela | `7429c66` | 171 |

All 470 tests passed. No package version, tag or registry change is included.

## 2. Mandatory RAI025 (R1)

Recognizable direct pit access is an error in all three standalone tools.
The analyzers follow known filename endings through concatenation,
interpolation, common path joins and simple same-file bindings.
A dynamic directory can precede a known filename. A runtime-only suffix
is outside this guarantee. The analysis does not execute inspected code.

Bitola rejects ignore comments for RAI025. RaiGuard checks pragmas,
rail comments and exemption attributes without allowing them to silence
RAI025. Vikela rejects attempts to disable RAI025 through the CLI or
project configuration. Pylint now reports E9025. Use standalone checks
for enforcement because external lint hosts control plugin filtering.

## 3. Raw filesystem operations (R2)

Bitola reports directory operations as RAI001 and file operations as RAI002.
Recognizable pit access takes precedence. These new recommendations can be
exempted with a reason. They leave the warning gate green. The agreed target
for promotion to warning is the Bitola release adopted by Engenho v0.9.0
after consumer migration. The Lastro and Cava source directories are exempt
from RAI001, RAI002 and RAI025. RAI026 remains active.

| Engenho scan | RAI001 | RAI002 | Files affected | RAI025 | Warning gate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reproducible Git archive of `63a41b3` | 92 | 278 | 50 | 0 | 0 |
| Working tree at `63a41b3` including ongoing refactors | 101 | 303 | 57 | 0 | 0 |

Both scans ran `node bitola/dist/cli.js check --json --fail-on warning <src>`.
On the working tree the 951 measurements and all pre-existing diagnostics
matched installed Bitola 5.1.1. Counts can change as Engenho evolves.

## 4. Lastro gaps for Rita

`RaiPath.mkdir()` covers recursive creation. `TextFile.readAllText()` and
`TextFile.writeAllText()` cover ordinary synchronous UTF-8 snapshots.
`RaiFile.writeNewDurable()` is restricted to new files. Do not substitute
a synchronous or overwrite operation where async or exclusive behavior matters.

The working tree uses operations without an equivalent public Lastro API:

- Metadata and permissions including stat, lstat, chmod and chown.
- Directory enumeration, current directory and temporary files/directories.
- Removal, renaming, copying, hard links, symbolic links, readlink and realpath.
- Binary reads, general binary writes, open handles and asynchronous text I/O.

Review these gaps before raising severity. Preserve the optimistic ticket
and in-place write requirements for replicated storage.

## 5. C# ItemId and verification (R5 Part 1)

RaiGuard consults Roslyn type information when available. A known
non-string type rules out an ItemId match. Local initializers are followed
up to eight levels. Without semantic information, recognition stays name-based.

| CR116 acceptance | Result |
| --- | --- |
| 1–2 | C# renamed string IDs and unrelated collections verified. Type-aware TS checks deferred. |
| 3 | Passed. Both requested folded path forms fail even with Bitola ignore comments. |
| 4 | Deferred to the breaking ItemId contract. |
| 5 | Passed on both Engenho source scans. |
| 6 | Deferred with Lastro ItemId return types. |
| 7 | Passed in the rail CLI test including a twice-renamed ID. |
| 8 | Passed. rail JSON and Vikela report errors. Pylint E9025 verified. |
| 9 | Passed. Node ran the complete Bitola suite with Deno excluded from PATH. |

The RAI026 coordination check rejected all eight regressions and passed the
three provider scans. A negative Python fixture also exposed a false positive
on literal string replacement. Vikela now distinguishes that operation from
a filesystem swap. CLI style source parity passed.

## 6. Remaining scope

R3 Step 1, R4 and R6 remain for v5.2.0 planning. The breaking R3 Step 2
remains a major-version decision. R5 Part 2 requires a C# ItemId type.
This increment keeps TypeScript 5.9.3 and the existing text entry points.
No new caller-supplied compiler program or type diagnostics are introduced.
Requester acceptance and Engenho publication are pending.
