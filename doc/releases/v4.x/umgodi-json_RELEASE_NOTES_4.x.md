# umgodi-json Release Notes 4.x

## 4.9.0

- Release version: `4.9.0`
- Coordination tag: `v4.9.0`

### Highlights
- umgodi-json 4.9.0 is the active Python distributed-persistence distribution, aligned with the coordinated RAIkeep 4.9.0 release.
- Expected command versions are jpit v4.9.0 and umgodi v4.9.0.
- umgodi-json passed 273 tests with four workers, 1 skipped, 0 failed.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.9.0` line.

---

## 4.8.0

- Release version: `4.8.0`
- Coordination tag: `v4.8.0`

### Highlights
- Added `get --without <RevisionId>` for detached previews excluding specified revisions, with `--json` output support.
- Added `history --revisions --json` exposing fragment status and full `r1-` SHA-256 IDs.
- Added `revoke` and `reinstate` commands for immutable whole-revision decisions with required nonblank reasons.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.8.0` line.

---

## 4.7.7

- Release version: `4.7.7`
- Coordination tag: `v4.7.7`

### Highlights
- Multi-fragment saves now publish flat ChangeFile arrays with full SHA-256 filenames, limited to 256 rows and 262,144 UTF-8 bytes per file, while single-item saves retain the prior [[fragment]] representation.
- CR100 batch encoding validates entire files, defers invalid rows, and preserves batches after ticket loss without receipts or canonical persistence.
- Nested and overlapping ChangeFile groups replay per-ID histories with newest-first ordering, idempotent repeated revisions, and preserved 100 ns timestamps.
- Python flagged cloud writers retain unlimited history by default; explicit retention limits still apply.
- New CR100 batch, nested history, and save-outcome tests cover byte limits, interruption, invalid input, exact ownership, and cross-engine history parity.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.7` line.

---

## 4.7.6

- Release version: `4.7.6`
- Coordination tag: `v4.7.6`

### Highlights
- umgodi-json 4.7.6 aligns with the coordinated RAIkeep 4.7.6 release and CR099 role-resolution changes.
- Test roles now use the explicit `TestDataCloud` configuration; legacy `TestCloud` is ignored and test roles never inherit a live provider.
- Cloud fixtures and preflight checks resolve the configured test data provider via `InqConfig.test_data_cloud` and `amafu list cloud <provider>`.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.6` line.

---

## 4.7.5

- Release version: `4.7.5`
- Coordination tag: `v4.7.5`

### Highlights
- Read and project records using jpit or umgodi get with --where, --select and tick-accurate --at. Pipe grep and history JSON to jq in the shell.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.5` line.

---

## 4.7.4

- Release version: `4.7.4`
- Coordination tag: `v4.7.4`

### Highlights
- The Python CLI and `pits` share the same `--window` help. A successful write claim creates the activity flag that this option retains.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.4` line.

---

## 4.7.3

- Release version: `4.7.3`
- Coordination tag: `v4.7.3`

### Highlights
- The development test runner uses four pytest workers and reports the twenty slowest cases.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.3` line.

---

## 4.7.2

- Release version: `4.7.2`
- Coordination tag: `v4.7.2`

### Highlights
- Align umgodi-json package metadata and current installation instructions with the coordinated 4.7.2 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.2` line.

---

## 4.7.1

- Release version: `4.7.1`
- Coordination tag: `v4.7.1`

### Highlights
- Require InqPath directory arguments for Pit construction; CLI file paths are translated before opening.
- Keep test Pits in run-owned Dropbox directories using the real configuration and realistic timing.
- Run Vikela over the repository before pytest, accounting for explicitly annotated negative tests.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.1` line.

---

## 4.7.0

- Release version: `4.7.0`
- Coordination tag: `v4.7.0`

### Highlights
- Coordinate canonical writes with calibrated tickets and report persistence outcomes. Align mutation and history commands with pits.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.0` line.

---

## 4.6.7

- Release version: `4.6.7`
- Coordination tag: `v4.6.7`

### Highlights
- Remove withdrawn signing-application notices and policy links from package documentation. No runtime behavior change.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.7` line.

---

## 4.6.6

- Release version: `4.6.6`
- Coordination tag: `v4.6.6`

### Highlights
- Update package documentation; no new runtime behavior.
- Add CR087 regression tests for five-minute and eight-day historical saves, current master leases, unchanged history timestamps and CLI cleanup of elapsed receipts.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.6` line.

---

## 4.6.5

- Release version: `4.6.5`
- Coordination tag: `v4.6.5`

### Highlights
- Use either `umgodi -h` or `jpit -h` to see the invoked name throughout the banner, usage lines, contextual examples, and window help.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.5` line.

---

## 4.6.4

- Release version: `4.6.4`
- Coordination tag: `v4.6.4`

### Highlights

- Verify canonical history and exact ownership before retiring changes. An ordinary writable open can retire an eligible backlog without rewriting the canonical file.
- Continues jsonpit-python under the umgodi import. Provides the jpit and umgodi commands and uses Inqaba for filesystem and configuration access.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.4` line.
