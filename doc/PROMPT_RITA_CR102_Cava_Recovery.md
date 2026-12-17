# Engenho handoff for CR102 AC-4

Rita, please extend the existing CR091 runner to include the 4.9.0 Cava
candidate with matched C# and Python builds. Run once when the candidate
is ready and retain the receipt. Reuse it while binaries, data, timing and
server setup are unchanged.

1. Verify both Themba and Ixhiba explicitly select DropboxData as
   TestDataCloud. Record tool hashes, node roles and effective timing.
   Stop if either role is missing or mismatched. Leave configuration alone.
2. Use a unique disposable pit on that drive. Exercise both directions,
   including a Cava master and a Cava non-master. Reproduce the competing
   canonical snapshots from Gate 5. Record every acknowledged ID and
   revision, plus a repeated ID in a batch and a CR101 decision on a
   disposable activated pit. Retain evidence of pre-acknowledgement batches.
3. Require convergence in all three engines. Verify pure reads create no
   flags. Check CR091 ticket, event and maintenance gates, including
   maintenance under 30 seconds. Record conflict copies without deleting them.
4. Let real receipts age for at least ten minutes, then apply maintenance
   and allow both hosts to settle. Check zero pending changes and receipts.
   Independently inspect each canonical file without ChangeFile replay.
   Compare IDs, histories and decision outcomes to the acknowledgement log.
5. Return the receipt and per-host totals to the custodian. Preserve failure
   evidence and clean only the run's own directory on success.

For release integration, support the three npm entries and dispatch
`publish-npm.yml` with release_ref `v4.9.0` only after approval. Lastro
must be indexed before Cava and Bitola install their exact Lastro dependency.

## Retry after Ixhiba-cava-3

Preserve the evidence from `JsonPitRegression/run-2026-12-17T01-48-03`.
Install matching builds on **both** hosts. Build Lastro before Cava
and include the revised JsonPit and umgodi-json. Use the ticket-only
candidate. The earlier TempDir workaround is superseded. Check that no
new .cava-claim file appears in the test pit. Use a new run directory and repeat
the same three-engine invocation with `--verify-expiry`. No legacy
`.cava-claim` cleanup is needed in the old run.

Require an empty `soak.writeErrors` array in addition to all six gates,
full receipt expiry, Gate5Pit recovery, DecisionPit revocation and all six
direct canonical checks. Record both installed build identifiers and the
new receipt path. Version 4.9.0 alone cannot distinguish the two builds.
