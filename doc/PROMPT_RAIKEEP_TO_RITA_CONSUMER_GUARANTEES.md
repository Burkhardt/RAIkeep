# Rita — evidence for AIA guarantees 8–11 in Engenho

Please use the existing `engenho regression pit-sync` runner and [contract numbers](AIA_CONSUMER_GUARANTEES.md). Review existing receipts first. Collect missing evidence during the next scheduled run. No additional soak or expiry cycle is requested.

The six CR091 gates already measure read side effects, ticket litter, unmerged changes, faults, convergence and maintenance latency. A converged ID alone cannot tell us whether a writer acknowledged too early or a client lost an unsaved edit on reload.

## Evidence to capture

Use isolated run-owned pits on the same configured TestDataCloud on both hosts. Leave configuration, timing and live data untouched. Exercise both writer engines where available. Use an instrumented long-lived client for the reload cases. Separate CLI invocations discard the state under test.

| Guarantee | Action and evidence |
| --- | --- |
| 8 | On a flagged cloud save returning Wrote, correlate the unique revision with a validated ordinary ChangeFile and canonical payload. Record publication before canonical commit and acknowledgement using writer-side events if available. A later directory listing proves presence only. Report ordering as unobserved if instrumentation is absent. |
| 9 | While A demonstrably holds the ticket, B saves a distinct edit. Require PublishedAsChanges, matching ChangeFile content and unchanged canonical digest on B during the save. Keep other canonical writers idle during that assertion. |
| 10 | With B already open and clean, have A save. Once the peer revision is present in B’s canonical file, call Reload() on B or load() in Python. Check the peer field immediately, change a different field and require Wrote or PublishedAsChanges. |
| 11 | B holds the ticket and makes an unsaved edit. Arrange a legitimate transfer or loss of ownership without flushing B. Observe A’s ticket and new canonical field on B. Reload the same B instance and assert both fields before any further save. Persist remaining dirty data and verify both fields on both hosts at the existing convergence checkpoint. If handover flushed B first, mark this case unexercised. |

Use observed state and existing timeouts. Do not force tickets, shorten grace or add sleeps. Include per-case status, engine/build, hosts, provider, timing fingerprint, fixture version, revision identifiers, outcomes and relevant hashes in the receipt. Distinguish failed assertions from missing prerequisites or unobserved steps. Preserve the existing gate results.

Reuse matching receipts when code, fixture data, timing and host setup are unchanged. Report remaining gaps with the receipt path so RAIkeep can address any missing engine instrumentation. Keep timing and propagation checks in Engenho.
