# Draft change request — Explicit deletion and null properties in JsonPit

| Field | Value |
| --- | --- |
| Requirer and acceptance owner | Vasco (7015) |
| Provider and drafter | Sebastian (7021), RAIkeep Custodian |
| Sponsor | Dr. Rainer Burkhardt (RAI) |
| Status | Draft for Vasco’s approval. CR number pending allocation. |
| Baseline | RAIkeep v5.2.0 |
| Proposed delivery | Dedicated v5.2.2 bugfix following CR123 v5.2.1, subject to consumer review. RAI runs Engenho. |

## 1. Decision requested

Approve one public write contract for C#, Python and TypeScript. **Omit a property to preserve it. Supply a value to set it. Call an explicit deletion method to remove it. Reject a supplied null property before changing anything.** Keep the historical representation of deletions intact.

Vasco, please confirm the public contract, the treatment of arrays in R1, and the proposed way to preserve consumer guarantees G05 and G07 in R3. Please identify any caller that depends on sending null to delete, including through JSON seed files. Approval of this request authorizes the contract. Final acceptance follows review of provider evidence.

## 2. Defect and reproduction

On v5.2.0, start with an item containing `{"What":{"Target":["Show1"]}}`. Vasco reproduced the following on a scratch Pit.

```csharp
pit[id].SetProperty(new { Prepared = true, What = (object?)null });
```

The serialized patch contains `{"Prepared":true,"What":null}`. Applying it removes the whole What subtree. A default-initialized nullable DTO member can have the same effect. The caller may never have intended to touch What. Suppressing nulls in one serializer would conceal mistakes and leave other write paths exposed.

[CR015](CR015_AIA_to_RAIkeep_Nested_Property_Tombstones_and_CLI_Delete.md) specifies the meaning of stored tombstones. This request changes how a new tombstone may enter history. It preserves how an existing one is interpreted.

## 3. Requirements

### R1 — Validate the complete public change

1. Apply the same rule to Add, bulk add, constructors accepting business values, SetProperty, ItemProperty, Extend, ExtendWith, Merge, their language equivalents and the seed/add paths of pits, umgodi, jpit and cava. Include JSON text, JSON5 where supported, JObject, dictionaries, typed objects and live handles. Validate the payload the caller actually supplies. A serializer that deliberately omits a member produces an omission.
2. Reject a null business property at any object merge depth. Keep false, zero, empty strings, empty arrays and valid empty objects legal. Arrays replace a value as a unit. Preserve literal null elements and nulls inside array data where these have no tombstone meaning. Keep the existing rejection of unsupported values such as JavaScript undefined.
3. Reject a null item and attempts to inject lifecycle fields or a detached item tombstone. Keep existing identity, protected-field and live-owner checks. A valid sparse change may introduce a previously unknown property. Never infer that School and SchoolName are related.
4. Validate live mutations at the first observable mutation or flush boundary. A direct assignment of null or raw removal must not bypass the explicit deletion API. Restore the accepted state on rejection. Keep previously accepted work intact.
5. Return an actionable exception identifying the offending property path and explaining omission and explicit deletion. CLIs return nonzero with a diagnostic and preserve their machine-output contracts. Do not include unrelated payload contents in diagnostics.

### R2 — Reject the whole invalid operation

Validate every row before applying a batch, including grouped seed sources. An invalid member rejects the entire submitted operation. No partial update, new revision, changed Modified timestamp, dirty fragment, ChangeFile, or persisted change may result from the rejected input. Verify the outcome through the original live handle, a fresh read, history and save/reopen. This is a validation guarantee. It does not introduce distributed transactions, locks or new ticket protocols.

### R3 — Preserve explicit deletion and existing consumer guarantees

Keep literal top-level DeleteProperty distinct from dotted DeletePropertyPath. Keep explicit whole-item deletion. Preserve nested sibling values, pruning of empty parents, reintroduction and time travel.

The [consumer matrix](AIA_CONSUMER_GUARANTEES.md) guarantees deletion by ID without reading a full record (G05) and setting one property while deleting another in one revision (G07). Existing C# and Python tests build a detached delta containing a tombstone and pass it to Add. Rejecting that pattern requires a supported migration.

**Proposed API for Vasco’s review** — expose an explicit Pit-level deletion by ID and path, with optional validated accompanying values. Equivalent spellings follow each language. For example, the proposed C# call below must create exactly one sparse revision.

```csharp
pit.DeletePropertyPath("A1", "UseCase", new { Status = "Doing" });
```

Reject any null in the accompanying values and conflicting set/delete paths before mutation. The engine alone inserts the requested tombstone. Keep the ordinary item-level deletion methods and CLI delete commands. Do not split G07 into two writes, weaken its assertions, or require a read-modify-write cycle.

### R4 — Maintain historical and cross-engine compatibility

Keep the existing file format, tombstone representation, RevisionId calculation, decision semantics, historical import and replay. Ordinary live writes must not access a replay bypass. Read existing CR015 histories and CR100 single and batched ChangeFiles correctly in all three engines. Verify CR101 projection before and after a deletion, exclusion, revocation and reinstatement. No data migration or history rewrite.

### R5 — Add a shared analyzer diagnostic

Reserve RAI049 subject to catalog confirmation. RaiGuard/rail, Vikela including its Pylint integration, and Bitola including its lint plugin report definite implicit deletions as errors. Cover recognizable Pit calls with literal null or None, nested literals, constant JSON and demonstrably deleted detached items. Keep valid omissions, explicit deletion, array data, unrelated application methods and runtime-unknown values free of false positives. Runtime enforcement remains mandatory. Add positive and negative tests per analyzer.

### R6 — Consumer migration and documentation

Audit RAIkeep, AOAIM, AfricaStage and Engenho before shipping. Record confirmed callers, unclear cases and migration owners. Callers must omit unchanged properties deliberately, provide real values, or use explicit deletion. Record the public API and CLI decision, alternatives considered, examples and compatibility impact. Flag the behavior change in the provider release notes even though storage remains compatible. Escalate any unresolved dependency before the coordinated release.

## 4. Required regression examples

Run each row independently from the stated initial state. Compare the complete projection and history. Every rejection must leave the original state and revision count unchanged.

| Case | Initial business properties | Submitted change | Expected result |
| --- | --- | --- | --- |
| A1 — RAI, introduce School | `{"SchoolName":"Correia Middle School"}` | `{"School":"PLHS"}` | Add School with PLHS. Retain SchoolName exactly. |
| A2 — RAI, invalid introduction | Same as A1 | `{"School":"PLHS","SchoolName":null}` | Throw. School remains absent. SchoolName remains Correia Middle School. |
| B1 — update School | `{"School":"CMS","SchoolName":"Correia Middle School"}` | `{"School":"PLHS"}` | Change CMS to PLHS. Retain SchoolName exactly. |
| B2 — invalid update | Same as B1 | `{"School":"PLHS","SchoolName":null}` | Throw. School remains CMS. SchoolName remains Correia Middle School. |
| C — valid pair | Same as A1 or B1 | `{"School":"PLHS","SchoolName":"Point Loma High School"}` | Both values present in one revision. |
| D — Vasco | `{"What":{"Target":["Show1"]}}` | `{"Prepared":true,"What":null}` | Throw. Prepared remains absent. What.Target remains intact. |
| E — nested null | Same as D | `{"What":{"Target":null}}` | Throw. No subtree removed. |
| F — explicit deletion | Same as B1 | DeleteProperty("SchoolName") | School remains CMS. Historical SchoolName remains readable. |

## 5. Acceptance criteria

- **AC-1** — A1 through F run as native tests against a common specification in all three engines. Include Vasco’s exact C# anonymous object and a default-null DTO. Verify valid scalar and array boundaries.
- **AC-2** — Exercise every public input family, detached tombstones, direct live edits and invalid final rows in otherwise valid batches. Verify unchanged history, dirty state and persisted data. All four CLI names reject invalid input and support explicit deletion.
- **AC-3** — G05 and G07 pass in all three languages, including the one-revision assertion. Test conflicting paths, siblings, literal dots, item deletion and restoration.
- **AC-4** — Old persisted and replayed tombstones remain effective across engines, including CR100 and CR101 cases. Use isolated local fixtures. Rita owns live cross-host timing through Engenho.
- **AC-5** — Positive and negative analyzer fixtures pass, with runtime tests for unknown values. Report consumer findings and disposition.
- **AC-6** — Provider submits the decision, migration guide, test totals, skips, outstanding risks and commit references to Vasco. RAI controls preparation, publication and provisioning through Engenho.

## 6. Approval record

Pending Vasco (7015). Record any amendments, allocated CR number and approved target before formal acceptance. CR123 remains independent.
