# Release Notes: RAIkeep v4.9.1

Sebastian (7021), RAIkeep Lead Custodian and Systems Architect.
Provider report for [CR103_AOAIM_to_RAIkeep_ImageTreeFile_Keeps_Storage_Id.md](https://github.com/Burkhardt/AOAIM/blob/main/doc/CR103_AOAIM_to_RAIkeep_ImageTreeFile_Keeps_Storage_Id.md)
and Rita’s Engenho E3 handover. Ready for Adele’s evaluation. The candidate
follows v4.9.0 and keeps the .NET 10 targets.

## 1. RaiImage preserves the chosen home

**R1 met.** The C# `ImageTreeFile(ItemTreePath, nameExt, ext)` constructor
takes the full ID, subscriber root and path convention from the home. It
retains the supplied rendering and leaves the image number unset. Previously,
parsing the composed filename split `RBVista26_201` at the underscore.
The new regression reproduced the truncated ID in both engines before the fix.

Rendering requests that supply a filename stem still use the stem parser.
This preserves numbered sources such as `AfricanPicnic_01`. The explicit-home
tests also cover numeric rendering names and repeated bucket names.

## 2. Lastro uses the same storage identity

**R2 met.** `ImageTreeFile.rendition(home, "Concert", "mp4")` reports
`itemId === storageItemId`, `nameExt === "Concert"` and `imageNumber === -1`.
The filename constructor recognizes the complete storage prefix before
parsing suffixes. Standalone `parseFile` retains its filename interpretation.
Use the rendition factory when a numeric rendering could look like a sequence.

## 3. Shared fixture and AC-1

**R3 and AC-1 passed.** The [RaiImage fixture](../RaiImage/RaiImage.Tests/cr102.json)
and [Lastro fixture](../lastro/tests/golden.json) are byte-identical, verified
with `cmp`. Both suites assert the ID, rendering, image number and full path.

| Supplied ID | Relative path in both engines |
| --- | --- |
| `RBVista26_201` | `RBVista2/RBVista26_/RBVista26_201_Concert.mp4` |
| `Westvi2602` | `Westvi26/Westvi2602/Westvi2602_Concert.mp4` |
| `Westview26_201` | `Westview/Westview26/Westview26_201_Concert.mp4` |

## 4. Engenho E3

Lastro exports four pure helpers based on Engenho `93366ff`.
`compactShowToAlbum8` keeps only ASCII letters and digits,
keeps short names, uses `Album000` for empty results and preserves the last
two digits when shortening a show (`RBVista26` → `RBVist26`).
`formatVnr` retains Engenho’s floor, absolute value and modulo-100 behavior
with 01 for zero. `extractTrailingVnr` recognizes any final ASCII digit pair,
including legacy 00, and returns undefined if absent.
`resolveNextVnr(usedVnrs, preferredSeq?)` chooses a free positive preference
or the lowest free 01–99 slot. Exhaustion raises `RangeError`.
Engenho retains directory scanning and owns the snapshot of used numbers.

## 5. Regression and analyzer evidence

**AC-2 passed.** The .NET 10.0.401 SDK ran RaiImage and ImgSeeder against
local sources. No existing media was moved or renamed. The new CR103 cases
compose paths without writing media. The two Lastro runs exercise the same tests.

| Suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| RaiImage | 182 | 0 | 0 |
| ImgSeeder / iorg | 95 | 0 | 0 |
| Lastro on Node | 9 | 0 | 0 |
| Lastro on Deno | 9 | 0 | 0 |
| RaiGuard and rail | 169 + 54 | 0 | 0 |
| Vikela | 155 | 0 | 0 |
| Bitola | 23 | 0 | 0 |

**AC-3 passed for RAI024–RAI026.** The targeted rail scan of RaiImage and
Bitola scan of Lastro source returned zero findings. Vikela reported none
under these three rules. The separate repository-wide Python scan still
reports two RAI021 findings in inqaba tests and six RAI022 findings in
CR101/CR102 fixtures. These existing findings remain unsuppressed.
The coordination check rejected eight known violations and cleared all
three persistence providers.

## 6. Boundaries and handover

Extensionless `Ext` behavior remains deferred to the .NET 11 discussion.
Legacy filename parsing still loses `Stage` in `Westvi2602_Stage_Poster.jpg`.
This patch leaves that behavior unchanged. No migration or media rewrite
is required.

After release, Zébio can remove the AOAIM.API `ItemTreeTextFile` workaround
and Rita can replace Engenho’s local helpers with Lastro imports. The
consumer repositories were left untouched. Coordinated version preparation,
publication and fleet provisioning await RAI’s go-ahead.
