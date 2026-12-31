# Release Notes: RAIkeep v5.2.1

## 1. Scope

**Unreleased candidate.** This is the original CR123 R2 and R3 acceptance record. The implementation is included in [v5.2.2](RAIkeep_RELEASE_NOTES_v5.2.2.md). Source request in AOAIM, `doc/CR123_AOAIM_to_RAIkeep_Iorg_Canonical_MediaTree_Placement_Rendition_Lifecycle_and_Flat_MediaCloud.md`. R1 exact placement shipped in 5.1.3. No migration of existing files.

## 2. R2 and AC-2 · Rendition lifecycle

- R2.1 — `iorg promote <ItemId> --rendition <Preset> [--poster]` copies to the master names and retains the source. The default video extension is mp4. Use `--ext` for another video extension.
- R2.2 — `iorg organize --exact-id <ItemId> --replace -s <file>` requires an existing destination. CR022 uses in-place streaming, truncation and length plus SHA-256 readback. Per the agreed reader clarification, concurrent readers can observe an intermediate state. There is no cross-replica atomicity or transactional video/poster pair.
- R2.3 — `iorg clean <ItemId> --rendition <Preset> [--poster]` previews the exact selection. Add `--force` to remove it.

See the [CLI decision and migration examples](https://github.com/Burkhardt/RAIkeep/blob/main/doc/DECISION_CR123_Rendition_Lifecycle_and_Media_Roots.md).

## 3. R3 and AC-3 · Cloud roots

R3.1 and R3.2 use the configured live and test media roles for flat `<cloudRoot>/<tree>`. Data roles keep `<cloudRoot>/<Domain>/Image/<tree>`. R3.3 pairs RaiImage's `MediaTreeRoot.Resolve` with Lastro's `Os.mediaTreeRoot`. A domain can be supplied uniformly and is ignored on media providers.

## 4. R4 and AC-1 through AC-3 · Evidence

- R4.1 — Retained R1 coverage for the RBVist2601 quartet, SDSU26_001.jpg, TestPoster.jpg and default import behavior.
- R4.2 — ImgSeeder RenditionTests exercise a shared storage bucket, missing and empty inputs, optional JPEG, MOV, a shorter replacement, preview and forced cleanup. Exact directory contents and sibling bytes guard against stray files and collateral changes.
- R4.3 — Byte-identical cr102.json and golden.json fixtures cover all four roles. The CLI listed the same test file with no root, `-a Domain` and `-r .`.
- R4.4 — Lifecycle operations used isolated scratch. The cloud test owned and removed a unique TestMediaCloud tree. Live roles were checked by path calculation only. No live media operations or cross-host soak.

## 5. AC-4 · Regression suites

| Suite | Passed |
| --- | ---: |
| RaiImage | 189 |
| ImgSeeder / iorg | 110 |
| Lastro | 16 |
| RaiGuard | 175 |
| rail | 55 |
| Bitola | 96 |
| Vikela | 172 |

813 passed, zero failures or skips. CLI style source synchronization passed.

## 6. Handover

Adele accepted AC-2 through AC-4 against this candidate. Rita can migrate the runner to the documented iorg operations and use Lastro for path resolution. The operator retains release control through Engenho. No retroactive cleanup of legacy poster names is included.
