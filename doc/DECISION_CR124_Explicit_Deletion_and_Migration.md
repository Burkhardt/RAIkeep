# CR124 · Explicit deletion and migration

[Approved request at 88d6911](https://github.com/Burkhardt/AOAIM/blob/88d6911/doc/CR124_AOAIM_to_RAIkeep_Explicit_Deletion_and_Null_Properties.md) · [Vasco’s additional cases](https://github.com/Burkhardt/AOAIM/blob/main/doc/PROMPT_VASCO_TO_SEBASTIAN_CR124_AND_LOST_VALUES.md)

## Choose the operation by intent

| Intent | Public operation | Result |
| --- | --- | --- |
| Change part of an object | Sparse Add, SetProperty, ExtendWith or Merge | Objects merge recursively. Omitted keys remain intact. |
| Replace a value | Assign the entire property on the live item | The assigned value replaces the old one. Omitted members of that value disappear. |
| Remove a property | DeleteProperty on the live item | The name is literal, including any dots. |
| Remove a nested property | DeletePropertyPath on the live item | Dots separate path components. Siblings survive. Empty parents are pruned. |
| Remove the item | Explicit item deletion | The historical revisions remain readable. |
| Supply a null property, raw removal or detached tombstone | Rejected | Correct the input before retrying. |

A patch of `{"Votes":{"p1":{"Accepted":"7"}}}` keeps p1's previous Rejected value and all p2 votes. Assigning `item.Votes.p1 = { Accepted: "7" }` replaces p1's entry, including removal of Rejected. It leaves p2 intact. Assigning the entire Votes object with only p1 removes p2. Use a patch when editing one field.

**Empty lists replace stored lists.** A DTO initialized with `Votes = []` can clear every vote while setting Prepared. A sparse change containing only Prepared avoids that risk. An empty object patch merges into an existing keyed object without removing entries. False, zero and empty strings are also values. Array contents such as `[1,null,{"a":null}]` remain data.

## Migrate writes

Public changes reject null properties anywhere in a merged object. Treating null as a request to delete can silently erase a subtree when a DTO member was never initialized. Silently skipping null hides the same caller error. Send a sparse object, or deliberately omit unchanged members during serialization. The engine validates the data it receives. It cannot infer a relationship between School and SchoolName.

```csharp
var item = pit[id];
item.SetProperty(new { Prepared = true });
item.DeletePropertyPath("Who.A");
```

```python
item = pit[key]
item.set_property({"Prepared": True})
item.delete_property_path("Who.A")
```

```ts
const item = pit.get(id)!;
item.extendWith({ Prepared: true });
item.deletePropertyPath("Who.A");
```

Use the normal save boundary. Each example makes two independently revocable revisions when both values change. There is no combined operation, detached delete followed by Add, or transaction across the two calls. Use the explicit delete on the live handle without re-adding it. In Cava a direct edit is checked on flush, including the flush before either deletion method. Catch errors at the write and flush boundaries. Use the reported path to correct the caller.

Cava accepts ordinary JSON data and validates the result of a callable `toJSON()`. Dates become ISO UTC strings. Convert Map and Set deliberately. Classes, even ones with public fields, need an explicit conversion. C# typed SetProperty and PitItem construction now serialize dates as ISO 8601, preserving DateTimeOffset offsets. Existing date strings are unchanged.

## CLI and history

The same input policy applies to `pits`, `jpit`, `umgodi` and `cava`. Remove unwanted nulls from seed sources deliberately. A bad row rejects the submission before writes, including grouped WWWA input. Check exit status and surface the diagnostic. Use the existing commands for removal, for example with a configured local root:

```sh
pits delete-property Person A Who.A -r "$ROOT"
jpit delete-item Person A -r "$ROOT"
```

No new switches. A legacy null switch would make the same file destructive depending on invocation. The existing historical import APIs remain available for actual historical fragments. Python callers importing old tombstones should use `add_historical`. No history conversion, new ticket protocol or change to RevisionId is required. CR015 tombstones retain their meaning on replay.

## Consumer work before adoption

The following owners and paths come from the approved §R6 audit. The analyzers report recognizable cases only. Check dynamically constructed payloads, scripts and exception handlers separately.

- Zébio owns AOAIM. Migrate detached deletes in SparsePatch, ActivityController, StereotypeController and ObjectInstantiator, including UnbindFiller raw removal. Review SparsePatch callers in PersonLifecycle, ExternalIdentities, EngenhoReconciliation and PersonController.
- Sipho owns AfricaStage. Review SubscriberController Merge and RemoveFromList, ActivityPitWriter and ChatMediaMigration. The candidate scan also found AfricaStage.Api.Tests/PitMutationSemanticsTests.cs line 140. Replace the old Namespace clearing example with explicit deletion and assert refusal of a supplied null separately.
- Rita owns Engenho. Surface rejected run_logger.ts rows instead of swallowing exceptions.
- Palco/Studio scripts and external consumers were outside the audit. Passing RAI049 alone cannot establish runtime safety.
