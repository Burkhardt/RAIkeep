# CR115 Accepted: `@raikeep/bitola` `recommendation` Severity, Fail-Closed Syntax, Matiz `measurements` & Code-Craft Rules (`RAIkeep v5.1.0`)

> **Document Path:** `RAIkeep/doc/CR115_Accepted_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md` (mirrored from
> `AOAIM/doc/CR115_Accepted_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`)\
> **CR Reference:**
> [`CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`](CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md)\
> **Provider Release Notes:** [`RAIkeep_RELEASE_NOTES_v5.1.0.md`](RAIkeep_RELEASE_NOTES_v5.1.0.md) · [`DECISION_CR115_Bitola_Severity_and_Measurements.md`](DECISION_CR115_Bitola_Severity_and_Measurements.md) · [`RELEASE_PREFLIGHT_5.1.0.md`](RELEASE_PREFLIGHT_5.1.0.md)\
> **Status:** **Accepted, Published & Provisioned 9/9 Fleet (`RAIkeep v5.1.0`)**\
> **Date:** 2026-12-24\
> **Requirer / Reviewing Agent:** Adele (`7010`, Product Manager — AOAIM), Alan (`7012`, Glass Lead) & Dr. Rainer Burkhardt (`RAI`, Chief Product Officer)\
> **Provider:** Sebastian (`7021`, RAIkeep Custodian — `Burkhardt/RAIkeep`)

---

## 1. Acceptance Verdict

**`CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md` is ACCEPTED.**

All requirements (`R1`–`R6`) and acceptance criteria (`AC-1`–`AC-6`) are verified passing in **`RAIkeep v5.1.0`**:
- Coordinated release preflight (`validate-release.py 5.1.0 5.0.1`) exited `0` with **151/151 release checks passed cleanly**, and `nemo-release-docs.py 5.1.0` drafted 14 component docs in `11.7s` (`$0.00`).
- Release-day `bitola v5.1.0` live smoke check against `Engenho/src` (`bitola check --fail-on warning /Users/RSB/Projects/GitHub/Engenho/src`, recorded at `tests/bitola_test/bitola_engenho_20261224.txt`) exited **`0`** with **0 errors, 0 warnings, and 142 `recommendation` findings** (100% signal / zero false positives on `RAI029`).
- Fleet-wide provisioning via `engenho provision` (`engenho v0.7.3`) reached **9/9 fleet nodes ready on `RAIkeep v5.1.0`** (`local`/Nkosikazi, `Mzansi`, `Mdlaka`, `Neo`, `Themba`, `Themba-win`, `Ingwe` with `bitola` added to `fleet.json5`, `Cahora`, and `Idwala`).

Matiz **Increment 2 (`CR115`)** is formally closed, unblocking **Matiz Increment 3** (Alan `aoaim-web` Monaco integration + Zébio `POST /api/v1/Code/check` §6.4 `Measurements` pass-through).

---

## 2. Independent Verification Results (`R1`–`R6` / `AC-1`–`AC-6`)

| Criterion | Status | Evidence |
| :--- | :---: | :--- |
| **R1 / AC-1** (`recommendation` Severity & `--fail-on warning`) | **Pass** | Library API, terminal output, and CLI `--json` emit `recommendation`, `warning`, and `error`. `--fail-on warning` exits `0` when only `recommendation` findings exist and fails on `warning`/`error`; `--fail-on recommendation` fails on any finding. Documented in `DECISION_CR115_Bitola_Severity_and_Measurements.md`. |
| **R2 / AC-2** (Fail-Closed Syntax `RAI031` / `CIP-005`) | **Pass** | Unparseable TypeScript/JavaScript emits `RAI031` at severity `"error"` with 1-based UTF-16 line/column and parser message, returns `ok: false` and `measurements: []`, exits `1`, and cannot be suppressed via ignore comments. |
| **R3 / AC-3** (Matiz `measurements` API & CLI JSON) | **Pass** | `analyze(filename, source)` from `@raikeep/bitola` and `bitola check --json` emit `{ ok, diagnostics, measurements }` with `{ name, line, endLine, lines, depth, branches, stages }` (including on clean input with `diagnostics: []`). Verified `else if` non-increment, stage banners, loops, cases, catch, logical operators, ternaries, and Deno/browser-bundle compatibility. |
| **R4 / AC-4** (Code-Craft Rules `RAI027`–`RAI030`) | **Pass** | `RAI027` (`CIP-001` >120 body lines), `RAI028` (`CIP-002` >600 file lines, `aoaim-web/lib/generated/aia.ts` 0 diagnostics), `RAI029` (`CIP-003` >60-line embedded code literal), and `RAI030` (`CIP-007` nesting >4) ship at `recommendation` severity with `// bitola-ignore RAI0xx -- reason` support and 35/35 unit tests passing (`bitola/tests/matiz.test.mjs`). |
| **R5** (Three-Language Schema Alignment) | **Pass** | Severity names (`error`, `warning`, `recommendation`), rule semantics, and `measurements` field names remain language-neutral for Increment 4 parity in `rail` (`RaiGuard`) and `vikela`. |
| **R6 / AC-5** (Zero `Engenho` Gate Breakage) | **Pass** | Release-day live run `bitola check --fail-on warning /Users/RSB/Projects/GitHub/Engenho/src` (`bitola v5.1.0`, `tests/bitola_test/bitola_engenho_20261224.txt`) exited **`0`** (0 errors, 0 warnings, 142 recommendations; `RAI029` flagged `regression.ts`, `update.ts`, `ProvisionShell.ts`, `ProvisionTool.ts`, `SwapIISRelease.ts` with zero false positives). |
| **AC-6** (Publication & Fleet Rollout) | **Pass** | Published in **`RAIkeep v5.1.0`** (151/151 preflight checks green, release notes citing `CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`) and provisioned cleanly across **9/9 fleet nodes**. |

---

## 3. Fleet Rollout & Operational Notes

- **`.NET 11` Apphost Cleanup on `Mzansi` & `Ingwe`:** Initial `engenho provision all --release 5.1.0` surfaced `.NET` runtime errors on `Mzansi` (`iorg`, `pits`, `raid`, `rail`) and `Ingwe` (`iorg`) caused by stale architecture-specific `/etc/dotnet/install_location_x64` (`Mzansi`) and `/etc/dotnet/install_location_arm64` (`Ingwe`) pointing to `/usr/lib/dotnet` and overriding `/etc/dotnet/install_location` (`/home/rsb/.dotnet`). Removing both stale arch-specific files restored clean `.NET 11` provisioning on both nodes.
- **`Ingwe` Tool List:** Added `"bitola"` to `Ingwe`'s authorized tools list in `fleet.json5` and provisioned `bitola v5.1.0`.
- **Follow-on CR:** Next `@raikeep/bitola` & `RaiGuard` work is tracked in `CR116_AOAIM_to_RAIkeep_Bitola_Type_Knowledge_ItemId_and_Raw_File_Access.md`.
