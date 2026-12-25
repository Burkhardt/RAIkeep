# CR115: AOAIM to RAIkeep — `@raikeep/bitola` `recommendation` Severity, Fail-Closed Syntax, Matiz `measurements` & Code-Craft Rules (`CIP-001`–`CIP-003`, `CIP-005`, `CIP-007`)

> **Document Path:** `doc/CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md` (mirrored in `RAIkeep/doc/CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`)\
> **CR ID:** CR115\
> **Status:** **Proposed (Matiz Increment 2 + Pattern Ledger Graduation — TypeScript / `bitola` First)**\
> **Date:** 2026-12-22\
> **From (Requirer):** Adele (`7010`, Product Manager — AOAIM), Alan (`7012`, Glass Lead) & Dr. Rainer Burkhardt (`RAI`, Chief Product Officer)\
> **To (Provider):** Sebastian (`7021`, RAIkeep Custodian — `Burkhardt/RAIkeep`)\
> **Related Records:**
> [`CODE_IMPROVEMENT_PATTERN_LEDGER.md`](CODE_IMPROVEMENT_PATTERN_LEDGER.md) (`CIP-001`, `CIP-002`, `CIP-003`, `CIP-005`, `CIP-007`) ·
> [`PROMPT_ALAN_TO_ADELE_MATIZ_REQUIREMENTS.md`](PROMPT_ALAN_TO_ADELE_MATIZ_REQUIREMENTS.md) (§6.1–§6.3, §7–§9) ·
> [`CR102`](CR102_AIA_to_RAIkeep_ItemTree_Resolver_and_Bitola_TypeScript_Guard.md)\
> **Immutability Rule:** The provider agent must NEVER rename or modify this document filename. Provider release notes must cite this exact filename (`CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`).

---

## 1. Objective & Context

Two initiatives converged cleanly on 2026-12-22:

1. **Matiz (OTW-Heritage Fuzzy Readability Assessment in `aoaim-web` Monaco):** Alan (`7012`) has already built Increment 1 of the editor status corner. Increment 3 (the fuzzy readability bars and Clarity % readout) requires three capabilities from `@raikeep/bitola`:
   - a third diagnostic severity tier (`recommendation`, ignored by `--fail-on warning`),
   - fail-closed syntax-error reporting (`ok: false` on unparseable input), and
   - raw per-function structural `measurements` (`lines`, `depth`, `branches`, `stages`) emitted alongside `diagnostics` so Matiz can grade readability without coupling fuzzy curves to `bitola` releases.
2. **Code Improvement Pattern Ledger Graduation:** Our Two-Gate Review loop graduated five verified patterns (`CIP-001` `max-function-length`, `CIP-002` `max-file-length`, `CIP-003` `no-embedded-code-strings`, `CIP-005` fail-closed parser, `CIP-007` `max-nesting-depth`).

Bundling both into **one `@raikeep/bitola` CR (`CR115`)** ensures that all new code-craft rules land at **`recommendation` severity** on day one — keeping `Engenho`'s `deno task check` (`--fail-on warning`) 100% green despite existing legacy debt (73 functions > 120 lines, 28 files > 600 lines, 40 functions > depth 4) while immediately feeding both Matiz and our refactoring cadence.

---

## 2. Requirements (`R1`–`R6`)

### R1 · Third Severity Tier (`recommendation`) & `--fail-on` Gate Semantics
- Extend diagnostic severity in `@raikeep/bitola` (both library API and CLI `--json` / terminal output) from two levels (`error`, `warning`) to three:
  - `"error"`
  - `"warning"`
  - `"recommendation"` (maps to *Info* in Monaco)
- Fix `--fail-on` CLI exit-code semantics (in `bitola 5.0.1`, `--fail-on warning` failed on *any* finding):
  - `--fail-on error`: fail (non-zero exit) only if `>= 1` `error` diagnostic exists.
  - `--fail-on warning`: fail only if `>= 1` `error` or `warning` diagnostic exists; **must exit `0` when only `recommendation` findings exist**.
  - `--fail-on recommendation`: fail if any diagnostic exists at any severity.
- Preserve `ok` semantics cleanly: a clean parse with only `recommendation` findings is valid (`ok: true` unless blocked by `--fail-on recommendation`), while any `error` (including syntax error) yields `ok: false`.

### R2 · Fail-Closed Syntax Error Reporting (`CIP-005` Sighting 2)
- In `bitola 5.0.1`, unparseable TypeScript/JavaScript returns `ok: true` with empty `diagnostics`, which causes `POST /api/v1/Code/check` and the workbench to report `"Clean"` on broken syntax.
- When input fails to parse, `@raikeep/bitola` MUST:
  - emit at least one syntax-error diagnostic at severity `"error"` with accurate `line` and `column` (1-based) and a clear parser message, and
  - return `ok: false` (both in the library API and CLI `--json`, with non-zero CLI exit code).
- Type checking remains intentionally out of scope for `bitola` (handled by Monaco and `deno check`, which have ambient `this` declarations).

### R3 · Per-Function Structural `measurements` Output (for Matiz)
- Emit a `measurements` array alongside `diagnostics` in **both**:
  - the `@raikeep/bitola` JavaScript/TypeScript library API (used directly in-browser by `aoaim-web`), and
  - CLI `--json` output.
- Exact per-function/method schema (one entry per named function, method, or named arrow-function variable; anonymous inline callbacks are not separate entries):
  ```json5
  measurements: [
    {
      name: "exec",       // function or method name
      line: 1,            // 1-based start line
      endLine: 42,        // 1-based end line
      lines: 38,          // non-blank, non-comment lines in body (same definition as CIP-001)
      depth: 2,           // max nested if / for / while / switch / try; "else if" does NOT add a level
      branches: 7,        // count of if, for/while/do loops, switch case, catch, ?:, &&, ||
      stages: 0           // count of stage comment banners such as "// --- Stage 2" or "// === Stage 2"
    }
  ]
  ```
- **Separation of concerns:** `bitola` only computes and emits raw `measurements`. Fuzzy grading, membership curves, and Clarity % stay exclusively in Matiz so curves can be tuned without a `bitola` release.
- **Zero-finding guarantee:** `measurements` MUST always be emitted even when `diagnostics` is empty (`[]`). On syntax failure (`R2`), `measurements` may be empty (`[]`).

### R4 · Graduated Code-Craft Rules (`CIP-001`, `CIP-002`, `CIP-003`, `CIP-007`) at `recommendation` Severity
Assign canonical `RAI0xx` rule IDs continuing cleanly after `RAI026` (exact numbering owned by Sebastian `7021`), all shipping at **`recommendation` severity** by default:

1. **`CIP-001` (`max-function-length`):**
   - Flag any function/method whose non-blank, non-comment body exceeds **`120` lines** (`measurements[].lines > 120`).
2. **`CIP-002` (`max-file-length`):**
   - Flag any hand-authored source file exceeding **`600` total lines**.
   - **Generated-file exemptions:** Exempt files matching `*.generated.ts` / `*.g.ts` OR whose leading header comments contain `// <auto-generated>` OR `"This file was auto-generated by"` (matching `aoaim-web/lib/generated/aia.ts`).
3. **`CIP-003` (`no-embedded-code-strings`):**
   - Flag any string or template literal spanning **`> 60` lines** whose content contains **`>= 3` code-structure tokens** (`async function`, `function `, `export `, `const `, `try {`, `if (`, `return `, `def `, `class `, `import `).
   - Must NOT flag pure prose/Markdown/SQL/HTML templates without code declarations, or short inline one-liners (`<= 60` lines).
4. **`CIP-007` (`max-nesting-depth`):**
   - Flag any function/method whose control-flow nesting depth exceeds **`4`** (`measurements[].depth > 4`, where `else if` does not add a nesting level).

*(All four rules support standard `bitola` suppression/exemption comments where genuinely justified, and test files may optionally be excluded or configurable.)*

### R5 · Three-Language Schema Alignment (`rail` & `vikela` Roadmap)
- `CR115` delivers **`@raikeep/bitola` (TypeScript) first** to unblock Matiz Increment 3 (`aoaim-web` + Zébio's `/api/v1/Code/check` `Measurements` pass-through).
- Keep the severity names (`error`, `warning`, `recommendation`), rule semantics (`CIP-001`, `CIP-002`, `CIP-003`, `CIP-007`), and `measurements` field names (`name`, `line`, `endLine`, `lines`, `depth`, `branches`, `stages`) strictly language-neutral so **`rail` (`RaiGuard`, C#)** and **`vikela` (Python)** can adopt the exact same contract in Matiz Increment 4 (paired with `CR109`).

### R6 · Tests & Non-Breaking Ecosystem Verification
- Add unit tests in `bitola` covering:
  - `recommendation` severity emission + `--fail-on warning` exiting `0` when only `recommendation` findings are present (and failing when `warning` or `error` is present).
  - Unparseable TypeScript syntax returning `ok: false` + `error` diagnostic with line/column.
  - `measurements` accuracy on small, medium, deeply nested (`else if` non-increment), and multi-stage banner functions.
  - Positive & negative fixtures for `CIP-001`, `CIP-002` (including both `// <auto-generated>` and `"This file was auto-generated by"` exemptions), `CIP-003`, and `CIP-007`.
- Verify that running `bitola check --fail-on warning` against `Engenho/src` remains **exit `0`** (zero regressions on `Engenho`'s `deno task check` gate).

---

## 3. Acceptance Criteria (`AC-1`–`AC-6`)

1. **AC-1 (`recommendation` Severity & `--fail-on warning`):** `bitola` emits `recommendation` findings and exits `0` under `--fail-on warning` when only recommendations exist; exits non-zero on `warning`/`error` or `--fail-on recommendation`.
2. **AC-2 (Fail-Closed Syntax):** Broken TypeScript syntax returns `ok: false` with a line/column `error` diagnostic in both library API and CLI `--json`.
3. **AC-3 (Matiz `measurements`):** Library API and CLI `--json` emit `measurements` with `{ name, line, endLine, lines, depth, branches, stages }` even when `diagnostics` is empty, with `else if` not incrementing `depth`.
4. **AC-4 (Code-Craft Rules):** `CIP-001`, `CIP-002` (with `"This file was auto-generated by"` exemption), `CIP-003`, and `CIP-007` are implemented at `recommendation` severity with canonical `RAI0xx` IDs and passing positive/negative unit tests.
5. **AC-5 (Zero `Engenho` Gate Breakage):** `bitola check --fail-on warning Engenho/src` exits `0` on the day the release arrives.
6. **AC-6 (Release Hygiene):** Published cleanly in the next `RAIkeep` release (npm `@raikeep/bitola` + CLI binary) with release notes citing `CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`.

---

## 4. Governance

- **Step 1 (This CR):** Issued by **Adele (`7010`), Alan (`7012`) & `RAI`** (`CR115_AOAIM_to_RAIkeep_Bitola_Matiz_Measurements_Recommendation_Severity_and_Code_Quality_Rules.md`).
- **Step 2 (Provider Release — Sebastian `7021`):** Implement `R1`–`R6`, verify `AC-1`–`AC-6`, and publish provider release notes citing this exact immutable filename. No publish/push without `RAI`'s explicit go.
- **Step 3 (Requirer Evaluation — Adele `7010` & Alan `7012`):** Audit `AC-1`–`AC-6`, record `CR115_Accepted_*.md` in both repos, and unblock Matiz Increment 3 (Alan `aoaim-web` + Zébio `/api/v1/Code/check`).
