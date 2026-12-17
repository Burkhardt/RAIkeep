# ItemTree naming for Engenho, Tela and the workbench

> Superseded by [CR102 and the native TypeScript decision](DECISION_CR102_Native_TypeScript.md). The resolver below was an early proposal.

Proposal for Rita, Alan and Zébio based on AIA’s `REPORT_ZEBIO_HAND_ROLLED_ITEMTREE_NAMING.md`.
The analyzer warning is implemented. The API below is proposed.

## Resolve identity before changing paths

[ImageTreeFile](../RaiImage/ImageFile.cs) defaults to Legacy for the single-file
constructor. Explicit Structured parsing treats the numeric component in
`Show_201` as image number 201 on item `Show`. [ItemTreePath](../RaiImage/ItemTreePath.cs)
accepts an already chosen storage ID. It never needs to recover that ID by parsing a filename.

| Input and interpretation | Topdir | Subdir |
| --- | --- | --- |
| Opaque ID Show_201 | Show_201 | Show_201 |
| Structured Show_201 with parsed ItemId used as storage ID | Show | Show |
| Opaque ID Westvi2602 | Westvi26 | Westvi2602 |

Check existing paths and metadata read-only on representative legacy and compact
items. Preserve the catalogued storage ID. If both interpretations exist or neither
can be confirmed, return an ambiguity result. Never relocate media automatically.
Keep `storageItemId`, parsed fields and naming convention separate in the contract.

## Proposed ownership and interface

* RAIkeep owns a small, versioned, read-only resolver backed directly by RaiImage
  and OsLib. A batched JSON operation in iorg would let Deno and Python call it
  once per job. Give each request an ID and an explicit operation (parse file,
  derive tree from storage ID, compose structured name or resolve rendition).
  Return convention, storage ID, parsed fields where applicable, relative segments,
  basename and per-request errors. Keep absolute roots on the host.
* Engenho wraps this contract in a typed Deno module. Replace E1 and E2 and migrate
  E6 callers centrally. E5 needs one agreed validation policy for accepted IDs and
  extensions. Reject path separators and traversal before joining paths. Avoid
  silently stripping directories or extensions from opaque IDs.
* E3 and E4 include business policy. Agree on compact show mapping, video bands,
  collision handling and exhaustion first. Keep filesystem inventory, retry and
  reservation in Engenho. A free number observed by two jobs is not a reservation.
  Prefer sending the resolved target ID from AIA with a versioned mandate.
* For T1, T2, W1 and W2, serve a manifest with resolved album, playback, poster
  and rendition URLs. Browser clients need neither filesystem access nor a CLI.
  URL escaping, tenant authorization and origin selection stay with the server.

Use shared golden cases for both legacy interpretations, Westvi2602, an album
sidecar, dotted stems, zero padding, suffixes, composed/decomposed Unicode,
multi-code-point characters, invalid input and collisions. Compare exact paths
before switching writers. RaiImage counts normalized text elements. Engenho's
current substring implementation counts UTF-16 units. A full TypeScript port
would require ongoing parity tests for both parsing and filesystem semantics.

## Enforcement and migration

[RaiGuard](../RaiGuard/ARCHITECTURE_RULES.md#rai024) and
[Vikela](../vikela/docs/rules.md#rai024) now share RAI024. Zébio's six-file
inspection produced 12 warnings including A1 and A4–A9. A4 was detected at the
split. A2's numeric policy and A3's mandate fields do not independently establish
manual filename construction. Check those via contract tests when the mandate
is agreed. No automated renames or edits to consumers.

For Engenho start with a [Deno lint plugin](https://docs.deno.com/runtime/reference/lint_plugins/)
for ItemId prefix operations, regex parsing and template composition. For typed
analysis use [typescript-eslint custom rules](https://typescript-eslint.io/developers/custom-rules/)
with the TypeScript checker to recognize imported symbols and typed IDs across
aliases. Check that the project resolves Deno imports before relying on types.
Share positive and negative fixtures across runners. Exempt only the resolver
implementation. Warn first and gate new violations after a supported migration
path exists. Generic string slicing and unrelated numeric ranges remain legal.
