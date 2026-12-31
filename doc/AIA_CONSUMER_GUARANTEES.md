# RAIkeep coverage of AIA’s thirteen storage guarantees

Source — Zébio’s `AIA/doc/PROMPT_ZEBIO_TO_CODEX_RAIKEEP_GUARANTEES_AIA_NO_LONGER_TESTS.md`, AIA v1.9.39. AIA retains HTTP authorization, request compatibility and per-pit reporting. RAIkeep owns engine behavior. Engenho owns actual cross-machine propagation and timing.

## Coverage matrix

G numbers reference the new [C# cases](../JsonPit/JsonPit.Tests/ConsumerContractTests.cs) and [Python cases](../umgodi-json/tests/test_consumer_contract.py). Other entries reference existing evidence. Rows 8–11 also require the [Engenho evidence described for Rita](PROMPT_RAIKEEP_TO_RITA_CONSUMER_GUARANTEES.md) to establish behavior across hosts.

| # | Guarantee | JsonPit / pits | umgodi-json / jpit |
| --- | --- | --- | --- |
| 1 | Re-adding a live handle cannot overwrite a concurrent rename | [LiveReAddIsFlushOnlyAndDetachedCopyIsRejected][guard] plus [stale replica][peer] | [test_cr077_readding_live_handle_is_not_full_snapshot_write][live] plus [peer writer][peer] |
| 2 | A sparse edit preserves a concurrent edit to another field | [StaleReplicaWritesKeepOtherFieldsAndPersistTombstones][peer] | [Cross-language peer][peer] and [sparse add preserving live identity][live] |
| 3 | Latest delta contains only edited fields plus metadata | [Stale replica revision keys][peer] | [test_original_aliases_append_sparse_fragments_without_changing_earlier_history][live] |
| 4 | Adding Auditor preserves Owner and Observer | G04 | G04 |
| 5 | Deleting one nested key on the real object records only that key. | [G05](../JsonPit/JsonPit.Tests/ExplicitDeletionTests.cs) | G05 |
| 6 | A shorter array replaces the whole previous array | G06 | G06 |
| 7 | A set and a deletion are two revisions, each of which can be revoked alone. | G07 | G07 |
| 8 | Flagged cloud Wrote publishes ordinary changes before canonical save | [Publish before Save](../JsonPit/JsonPit.Persistence.cs) and [fork test][fork] | [Publish before canonical store](../umgodi-json/umgodi/store.py) and [fork test][fork] |
| 9 | Foreign ticket yields PublishedAsChanges and preserves canonical bytes | [ForeignTicketReportsOnlyDurableFragments](../JsonPit/JsonPit.Tests/SaveOutcomeTests.cs) and [collision test](../JsonPit/JsonPit.Tests/CR090Tests.cs) | [test_foreign_lease_reports_only_published_fragments](../umgodi-json/tests/test_save_outcome.py) |
| 10 | Adopt peer payload, then persist another edit | G10 Reload and reopen | G10 load and reopen |
| 11 | Losing ownership preserves unsaved edits during refresh | G11 Reload publishes changes | G11 load retains dirty data for explicit save |
| 12 | Same item re-added after ExtendWith exposes the edit | [LiveReAddIsFlushOnlyAndDetachedCopyIsRejected][guard] | G12 |
| 13 | Point-in-time export includes both at and exported | [SinglePitJson_AtCutoff_UsesNativeHistoryAndEmitsEnvelope](../PitSeeder/pits.Tests/PointInTimeExportTests.cs) | [test_point_in_time_directory_export_uses_the_csharp_envelope](../umgodi-json/tests/test_cli_export.py) |

[CR124](DECISION_CR124_Explicit_Deletion_and_Migration.md) updates G05 and G07. See the [Cava kept-handle tests](../cava-json/tests/engine.test.mjs), [independent revocations](../tests/cr102/test_cli_contract.py) and [three writers × four readers](../tests/cr102/parity.py).

## Original verification scope

Five new .NET cases and seven Python cases passed with zero skips. These single-host tests exercise merge and ticket transitions without waiting for synchronization. C# uses local directories. Python uses the existing isolated TestDataCloud fixture. G10 and G11 supply peer state directly. C# exercises AIA’s Reload() entry point. Python has load() and saves explicitly. G10 exercises the foreign-owner outcome with a real edit so a clean no-op cannot pass.

Existing tests were reviewed separately. Row 8 combines implementation order with fork recovery evidence. This pass did not measure remote arrival, rerun the fleet suite or certify a new Engenho receipt.

[guard]: ../JsonPit/JsonPit.Tests/MutationGuardrailContractTests.cs
[peer]: ../JsonPit/JsonPit.Tests/CrossLanguageMutationTests.cs
[live]: ../umgodi-json/tests/test_live_references.py
[fork]: ../tests/cr101/fork.py
