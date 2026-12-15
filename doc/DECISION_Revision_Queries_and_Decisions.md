# CR101 · Preview, revoke and reinstate a whole revision

Adele and Rainer approved both stages for 4.8.0 in AIA commit `0ccab11`. This decision extends [the pit get contract](DECISION_Pit_Item_Get.md) for `pits`, `jpit` and `umgodi`. All three commands below accept the same options on each CLI. Use an explicit root or cloud for mutations.

## A disputed qualifying lap

A driver sets 81,430 ms, 81,650 ms, 80,410 ms and 80,530 ms. If only improvements are saved, excluding the third lap yields **81,430 ms**. Recording every lap as a separate item lets the caller rank the remaining laps and obtain **80,530 ms**. The engine projects stored facts. It cannot reconstruct unsaved laps or recalculate derived standings.

First inspect the audit and choose the full ID of the disputed fragment. The example assumes the caller has set `ROOT` and copied that ID into `R2`.

```sh
pits history Driver Verstappen -r "$ROOT" --revisions --json
jpit get Driver Verstappen -r "$ROOT" --without "$R2" --select BestLapTime
umgodi get Driver -r "$ROOT" --without "$R2" --where "Team == 'Blue'" --select Id,BestLapTime
pits revoke Driver Verstappen "$R2" -r "$ROOT" --reason "Track limits" --json
jpit reinstate Driver Verstappen "$R2" -r "$ROOT" --reason "Appeal upheld" --json
```

With a loaded pit and an operator-selected ID, the equivalent C# calls are

```csharp
var audit = Revisions.Audit(pit.HistoricItems["Verstappen"]);
var view = pit.GetWithout("Verstappen", new[] { r2 });
var rows = pit.Preview(new[] { r2 });
var ruling = pit.Revoke("Verstappen", r2, "Track limits");
var appeal = pit.Reinstate("Verstappen", r2, "Appeal upheld");
```

For Python, open a legacy pit with `default_max_count=0` when the query needs the complete retained history. The equivalent calls are

```python
from umgodi.revisions import audit

record = audit(pit.historic_items["Verstappen"].history)
view = pit.get_without("Verstappen", [r2])
rows = pit.preview([r2])
ruling = pit.revoke("Verstappen", r2, "Track limits")
appeal = pit.reinstate("Verstappen", r2, "Appeal upheld")
```

Use a read-only handle for preview and a clean, writable, flagged handle for decisions. Preview returns detached data. Never submit a projected item through Add. Use a sparse business change or an explicit decision. RAI011 covers both single-item and indexed collection previews.

## Why these choices

- One revision means the entire immutable fragment. A field-level reversal could split fields written as one business operation. Replacing an old snapshot would discard later independent work. Physical deletion could be undone by a late replica.
- Random IDs for existing fragments would require coordinated historical rewrites. The same content already replicated in different envelopes needs one identity. Require all 67 characters, including the `r1-` prefix and 64 hexadecimal digits. An abbreviated ID could acquire a second match after synchronization.
- Ordinary history remains a business array. `--revisions` returns separate `Revisions` and `Decisions` arrays so an application field named `RevisionId` stays inside its original `Fragment`. Each business row reports Active or Revoked. Status describes eligibility for replay, even if a later assignment supersedes a value.
- Resolve every exclusion within one pit and inclusive time cutoff. Missing, future or wrong-item targets fail the query. Repeated exclusions are harmless. Fold surviving fragments before filtering and selecting. A surviving deletion follows `--with-deleted`. An empty history has no result. Cross-pit `--wwwa` exclusions remain unsupported.
- Revoke and Reinstate append a reasoned decision. The maximum tuple of UTC ticks, revocation priority and ordinal DecisionId wins per target. Every distinct ruling remains auditable. An effective repeat returns Unchanged. Wrote and PublishedAsChanges describe local persistence, never remote delivery.

## Identity and storage

The [shared vectors](../JsonPit/JsonPit.Tests/cr101-identity.json) define the preimage and expected digest. Replace Modified with integer UTC ticks at 100 ns precision. Encode recursively as ASCII. Null, true and false are n, t and f. Prefix integer decimal with i, big-endian binary64 hex with d and UTF-8 hex with s. Terminate each of those three forms with a semicolon. Arrays concatenate members inside square brackets. Objects concatenate encoded key and value pairs inside braces in UTF-16 ordinal key order. Use lowercase hex throughout and SHA-256 over those bytes. No filename, location or decision state enters the digest.

The canonical envelope has Format equal to JsonPit/4.8 and Histories holding the original nested groups. A decision occupies a separate row in the target item's history. Its reserved `$JsonPitDecision` object contains Format, DecisionId, RevisionId, Action, Actor and Reason. The row supplies Id and the decision's own Modified. Keep all retained rows on enabled pits. An unavailable target remains unavailable until a valid original arrives. Do not invent a substitute timestamp.

## Operator migration

1. Back up the pit and pending files. Drain old writers, isolate offline replicas and upgrade every CLI, daemon and embedded reader including AIA. Verify versions before allowing the first decision. A previously opened legacy process cannot be fenced by a file header it never rereads.
2. After fleet provisioning, set `RAIKEEP_ENABLE_REVOCATIONS=1` for the first revocation only. The owner must obtain Master, persist the versioned envelope and verify the target. If interrupted, a pit can be enabled without a decision. Check audit before retry. Subsequent decisions use standard ticket and ChangeFile handling. Ordinary reads require no opt-in or migration.
3. Keep the upgraded readers after activation. A legacy array reader rejects the envelope. Downgrading binaries alone cannot restore access. Quiesce all replicas before a coordinated pre-activation restore, reconcile later writes and pending ChangeFiles, and retain the upgraded audit for review.
