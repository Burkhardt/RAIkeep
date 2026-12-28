# Release Notes: RAIkeep v5.2.0

## 1. Provider scope and status

Local candidate based on 5.1.3. CR119 AC-4 remains open on aoaim-web. Awaiting review by RAI, Eliza and Adele.

- CR119_AfricaStage_to_RAIkeep_Bitola_Structural_Hygiene_Antipattern_Rules_and_Tier2_Cookbook.md
- CR116_AOAIM_to_RAIkeep_Bitola_Type_Knowledge_ItemId_and_Raw_File_Access.md, Increment 2

## 2. Item identities and project analysis

CR116 R3 Step 1 adds a branded ItemId and factory to Lastro. Tree, filename and Cava identity outputs carry the brand. Callers can still pass strings. No persisted format changes. Step 2 input restrictions and acceptance check 4 remain deferred.

R4 provides analyzeProgram for editor programs and analyzeFiles for source collections. Checks 1 and 2 cover inferred aliases, including an ID renamed twice, and unrelated arrays. Check 6 compiled a sample with both Lastro 5.1.0 and the candidate. R6 shares TypeScript 6.0.3 through a peer dependency and compiler.ts. Rule code still uses the current AST API. TypeScript 7 compatibility is untested. R7 and check 9 retain Node operation without Deno and the separate lint plugin. Checks 3, 7 and 8 carry forward Increment 1 guardrails. C# and Python were unchanged and their suites were not repeated. Check 5 passed on Engenho with text fallback.

See the [CLI and editor decision](DECISION_CR116_CR119_Bitola_Project_Checks.md) for mode, fallback and migration.

## 3. CR119 recommendations and observed counts

AC-1, AC-5 and AC-6 cover the following ten distinct IDs. Each is a recommendation. Counts are diagnostics from one check per workspace.

| Requirement | Rule | Signal | Engenho/src | aoaim-web | africastage-web |
|---|---|---|---:|---:|---:|
| R1 | RAI039 | Repeated string lists | 50 | 11 | 3 |
| R2 | RAI040 | Procedural state monoliths | 7 | 0 | 0 |
| R3 | RAI041 | Inline versions and hosts | 12 | 3 | 0 |
| R4 | RAI042 | Static catalogs | 2 | 2 | 1 |
| R5 | RAI043 | Exports without observed consumers | 206 | 162 | 40 |
| R6 | RAI044 | Redundant defaults | 4 | 5 | 0 |
| R7 | RAI045 | Fragile command or JSON5 parsing | 0 | 0 | 0 |
| R8 | RAI046 | Embedded scripts | 0 | 0 | 0 |
| R9 | RAI047 | Unchecked subprocess or silent poll exhaustion | 1 | 0 | 0 |
| R10 | RAI048 | Dynamic regex or secret fallback | 2 | 4 | 0 |

RAI043 accounts for 408 findings. Framework entry points, dynamic use and consumers outside the scan require review. Audit public exports and tune detection before considering promotion. Never delete code solely on this signal.

## 4. Tests and measurement contract

AC-2 and AC-3 passed. Node tests with Deno absent from PATH passed 10 Lastro, 18 Cava and 96 Bitola, with zero skips. Bitola tests include positive and negative fixtures, workspace exports, typed aliases and generated files. R11 retains both reasoned ignore syntaxes, generated-file exemptions and Matiz fields name, line, endLine, lines, depth, branches and stages even with no diagnostics. The prior and candidate aoaim-web measurement arrays matched exactly. RAI025 remains mandatory.

## 5. AC-4 consumer handoff

Run node bitola/dist/cli.js check --json --fail-on warning separately on each path from the umbrella after building the candidate.

| Working snapshot | Mode | Measurements | Exit |
|---|---|---:|---:|
| Engenho/src 74dbc1d | text, Deno mappings require host resolution | 2064 | 0 |
| AOAIM/aoaim-web 82ee855 with local changes | typed | 1160 | 1 |
| AfricaStage/africastage-web 36ee855 | typed | 335 | 0 |

Alan should review six RAI024 warnings in aoaim-web. The previous analyzer reproduced all six on the same source excluding build outputs. See components/media/VideoLab.tsx lines 378 and 2531, lib/media.ts lines 179, 180 and 232, and lib/useVideoBake.ts line 216. Replace manual identity slicing and validation with shared framework operations where applicable. Review display-only uses individually. No consumer code or policy was changed. Rerun the warning gate after remediation. AC-4 requires all three exits to be zero.

## 6. Guidance and follow-up

R12 and AC-7 deliver the [six Tier 2 examples for Cize and Yebo](CR119_Tier2_Cookbook.md). Publication awaits RAI's Engenho run.

CR123 R2 and R3 are scheduled for 5.2.1. Promote, replace and single-preset cleanup follow CR022. Writes update in place, truncate and verify the result. Replicas converge eventually with no atomic cross-replica isolation guarantee. Flat media cloud routing will cover iorg and Lastro.
