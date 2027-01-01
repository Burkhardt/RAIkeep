# Release Notes: RAIkeep v5.2.3

## 1. Scope and rollout

Local provider candidate for [CR127 approved by RAI, AOAIM revision ce6ebd8](https://github.com/Burkhardt/AOAIM/blob/ce6ebd87e2760c742b110909ff091031af4b8ed7/doc/CR127_AOAIM_to_RAIkeep_Note_Preservation_BlackList_Naming_and_RemoveMedia.md).
This patch implements R1, R2, R5 and R6. R3 and R4 retain their v5.2.2 implementations.
See the [command decisions and migration guidance](DECISION_CR127_Note_and_Media_Commands.md).

- **Before enabling imports (R5.3)** provision a readable, non-WWWA JsonPit at `<LiveMediaCloud>/BlackList/BlackList.pit`. A valid empty pit permits imports. Nkosikazi lacked this snapshot during verification. The local executable stopped with exit 1 and left only the original scratch input. No live policy or media was created or modified.
- **Rebuild affected C# callers (R1.6)** against v5.2.3. C# compiles optional argument defaults into calling assemblies. An existing binary can still supply `""` even when its source omitted the comment. Recompilation selects the overload that tracks omission.
- **Historical data (R1.7)** remains intact. Vasco (7015) owns recovery of the 68+ previously blanked notes after verification under `AOAIM/data/DataMigrationOntology1.9.4to1.9.6.md`. The libraries cannot infer which earlier empty values were intentional.

## 2. R1 and R2 · Note preservation and deletion

JsonPit owns `Id`, `Modified`, `Note` and `Deleted`. Every projected item carries all four, including a string `Note`. The initial value on `new PitItem(id)` remains `""`. C# tracks whether the caller supplied the value in memory. The three providers distinguish omission from explicit empty text without a new wire field, storage migration or history rewrite.

| Caller action | Revision and projection |
|---|---|
| Add a sparse delta or seed without a note | The fragment omits `Note`. The projection retains earlier text or displays `""` when no value exists. |
| Supply a new string | The revision adds that value to history. The projection displays it and history retains the previous value. |
| Supply `""` or call `DeleteProperty("Note")` on the live item | The clear revision contains `"Note": ""`. Revocation restores the earlier text and reinstatement restores empty text. |
| Supply a null property | CR124 rejects the write. No part of the rejected change enters history. |
| Try to delete `Id`, `Modified` or `Deleted` as a property | All three providers reject the operation. |

The four discrepancies observed on Nkosikazi are covered individually. Python now follows earlier revisions through a sparse seed. A clear issued by any writer projects empty text in all readers. C# and Python read historical null markers without throwing or manufacturing the string `"None"`. Python can clear a note after a sparse change. Legacy tombstones retain their raw fragments and revision IDs.

**R1.5** follows the [JsonPit documentation](../JsonPit/GettingStarted.md) verbatim.

> The user can add attributes of any name that fulfills the requirements of a valid JavaScript variable name except those reserved by JsonPit: Id, Modified, Note, Deleted.

This is documentation only. No runtime attribute-name validator was added. The cross-engine fixture retains `Votes["7011"]`.

## 3. R3 and R4 · Existing media guarantees

RaiImage [db86ff1](https://github.com/Burkhardt/RaiImage/commit/db86ff1) and Lastro [d694dc3](https://github.com/Burkhardt/lastro/commit/d694dc3) shipped in v5.2.2. The tests continue to cover literal storage-ID lookup, derivative placement for underscored IDs such as `RBVista26_201`, and plain-name validation on explicit homes. Zébio (7011) owns the AOAIM.API check against those published packages.

## 4. R5 · Import policy and deterministic naming

`iorg organize` resolves the configured live media policy once before downloading, extracting or placing files. `Pit.ReadRequiredIds` reads the canonical snapshot and pending changes without claiming a ticket. A missing, unreadable or corrupt policy stops the entire batch, including disk receipt creation. Diagnostics remain available on stderr.

For each eligible source or ZIP member, the importer compares the original bytes' SHA-256 against active IDs. A match leaves the source, existing destination and renditions untouched. The receipt records `SourceEntry`, `Status = "Skipped"` and `Reason = "Blacklisted"`. An entirely excluded batch succeeds with zero copies. A removed photograph remains eligible for re-import unless separately blacklisted. No `--skip` switch was introduced.

`EasyFileName` preserves short identifiers without padding the identifier or substituting a model. `Solo_5.jpg`, `Trio_5.jpg`, `S_1.jpg` and `Album_5.jpg` become `Solo_005.jpg`, `Trio_005.jpg`, `S_001.jpg` and `Album_005.jpg`. Structured parsing also keeps `ImgLab` independent of the current date.

**R5.5 deviation from Rita's report.** RAI declined a blanket ban on ImageMagick diagnostic text. Only the exact generic prefixes `IMG` and `DSC` qualify for model substitution, case-insensitively. The lookup always uses the original source. The rightmost 11 alphanumeric characters of a successful result retain their case, including `perties4281` in the warning example.

> Naming must be deterministic, independent of destination occupancy, without collision detection or automatic renumbering.

R5.6 governs name generation. The separate import preflight continues to reject conflicting destinations within the eligible batch.

## 5. R6 · Single-number RemoveMedia

AOAIM.API can call the same [RaiImage implementation](../RaiImage/NumberedImage.cs) as `iorg clean <ItemId> -i <nr> --force`.

```csharp
var result = NumberedImage.Remove(treeRoot, storageId, imageNumber);
```

Supply a `RaiPath` root, the explicit storage ID and a positive number. Use `dryRun: true` to preview. Check `NotFound`, `RemovedCount` and each entry's `File` and `Failure` in `Files`. The operation selects the numbered master and its renditions. It leaves other numbers, neighboring IDs and unrelated files in place. It never consults or changes the blacklist.

## 6. Provider verification and handover

All six provider criteria passed on the local `codex/cr127-5.2.3` candidate. The package manifests remain at the published baseline.

| Component | Local commit | Tests passed |
|---|---|---:|
| JsonPit | `19355a0` | 288 |
| PitSeeder | `3dd80c1` | 137 |
| umgodi-json | `250f45b` | 284 |
| cava-json | `7d13ed0` | 23 |
| RaiImage | `731e8e3` | 205 |
| ImgSeeder | `5edd4a3` | 119 |
| Lastro | `f8c0581` (unchanged) | 17 |

| Criterion | Local evidence |
|---|---|
| AC-1 | [Three writers and four readers](../tests/cr102/parity.py) compared reopened items and revisions, time travel, explicit clear, null rejection, protected fields, revocation and reinstatement, including a legacy null marker. |
| AC-2 | The same run checked the exact keys of persisted fragments, byte stability on historical reads, unchanged revision IDs and numeric nested keys. |
| AC-3 | The full RaiImage, ImgSeeder and Lastro suites retained the existing lookup and plain-name cases. |
| AC-4 | [Import tests](../ImgSeeder/ImgSeeder.Tests/BlackListTests.cs) covered empty and invalid snapshots, pending changes, mixed archives, original names, deleted IDs, all-excluded success, move and replace, zero flags, and preservation of existing files. |
| AC-5 | [Naming tests](../RaiImage/RaiImage.Tests/MediaPolicyTests.cs) exercised original-source selection, occupied destinations, meaningful short IDs, generic prefixes and case-preserving truncation. |
| AC-6 | Library and CLI preview and removal tests checked shared buckets, underscored IDs, sibling numbers, no match and unchanged policy bytes. |

The CLI contract passed 63 tests and 16 subtests. Help matched for 12 commands and 13 shared options. All three directory export comparisons passed. The RAI026 coordination checks, CLI style checks and 97 Bitola tests passed. Vikela reported zero unexpected findings across 130 files. Bitola reported 12 recommendations and zero warnings or errors in Cava.

Rail reported zero findings on all 18 changed C# files. Its standalone analysis has limited type context, so the project builds and tests also ran with local sources. The supplementary repository-wide scans flagged the existing invalid-role fixture in `OsLib/OsLib.Tests/CloudRoleTests.cs:56` (RAI021, unchanged at `887dd35`). Both scans were stopped during analysis of RaiGuard.Core. No repository-wide Rail pass is claimed.

Live cross-host timing stays with Rita's Engenho runner. One Python test was skipped. The opt-in sequence suite exercises shared data and the installed CLI instead of this local candidate. Local process parity uses isolated pits and checkout builds. RAI owns the coordinated release through Engenho.
