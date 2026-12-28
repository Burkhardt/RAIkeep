# Release Notes: RAIkeep v5.1.3

## 1. CR123 urgent placement patch

Provider handover for Adele, Rita and RAI against
`CR123_AOAIM_to_RAIkeep_Iorg_Canonical_MediaTree_Placement_Rendition_Lifecycle_and_Flat_MediaCloud.md`.
This increment covers R1, R4.1, R4.4 and AC-1, with AC-4 regression checks.
See the [CLI decision](DECISION_CR123_Exact_Placement.md).

## 2. Filing one finished set

```sh
iorg organize -s /scratch/RBVist2601 -c "$MEDIA_CLOUD" -r . -t Vanguard \
  --exact-id RBVist2601 --json
```

Set `MEDIA_CLOUD` to the configured media provider. Keep the explicit
flat root until R3 ships. Pass only one item's files. Each eligible file
gets the same storage ID and preserves its original name and case. Check
`Files[].ItemId`, `Files[].ItemTreePath`, `Files[].Status` and the summary.
The flag bypasses filename normalization. Use the 8x2 layout and omit
`--item-id`. Existing camera imports and bare album catalog handling continue
unchanged.

## 3. AC-1 and R4 evidence

On temporary scratch the published 5.1.2 NuGet tool split the main clip
into `RBVist/RBVist/RBVist_2601.mp4` and renamed Daylight and Poster.
The candidate without the flag reproduced all four original output paths.
With the flag all four leaves landed in `Vanguard/RBVist26/RBVist2601/`.

- `RBVist2601.mp4`
- `RBVist2601_Daylight.mp4`
- `RBVist2601_Poster.jpg`
- `RBVist2601.meta.json`

ImgSeeder's ImportCliTests exercise first copy, in-place update with
shorter content, receipt IDs and paths, byte equality, casing for
`SDSU26_001.jpg` and `TestPoster.jpg`, legacy storage IDs, preset posters,
album catalogs, M4S, MPD, M3U8, VTT and rejected IDs. No live media was
used or repaired. The reported poster mismatch remains unverified.

## 4. R2 inventory and AC-2 follow-up

RaiImage provides item folders and file selection. Existing organize
updates the destination in place, truncates to the new length and verifies
the result. Exact placement can therefore overwrite a finished artifact
with the same leaf name. It does not guarantee uninterrupted reads across
replicas. Existing move and clean operations lack preset-specific promotion,
paired poster handling and single-preset deletion. Defer these operations
and R4.2 tests pending the reader contract.

## 5. R3 and AC-3 follow-up

Automatic flat media role selection and Lastro parity remain scheduled
separately with R4.3. Data-root resolution and authorization are unchanged.

## 6. AC-4 verification

ImgSeeder commit `20e1e81`. All 771 tests passed with zero skips.

| Suite | Passed |
| --- | ---: |
| ImgSeeder including iorg | 106 |
| RaiImage | 185 |
| Lastro | 9 |
| RaiGuard analyzer and rail | 175 + 55 |
| Bitola | 69 |
| Vikela | 172 |
