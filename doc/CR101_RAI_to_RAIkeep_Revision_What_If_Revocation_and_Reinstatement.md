# CR101 — Preview, revoke and reinstate a JsonPit revision

**Status** · Proposed for PM review. CR101 is provisional pending allocation.  
**Date** · 14 December 2026  
**Requester** · Dr. Rainer Burkhardt (RAI)  
**Provider** · RAIkeep — JsonPit, PitSeeder (`pits`), umgodi-json (`jpit`, `umgodi`)  
**Target release** · Unassigned  
**Parent CR** · None. Builds on [CR098 item queries](DECISION_Pit_Item_Get.md) and [CR100 replay and durability](RAIkeep_RELEASE_NOTES_v4.7.7.md).

## 1. Objective and decision requested

A user who discovers a disputed change should be able to preview its effect, withdraw it if the dispute succeeds, and restore it on appeal. Later independent changes must survive. An auditor must be able to see what was recorded and when each decision took effect.

**Recommendation** — Approve two stages with separate release decisions.

| Stage | User outcome | Condition for release |
| --- | --- | --- |
| A · Read-only preview | Identify a revision and ask what the item or collection would look like without it. | C# and Python agree on revision identity and results. Existing pits require no rewrite. |
| B · Persistent decisions | Revoke or reinstate one revision with a recorded reason. | All participating readers and writers understand the decisions. Mixed-version safety and recovery have been demonstrated. |

Stage A is useful independently. If Stage B needs a storage-format change, the team can ship previews while that decision is under review.

### The qualifying example

A driver sets four lap times. The application writes a revision only when the driver improves their personal best.

| Lap | Time | Revision saved |
| ---: | ---: | --- |
| 1 | 1:21.430 | R1 |
| 2 | 1:21.650 | — |
| 3 | 1:20.410 | R2 |
| 4 | 1:20.530 | — |

Exclude R2 and JsonPit correctly returns **1:21.430**. The best remaining lap on the track is **1:20.530**. The difference is the missing fourth lap. To assess a track-limits appeal, record every lap and let the application rank eligible times. At millisecond precision, a rival needs **1:20.529** or faster to beat that remaining lap outright.

If each lap has its own item ID, today's `get --where` can already exclude one lap. This proposal addresses a different question within a single item's history. For example, a correction changed a driver's time and a later revision changed the team name. Withdrawing the time correction must preserve the new team name.

## 2. Desired behavior and constraints

### R1 · Identify a recorded revision consistently

A revision is one immutable historical fragment for one item. It may affect several properties. A save, ChangeFile or batch may contain many revisions. The first release excludes whole revisions only.

- Offer `history <Pit> <ItemId> --revisions` in all three CLIs. Keep ordinary history output unchanged. Return each original fragment alongside its full `RevisionId` and effective status. Keep metadata separate from user properties, including a user property named `RevisionId`.
- Prefer a versioned SHA-256 identifier derived from canonical fragment content, including the item ID, original 100 ns timestamp, deletion state and sparse payload. Exclude file names, envelope shape, machine identity and later revocation status. Resolve identifiers within the selected pit.
- Specify canonical bytes in a shared test fixture before adoption. Include Unicode, numeric representations, nested properties, nulls, timestamp offsets and equal timestamps. Identical replay yields one identity. Different revisions at the same instant must remain individually addressable.
- A timestamp alone is ambiguous. Assigning fresh GUIDs independently to existing data would give the same revision different identities on different hosts. If deterministic identity cannot be proven, return to PM review before introducing persisted IDs or migration.

### R2 · Preview without side effects

Add repeatable `--without <RevisionId>` to `get`. Provide equivalent detached reads in both libraries. The examples use R1 and R2 as explanatory labels. Callers supply the full identifiers returned by history.

```sh
pits history Driver Verstappen --revisions
pits get Driver Verstappen --without "$R2" --select BestLapTime
jpit get Driver Verstappen --at 2026-12-14T12:00:00Z --without "$R2"
umgodi get Driver --without "$R1" --without "$R2" --where "Team == 'Blue'" --select Id,Team
```

1. Resolve the retained history, including validated pending ChangeFiles, using the existing read-only path. Apply the inclusive `--at` cutoff to both business revisions and decisions.
2. Determine which revisions are revoked at that instant. Temporarily exclude the requested revisions as well. Repeated exclusions and exclusion of an already revoked revision are idempotent.
3. Run the existing projection rules on the remaining revisions. Preserve ordering, sparse patches, nested property deletion, item deletion and subsequent recreation. Then apply `--where` and `--select`. Retain the CR098 restriction against combining an exact item ID with `--where`.
4. If no revision remains, use the existing missing-item result for an exact lookup and omit the item from collections. Honor `--with-deleted` for a remaining deletion marker. Reject malformed, ambiguous, unavailable, wrong-item or future identifiers before returning results. Never silently return an unchanged answer for an unresolved request.

Previews acquire no ticket, create no files or flags, and leave the live object and its dirty state untouched. A hypothetical result must never be written back as a whole item. Limit the first release to one named pit per query. Reject `--wwwa` with `--without` pending a cross-pit identity contract.

### R3 · Record a revocation or reinstatement

```sh
pits revoke Driver Verstappen "$R2" --reason "Track limits exceeded"
jpit reinstate Driver Verstappen "$R2" --reason "Stewards reversed decision"
```

Both libraries and all three CLIs must support both operations. Append an immutable decision with its own identity, target item and revision, action, effective timestamp, reason and available actor or process identity. Require a nonblank reason. Return the effective status and persistence outcome. Never edit the original fragment, set its existing `Deleted` bit, or replace the current item with an old snapshot.

An item deletion ends an item's lifetime. A revocation excludes one revision during replay. Revoking a deletion can therefore expose earlier properties, including after recreation. The preview must show that outcome before a caller chooses to persist it. A later independent assignment to the same property still wins. Reinstatement restores the revision at its original position.

### R4 · Preserve auditability and deterministic replay

Ordinary reads, exports, searches, and library access must agree on effective state once Stage B is enabled. Revision-aware history must show the original data and all decisions, including superseded ones. An earlier `--at` query uses only decisions effective by that instant. Decision timestamps must remain distinct from the projected business revision's `Modified` value.

Only business revisions may be targeted. Reject unknown or mismatched targets. Repeating an already effective action locally returns an explicit unchanged result without another write. Concurrent decisions must converge regardless of delivery order. Proposed rule for each target is latest UTC tick wins, with revocation winning an exact tie and ordinal decision ID settling any remaining tie. Preserve all distinct decisions for audit.

A valid replicated decision may arrive before its target. Retain it until the target arrives and apply it on replay. Retention and cleanup must preserve enough history to honor every supported reinstatement. Report unavailable history explicitly. Do not promise recovery of previously discarded revisions.

### R5 · Protect distributed pits and existing clients

Use existing ticket ownership, propagation, CR100 publication, receipts and cleanup rules for decision writes. An accepted decision must remain recoverable after writer exit or a canonical fork. Replay of an older ChangeFile must never reactivate a revoked revision. Include decisions in canonical accounting before retiring evidence.

Before enabling Stage B, demonstrate how unsupported clients are prevented from reading an incorrect state or dropping decisions on save. If an older client can silently ignore a decision, require a coordinated upgrade and enforce isolation from old clients before activation. Document rollback limits. Until then keep persistent operations disabled. Stage A must work against existing retained history without changing the wire format.

### R6 · Deliver one public contract

Publish matching C# and Python examples, per-command help and machine-readable results and errors. Keep existing commands compatible when the new options are absent. Record the CLI decision, alternatives, migration and caller impact in the repository. Extend existing RaiGuard and Vikela protection against writing back edited projections to include the new reads.

## 3. Suggested acceptance tests

Run equivalent fixtures in C# and Python. Compare CLI behavior across `pits`, `jpit` and `umgodi`. Use the real configured TestDataCloud for cloud cases and isolated run directories. Report unavailable prerequisites separately.

| ID | Stage | Scenario and required evidence |
| --- | --- | --- |
| AC-1 | A | Read a legacy pit and flat and nested ChangeFiles on both engines. Match full IDs across replay, property ordering and equivalent timestamps. Distinguish different same-tick fragments. Preserve original bytes and ordinary history JSON. |
| AC-2 | A | Replay the qualifying example. Excluding R2 yields 81,430 ms. In a separate all-laps fixture, excluding lap 3 and ranking the remaining laps yields 80,530 ms. |
| AC-3 | A | Revisions set Zip to 8001, change it to 8002, then change only Email. Excluding the second returns 8001 and the latest Email. A subsequent Zip of 8003 still wins. Verify nested nulls, multiple exclusions, collection filtering and field selection. |
| AC-4 | A | Exercise an exact cutoff, future and unknown IDs, wrong item, duplicate IDs, missing history, deletion and recreation, and exclusion of the sole revision. Confirm zero writes, flags, tickets or live-object mutations, including on failure. |
| AC-5 | B | Record R1, R2, revocation and reinstatement at four successive instants. At each inclusive cutoff expect R1, R2, R1 and R2 respectively. Verify both reasons remain visible and original IDs and timestamps are unchanged. |
| AC-6 | B | Reject an empty reason and a decision targeting another decision. Repeat a request, deliver conflicting decisions in reverse order and deliver a decision before its target. Both engines must converge, including an exact timestamp tie. |
| AC-7 | B | Run both writer directions across two hosts, with and without the Master ticket. Inject publication failure and a canonical fork. Verify no false success, recovery after exit, unchanged receipt ages, post-grace canonical state and surviving decision history without pending files. |
| AC-8 | B | Prove an unsupported reader or writer cannot silently misinterpret an enabled pit. Demonstrate safe activation, rollback constraints and behavior at the retention boundary. |
| AC-9 | A and B | Verify help, JSON, error exits, existing callers and analyzer coverage. Report ordinary and hypothetical read timings on the same representative history. Confirm ordinary reads perform no additional disk writes. |

## 4. PM decision and handoff

Please decide whether to approve Stage A independently, endorse the Stage B direction subject to compatibility proof, and accept the proposed same-tick conflict rule and whole-revision scope. Assign the final CR number, requesting PM and release target before scheduling.

The provider's release notes must map each delivered requirement and acceptance test to evidence, explain deviations and identify deferred work. Requester acceptance closes the corresponding stage.
