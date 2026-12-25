# RAIkeep TypeScript Layer

The TypeScript (npm-deployed) elements of RAIkeep consist of three submodules,
all published under the `@raikeep/*` scope on npm, all targeting Node.js ≥ 22.14.0,
ES2023, NodeNext modules, and strict TypeScript 5.9.3. They build on `tsc` → `dist/`
(EJS + `.d.ts`) and `node --test tests/*.test.mjs`. There is no umbrella `.slnx`
for these; each releases independently on npm alongside the .NET and Python
components.

## Dependency chain

```
Lastro (@raikeep/lastro)
   ├─ deps: json5 (runtime); no @raikeep deps — the foundation
   │
Cava-json (@raikeep/cava-json)
   ├─ deps: @raikeep/lastro, fflate, json5
   └─ JsonPit history/query/revision decisions on top of Lastro paths
   │
Bitola (@raikeep/bitola)
   ├─ deps: @raikeep/lastro, typescript (compiler API)
   └─ RAI024/RAI025/RAI026 source diagnostics (CI, Deno, Monaco)
```

For source checkouts, build Lastro first, then `npm install --no-save ../lastro`
in Cava or Bitola. Deno can import `npm:@raikeep/...@5.0.0`; previews use
`@bootstrap` / `@0.0.0-bootstrap.0`.

### Package READMEs

Each tool maintains its own `README.md`; there is no single combined README for
all three.

- [lastro/README.md](https://github.com/Burkhardt/RAIkeep/blob/main/lastro/README.md)
- [cava-json/README.md](https://github.com/Burkhardt/RAIkeep/blob/main/cava-json/README.md)
- [bitola/README.md](https://github.com/Burkhardt/RAIkeep/blob/main/bitola/README.md)

---

## 1. Lastro (`@raikeep/lastro`) — paths, cloud roles, ItemTree media naming

`lastro/src/index.ts` exports:

- **`RaiPath` / `RaiRelPath`** — absolute / relative path wrappers with validation,
  NFC segment normalization, and `mkdir()`.
- **`Os`** — configuration loading (JSON5) from a prioritized list:
  `JSONPIT_CONFIG` / `RAIKEEP_CONFIG` env → `~/.config/RAIkeep.json5` →
  `~/.config/umgodi.json5` → `XDG_CONFIG_HOME/umgodi/config.json5`. Resolves
  `Cloud.*` roots, `LiveDataCloud`/`TestDataCloud`/`LiveMediaCloud`/`TestMediaCloud`,
  `TempDir`, and `DefaultCloudOrder`. `cloudFor(directory)` maps a physical path back
  to its configured provider (longest root prefix match).
- **`RaiFile` / `TextFile`** — filesystem primitives. `writeNewDurable` uses
  `openSync("wx")` + `fsync` (exclusive creation, no swap/rename pit writes);
  `TextFile.writeInPlace` writes replicated files in place per the JsonPit
  persistence contract; `writeAllText` uses temp + atomic `renameSync` for full
  snapshots.
- **`deriveTree(id)`** — 8-char `topdir` + 10-char `subdir` grapheme-cluster
  prefixes (NFC, `con` → `C0N`), e.g. `Westvi2602 → Westvi26/Westvi2602`,
  `Show_201 → Show_201/Show_201`.
- **`ItemTreePath extends RaiPath`** — `root + deriveTree(id)` with
  `storageItemId`, `topdir`, `subdir`.
- **`ImageFile` / `ImageTreeFile` / `ItemTreeTextFile`** — media and sidecar
  naming under an ItemTree home.
- **`composeName(itemId, imageNumber?, nameExt?, ext?)`** — `ID_NNN[_NameExt].ext`;
  **`parseFile`** / **`auditIdentity`** — reverse-parse a filename into
  `{itemId, imageNumber, nameExt, ext, convention}` and report ambiguity
  (Structured vs Legacy vs ItemTemplate).
- **Track/album helpers** — `formatVnr(n)`, `extractTrailingVnr(id)`,
  `compactShowToAlbum8(show)` (CR093 Album8), `resolveNextVnr(used, preferred)`
  over slots `01..99` (throws `RangeError` on exhaustion).

**Entry point:** `lastro/src/cli.ts` exposes `CliHelpStyle` (shared glyph /
space-padded help styling, reused by Bitola's CLI). No `bin` in `package.json` —
it is a library consumed by Cava and Bitola.

### CR093 / 4.9.0 note
The 5.0.0 provider report notes `RaiFile.Ext` and `ImageTreeFile.Ext` return `""`
(not `null`) for extensionless names; consumers use `string.IsNullOrEmpty` / `.Length
=== 0`. Lastro's `extension()` enforces `^[a-zA-Z0-9]+$` and returns `""` for
extensionless names.

---

## 2. Cava-json (`@raikeep/cava-json`) — native TS JsonPit: history, query, revision decisions

This is the TypeScript counterpart of the C# `JsonPit`/`pits` and the Python
`umgodi` (`jpit`). It exposes both a programmatic API and a CLI (`cava`, bin →
`dist/cli.js`).

### Source files

| File | Responsibility |
|---|---|
| `src/index.ts` | Public API: `PitFile`, `PitTiming`, `PitItem`, `PitItems`, `rowOf`, `revisionId`, `encode`, `decode`, `batches`, `predicate`, `projection`, plus `Os`/`RaiPath` re-exports from Lastro |
| `src/protocol.ts` | Core data model: `Row`, `Document`, `PitItem`, `PitItems`, `revisionId` (SHA-256 `r1-<hex>`), lossless `Real` doubles, sparse-patch merge/tombstone logic |
| `src/query.ts` | `predicate` / `projection` — `--where` / `--select` evaluation |
| `src/storage.ts` | `PitFile`, `Ticket`, `owner` — pit file & Master/Process ticket handling (no auxiliary locks) |
| `src/maintenance.ts` | ChangeFile / receipt / cleanup maintenance |
| `src/help.ts` | CLI help text |
| `src/cli.ts` | `cava` CLI entry point |

### Revision / decision model (directly relevant to CR101)

`protocol.ts` already implements the revision-aware replay CR101 proposes:

- `revisionId(row)` = `"r1-" + sha256(canonical encoded row with Modified as ticks)`
  — deterministic, content-derived, includes item ID + original 100-ns timestamp +
  deletion state + sparse payload; excludes file names, envelope shape, machine
  identity, and later revocation status.
- `PitItems.push(row)` — dedupes by revisionId, sorts by `Modified` desc.
- `revoked()` — evaluates decision records (`marker = "$JsonPitDecision"`, format
  `JsonPit/4.8`) with action `Revoke`/`Reinstate`; tie-break: latest `Modified` +
  action rank (Revoke > Reinstate) + `DecisionId`.
- `project(at?, omit, deleted)` — inclusive `--at` cutoff, omit set (the `--without`
  equivalent), revocation exclusion, deletion-marker handling, sparse merge with
  tombstones.
- `audit()` — returns `{Revisions: [{RevisionId, Status, Fragment}], Decisions: [...]}`
  for revision-aware history.

This is the TypeScript realization of CR101 Stage A (preview via `--without`) and
Stage B (revoke/reinstate decisions), running in parallel with C# `pits` and Python
`jpit`/`umgodi`.

---

## 3. Bitola (`@raikeep/bitola`) — TypeScript guardrails (CI, Deno, Monaco)

`@raikeep/bitola` is a **source analyzer** (not a runtime library). It uses the
TypeScript compiler API to scan `.ts`/`.tsx` source and emit diagnostics for three
rules:

| Rule | Severity | Flags | Preferred API |
|---|---|---|---|
| RAI024 | Warning | Hard-coded ItemTree prefix (`slice(0,8)`/`(10)`), manual stem parsing, regex on item IDs | Lastro `deriveTree(itemId).topdir` / `ItemTreePath` |
| RAI025 | Error | Direct `.pit` file access (`readTextFile("Driver.pit")`, etc.) | Cava read-only `Pit` |
| RAI026 | Error | File locks, mutexes, auxiliary claim files (`.cava-claim`, `.pit.lock`), staged replacement (`rename`/`writeNewDurable` on ticket paths), `wx`/`ax` exclusive modes on ticket paths | Optimistic `Master.flag` ticket, recheck ownership, write in place |

- Rule IDs hard-coded: `RAI024`, `RAI025`, `RAI026` (cross-platform parity with
  the Roslyn RaiGuard rule numbering).
- Supports `// bitola-ignore RAI026 -- <reason>` inline suppressions.
- Output: human-readable `file(line,col) RULE message. suggestion` or `--json`
  `{tool, version, ok, diagnostics[]}` with line/column spans for Monaco markers.
- Exit codes: 0 clean / warning-only, 1 gated findings, 2 invocation error;
  `--fail-on warning|error`.
- `bin: bitola → dist/cli.js`; also ships `./plugin → dist/plugin.js`
  (ESLint-style plugin with `rai024/rai025/rai026` rules).
- Depends on `@raikeep/lastro` (`CliHelpStyle`) and `typescript` (compiler API);
  does **not** depend on Cava at runtime (Cava rules are reimplemented as TS
  source patterns).

---

## How the TypeScript layer fits RAIkeep overall

1. **Parallel JsonPit engines** — C# `JsonPit`/`pits`, Python `umgodi`/`jpit`, and
   TypeScript `@raikeep/cava-json` (`cava`) all implement the same immutable-history,
   point-in-time projection, revocation/reinstatement decision model (CR100/CR101).
   Lastro's path/ItemTree conventions are shared across all three (the 5.0.0
   provider report notes byte-identical fixtures between C# RaiImage and Lastro).

2. **Tenant-scoped public contracts (CR069)** — the tagged
   `doc/CR069_AIA_to_RAIkeep_PitsCommand-Tenant-Scoping-and-Public-Contracts.md`
   describes the C# `PitsCommandOptions.Tenant` / `PitRoot` contract (mutually
   exclusive, requires configured `CloudProvider`, no tenant-to-RaiPath conversion,
   process-local gate identity includes host+cloud+tenant+pit). This is the OsLib /
   PitSeeder side of the same boundary that Lastro's `Os.CloudRoot` / `cloudFor`
   and Cava's `PitFile`/`Ticket` implement in TypeScript.

3. **No file locks anywhere** — consistent with AGENTS.md and the CR010 / CR024
   persistence decisions: `Master.flag` is the only shared ticket; writes are
   in-place; ChangeFiles / receipts are exclusively created. Lastro's
   `writeNewDurable` / `writeInPlace` and Bitola's RAI026 enforce this in TS.

4. **Release & install** — all three at `5.0.0`, with `bootstrap` previews
   (`@raikeep/X@bootstrap` / `@0.0.0-bootstrap.0`) installable via npm; Deno can
   import `npm:@raikeep/...@5.0.0`.

5. **Entry points** — `cava` (CLI), `bitola` (CLI + ESLint plugin); Lastro is
   library-only. There is no umbrella entry point for the TS layer; each package is
   consumed independently or via `npx`.

The umbrella repo coordinates these with the .NET and Python components through
shared CRs, version alignment (`5.0.0` across the line), the `scripts/` validation
tooling, and the centralized `doc/` decision records — but the TypeScript packages
are released on npm independently of the `RAIkeep.slnx` / `release-chain.sh` .NET
chain.