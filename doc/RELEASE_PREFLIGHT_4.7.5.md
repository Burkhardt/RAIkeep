# RAIkeep 4.7.5 candidate preflight

**Signed off candidate: December 8, 2026.** RAIkeep `4.7.5` delivers [`CR098`](https://github.com/Burkhardt/AIA/blob/0b7eacf0135e237a1ddf01cbf3a091059f21c8b8/doc/CR098_AIA_to_RAIkeep_Pits_and_Jpit_Get_With_Where_and_Select.md) `R1`–`R6`: zero-flag `get` with LINQ-minded `--where` and `--select` across C# `pits` and Python `jpit`/`umgodi`, retirement of `--jq` from `grep` and `history`, contextual `-h` parity across all ten commands, `grep -e` fix, and `RAI011` whole-record write-back analysis across `RaiGuard` and `vikela`. See [Release Notes v4.7.5](RAIkeep_RELEASE_NOTES_v4.7.5.md) and [`DECISION_Pit_Item_Get.md`](DECISION_Pit_Item_Get.md).

| Check | December 8, 2026 result (post `bump-version.py 4.7.5`) |
| --- | --- |
| Coordinated validator (`validate-release.py 4.7.5 4.7.4`) | Exited `0`: **all 146 release checks passed cleanly** (`[1/7]` package versions & deps, `[2/7]` CLI unit tests, `[3/7]` Python suites & `pits`/`jpit` parity, `[4/7]` release notes, `[5/7]` doc headers & scope notes, `[6/7]` README & links, `[7/7]` stale version scan). |
| Release build & full `.NET` non-cloud suite (`dotnet test RAIkeep.slnx -c Release --filter "Category!=CloudEffect" -p:UseLocalProjectReferences=true`) | **1,312 passed, 0 failed, 0 skipped**: `RaiUtils.Tests` (51), `OsLib.Tests` (178), `RaiImage.Tests` (180), `RaiDiagram.Tests` (100), `raid.Tests` (17), `JsonPit.Tests` (245), `ImgSeeder.Tests` (94), `amafu.Tests` (120), `RaiGuard.Tests` (137), `rail.Tests` (54), `pits.Tests` (136). |
| Python suites (`umgodi-json`, `vikela`, `inqaba`) via validator | `umgodi-json`: **246 passed, 1 skipped** (42.72s); `vikela`: **123 passed** (2.36s); `inqaba`: **22 passed** (0.04s). |
| Cross-CLI & style parity via validator | Passed CLI style source parity, theme/export parity, `OsLibCore` doc pack & packaged public contracts, local parity fixture seed, and WWWA help parity fixture seed. |
| Trusted Publishing & package scope guards | Passed Trusted Publishing workflow & release-ref checks, retired release-chain guard, tracked package artifact guard, `RaiUtils` publication scope check, and `CR075`/`CR076` + file-size regression tests. |

Executed from umbrella checkout:

```zsh
.release-venv/bin/python -u scripts/validate-release.py 4.7.5 4.7.4
dotnet test RAIkeep.slnx -c Release --filter "Category!=CloudEffect" -p:UseLocalProjectReferences=true
```
