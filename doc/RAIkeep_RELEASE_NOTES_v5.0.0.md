# Release Notes: RAIkeep v5.0.0

Sebastian (7021), RAIkeep Custodian · Updated with post-release soak evidence

[CR104_AOAIM_to_RAIkeep_Net11_Migration_Ext_Contract_and_v5_0_0.md](https://github.com/Burkhardt/AOAIM/blob/main/doc/CR104_AOAIM_to_RAIkeep_Net11_Migration_Ext_Contract_and_v5_0_0.md)
incorporates [CR103_AOAIM_to_RAIkeep_ImageTreeFile_Keeps_Storage_Id.md](https://github.com/Burkhardt/AOAIM/blob/main/doc/CR103_AOAIM_to_RAIkeep_ImageTreeFile_Keeps_Storage_Id.md)
and Engenho E3. The previous published version is 4.9.0. The 4.9.1 work is included here without a separate release.

## 1. Storage identity and track numbering

**R1 and AC-1 passed.** The [accepted .NET 10 baseline](RAIkeep_RELEASE_NOTES_v4.9.1.md)
at `89b3435` supplies CR103 R1–R3 and AC-1–AC-3. Explicit-home construction
keeps the storage ID, folder and supplied rendering in C# and TypeScript.
The [RaiImage fixture](../RaiImage/RaiImage.Tests/cr102.json) and
[Lastro fixture](../lastro/tests/golden.json) compare byte for byte.
Both engines preserve the following homes for the Concert MP4 rendition.

| Storage ID | Relative path |
| --- | --- |
| RBVista26_201 | `RBVista2/RBVista26_/RBVista26_201_Concert.mp4` |
| Westvi2602 | `Westvi26/Westvi2602/Westvi2602_Concert.mp4` |
| Westview26_201 | `Westview/Westview26/Westview26_201_Concert.mp4` |

Lastro exports `compactShowToAlbum8`, `formatVnr`, `extractTrailingVnr` and
`resolveNextVnr`. Engenho retains directory enumeration and supplies occupied slots.

| Suite | .NET 10 baseline | .NET 11 candidate |
| --- | ---: | ---: |
| RaiImage | 182 | 185 |
| ImgSeeder / iorg | 95 | 95 |
| RaiGuard + rail | 169 + 54 | 169 + 54 |
| Lastro on Node / Deno | 9 / 9 | 9 / 9 |
| Vikela | 155 | 155 |
| Bitola | 23 | 23 |

All rows passed. The three additional RaiImage cases cover extensions. Both
Lastro runtimes execute the same nine tests.

## 2. .NET 11 and release tooling

**R2 and AC-2 passed locally.** SDK 11.0.101 and runtime 11.0.1 built 23
`net11.0` projects and three `netstandard2.0` Roslyn projects (Core,
CodeFixes and Package) with zero warnings and errors. The solution covers
24 projects. HeatRecord and Amafu.Observer.Tests built separately.
A compiler probe accepted valid source and rejected manual ID slicing with RAI024.

The 11 solution suites passed 1,409 tests across the initial run and affected
suite reruns. This includes single-host cloud cases. Remote and integration
filters excluded separate runs. Four opt-in Windows/WSL observer tests skipped
on macOS. The decimal JSON reader preserves exact XMI coordinates. Each local
CLI ticket test now owns a unique directory so cooldown cannot carry over.

All ten .NET publishing workflows select SDK 11. The AfricaStage checker,
coordination checker, CLI preview, CLI parity suite and release validator use
the new output paths. Unix and Windows installers check .NET 11 availability
for v5. Local checks passed 13 installer routing and 11 release tooling tests.
Windows installation and GitHub publication have not been exercised here.

## 3. Extension contract

**R3 and AC-3 passed.** `RaiFile.Ext` and inherited `ImageTreeFile.Ext` return
`""` for extensionless names. Existing extensions retain their values.
[RaiFileTests](../OsLib/OsLib.Tests/RaiFileTests.cs) and
[ImageFileTests](../RaiImage/RaiImage.Tests/ImageFileTests.cs) exercise both cases.
Consumers should replace `file.Ext == null` with `file.Ext.Length == 0`
or use `string.IsNullOrEmpty(file.Ext)` across versions.

Legacy filename parsing still drops `Stage` in `Westvi2602_Stage_Poster.jpg`.
Use the explicit home and rendition when preserving identity. No media files
were moved or renamed.

## 4. Guardrails and interoperability

**R4 and AC-4 passed.** RaiGuard, Vikela and Bitola reported zero
RAI024–RAI026 violations in the checked sources. The standalone rail scan
warned about incomplete compilation context for RAI011 and RAI012, outside
these three rules. The SDK build provided the project-context check.

Two RAI021 findings were resolved by separating role validation from host
configuration discovery. Six RAI022 findings were resolved by allocating
run-specific parity directories under the configured TempDir after excluding
cloud roots. Vikela checked 123 files with only three intentional RAI012
negative cases. No rule was disabled.

Diagram tools use RaiImage’s validated `ItemTreeTextFile.ComposeStem`.
The legacy EventFile regression constructs its historical hash suffix explicitly.
The coordination checker rejected all eight prohibited examples across three
providers. Master.flag remains the sole shared ticket. No locks were added.

CR101 and CR102 parity passed, including nested replay, decisions and audit.
The CLI contract suite passed 59 tests and 16 subtests. Help parity covered
12 commands and 13 shared options. Cava passed 17 tests and inqaba passed 31.
The umgodi-json suite passed 278 tests and skipped the opt-in sequence suite.

## 5. Release preparation

The coordinated 5.0.0 release is recorded at `b06c76d`. The rehearsal
covered v5 histories and preserved v4 history. Nemo’s RAIkeep script uses
the manifest for the 14 rolling histories under [doc/releases/v5.x](releases/v5.x/).

## 6. Fleet gate and downstream adoption

**R5 / AC-5 live evidence passed on Mdlaka ↔ Themba.** RAI supplied
`engenho_regression_pit_sync_1797889890941.json` for DropboxData with
`--verify-expiry --allow-prod-nodes --nodes=Mdlaka,Themba`. Mdlaka substituted
for the planned Neo. This receipt establishes the two-host soak only.
It does not certify installation on the entire fleet or downstream adoption.

Both hosts reported pits, jpit and cava 5.0.0. All six CR091 gates passed.
97 writes (32 pits, 31 jpit, 34 cava) completed with zero errors. The 80
reads created no flags. Flag propagation took 3,048 ms, the 500 KB pit
took 3,049 ms and maintenance took 10.511 s against a 30 s limit.

| Host | pits / jpit / cava | Canonical rows / unique IDs | Snapshot | Decision | Changes / receipts |
| --- | --- | --- | --- | --- | --- |
| Mdlaka | 97/97 each | 1,298 / 1,297 | 3/3 | Revoked | 0 / 0 |
| Themba | 97/97 each | 1,298 / 1,297 | 3/3 | Revoked | 0 / 0 |

All six direct inspections passed after grace without replay. DecisionPit
preserved the JsonPit/4.8 revocation on both hosts.

Zébio and Sipho must retarget AOAIM and AfricaStage to `net11.0` before
restoring v5 packages to avoid NU1202. Audit extension checks. Zébio can
remove the ItemTreeTextFile workaround and Rita can replace Engenho’s four
local helpers with imports from `@raikeep/lastro` 5.0.0.
