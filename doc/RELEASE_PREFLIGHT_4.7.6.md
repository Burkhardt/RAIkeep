# RAIkeep 4.7.6 candidate preflight

**Signed off candidate: December 10, 2026.** RAIkeep `4.7.6` delivers [`CR099`](https://github.com/Burkhardt/AIA/blob/aec8b9b1f680eada3f694166940194d16efbda04/doc/CR099_AIA_to_RAIkeep_Four_Cloud_Roles_Live_Test_Data_Media.md) `R1`–`R4` with Rainer’s December 10 amended legacy-key rules: four independent cloud roles (`LiveDataCloud`, `LiveMediaCloud`, `TestDataCloud`, `TestMediaCloud`) across `OsLib`, `Amafu`, `inqaba`, and `umgodi-json`; `LiveDataCloud` falling back to `LiveCloud` then `DefaultCloudOrder[0]`; explicit `TestDataCloud` and `TestMediaCloud` opt-in with legacy `TestCloud` ignored in lookup and validation; `amafu list` four-role queries (exit `4` when unset); and cloud test fixtures routed strictly through `TestDataCloud` / `TestMediaCloud`. See [Release Notes v4.7.6](RAIkeep_RELEASE_NOTES_v4.7.6.md).

| Check | December 10, 2026 result (post `bump-version.py 4.7.6` + `nemo-release-docs.py 4.7.6`) |
| --- | --- |
| Coordinated validator (`validate-release.py 4.7.6 4.7.5`) | Exited `0`: **all 146 release checks passed cleanly** (`[1/7]` package versions & deps, `[2/7]` CLI unit tests, `[3/7]` Python suites & `pits`/`jpit` parity, `[4/7]` release notes, `[5/7]` doc headers & scope notes, `[6/7]` README & links, `[7/7]` stale version scan). |
| Provider `CR099` verification run (Custodian `7001`, amended rules + `TestMediaCloud=DropboxMedia`) | **83 .NET tests** (`64 Amafu`, `10 OsLib`, `5 PitSeeder`, `1 JsonPit`, `1 ImgSeeder`, `2 RaiImage`) and **48 Python tests** (`31 inqaba`, `17 umgodi-json`) passed, **0 skips, 0 failures**. |
| Python suites (`inqaba`, `umgodi-json`, `vikela`) via validator | `inqaba`: **31 passed** (0.06s); `umgodi-json`: **246 passed, 1 skipped** (166.66s); `vikela`: **123 passed** (2.36s). |
| Release docs pass (`scripts/nemo-release-docs.py 4.7.6` on `Ingwe` `nemotron-3.5-super-vl`) | Drafted 14 component release notes & README summaries in **47.5s** (`9` Nemo calls + `5` deterministic unchanged repos, \$0.00 paid API cost), audited and verified against `validate-release.py`. |
| Cross-CLI, Trusted Publishing & package scope guards | Passed CLI style source parity, theme/export parity, `OsLibCore` doc pack & packaged public contracts, local/WWWA parity fixture seeds, Trusted Publishing & release-ref checks, retired release-chain guard, tracked package artifact guard, `RaiUtils` scope check, and `CR075`/`CR076` + file-size regressions. |

Executed from umbrella checkout:

```zsh
python3 scripts/bump-version.py 4.7.6
python3 scripts/nemo-release-docs.py 4.7.6
.release-venv/bin/python -u scripts/validate-release.py 4.7.6 4.7.5
```
