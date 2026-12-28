# Release Notes: RAIkeep v5.2.0

## 1. Provider scope and status

Local candidate based on 5.1.3. Adele conditionally accepted CR119 AC-4 on the combined candidate. The pre-release condition is met. Confirmation against published packages remains mandatory.

- CR119_AfricaStage_to_RAIkeep_Bitola_Structural_Hygiene_Antipattern_Rules_and_Tier2_Cookbook.md
- CR116_AOAIM_to_RAIkeep_Bitola_Type_Knowledge_ItemId_and_Raw_File_Access.md, Increment 2

## 2. Item identities and project analysis

CR116 R3 Step 1 adds a branded ItemId and factory to Lastro. Tree, filename and Cava identity outputs carry the brand. Callers can still pass strings. No persisted format changes. Step 2 input restrictions and acceptance check 4 remain deferred.

R4 provides analyzeProgram for editor programs and analyzeFiles for source collections. Checks 1 and 2 cover inferred aliases, including an ID renamed twice, and unrelated arrays. Check 6 compiled a sample with both Lastro 5.1.0 and the candidate. R6 shares TypeScript 6.0.3 through a peer dependency and compiler.ts. Rule code still uses the current AST API. TypeScript 7 compatibility is untested. R7 and check 9 retain Node operation without Deno and the separate lint plugin. Checks 3, 7 and 8 carry forward Increment 1 guardrails. C# and Python were unchanged and their suites were not repeated. Check 5 passed on Engenho with text fallback.

See the [CLI and editor decision](https://github.com/Burkhardt/RAIkeep/blob/main/doc/DECISION_CR116_CR119_Bitola_Project_Checks.md) for mode, fallback and migration.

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

The table below records the original baseline. Run node bitola/dist/cli.js check --json --fail-on warning separately on each path from the umbrella after building the candidate.

| Working snapshot | Mode | Measurements | Exit |
|---|---|---:|---:|
| Engenho/src 74dbc1d | text, Deno mappings require host resolution | 2064 | 0 |
| AOAIM/aoaim-web 82ee855 with local changes | typed | 1160 | 1 |
| AfricaStage/africastage-web 36ee855 | typed | 335 | 0 |

The previous analyzer reproduced the same six RAI024 warnings. Alan corrected the three display messages in f0d5e8a. Lastro now exposes @raikeep/lastro/naming with the same functions and ItemId type as the root, allowing browser code to use the canonical hierarchy and filenames. A regression test follows imports and re-exports. The internal storage-aware parser remains private. The package dry run included both naming modules and declarations.

### Conditional acceptance and pre-release evidence

Adele (7010) conditionally accepted the combined provider and consumer baseline with 1,162 measurements. Alan (7012) then retired the eligibility restriction at AOAIM 2557355. Existing masters in an ImageTree are eligible regardless of number. Finished renditions and unfiled uploads remain ineligible. Allocation of new Show videos still starts at 200. Lastro has no application-specific eligibility rules.

Alan's updated evidence and patch are in AOAIM 9691c26, doc/PROMPT_ALAN_TO_ADELE_AND_SEBASTIAN_CR119_AC4_EVIDENCE.md and doc/CR119_aoaim-web_canonical_naming.patch. Alan reports 727 passing tests, successful TypeScript and production builds and no suppressions. The provider independently applied that patch in an isolated archive and verified the typed gate exited 0 with 275 recommendations, zero warnings or errors and 1,166 measurements. All 89 focused media and VideoLab tests and TypeScript compilation passed. No live bake or playback was exercised. Provider suites passed 12 Lastro, 18 Cava and 96 Bitola tests.

### Mandatory confirmation after publication

Alan installs both published 5.2.0 packages, updates the lockfile, integrates the consumer patch and repeats tests, TypeScript and production build. Sebastian then repeats bitola check --fail-on warning on Engenho/src, aoaim-web and africastage-web using the published analyzer. Adele records the results. Any regression reopens AC-4.

## 6. Guidance and follow-up

R12 and AC-7 deliver the [six Tier 2 examples for Cize and Yebo](https://github.com/Burkhardt/RAIkeep/blob/main/doc/CR119_Tier2_Cookbook.md). Publication awaits RAI's Engenho run.

Python guardrails now run during validation. Four local fixture setups use the Pit API. The remaining twelve raw snapshot and fork operations must produce the exact expected RAI025 diagnostics. Extra and missing findings fail the gate.

CR123 R2 and R3 are scheduled for 5.2.1. Promote, replace and single-preset cleanup follow CR022. Writes update in place, truncate and verify the result. Replicas converge eventually with no atomic cross-replica isolation guarantee. Flat media cloud routing will cover iorg and Lastro.
