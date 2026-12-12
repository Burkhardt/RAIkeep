# CR091 Gate 5 — acknowledged cloud write missing from the canonical pit

**Status.** Incident reproduced on RAIkeep 4.7.6. Proposed persistence change for review.

## Evidence from December 11, 2026

Engenho run `f4a36753-4e1d-4a40-81cb-5be097e4a319` recorded 52 successful writes on DropboxData. Gate 5 found only `Themba-pits-1` missing from exports on both Themba and Ixhiba. Expiry verification passed.

| File on each host | SHA-256 prefix | Contents |
| --- | --- | --- |
| `RegressionPit.pit` | `773c03cf7d29e2ae` | 1,200 baseline IDs and 51 acknowledged soak IDs |
| `RegressionPit (Themba's conflicted copy 2026-12-11).pit` | `307d46de85cb45d7` | The same baseline IDs plus the missing acknowledged write |

The first write is present with its original timestamp, `2026-12-11T22:55:12.4557769+00:00`. The fork was visible during the soak. The receipt does not establish which sync event created it, which process first saw it, or what order Dropbox delivered the canonical file and ticket to each participant.

## Why ordinary maintenance cannot repair this run

CR003 excludes noncanonical pit copies as automatic recovery input. CR090 returns the ticket after an in-place canonical save and avoids redundant per-fragment files on clean disposal. An acknowledged write can therefore survive only in the provider’s conflict copy after a process exits. Increasing a propagation timeout does not supply missing recovery evidence. [CR003 recovery contract](JsonPit-CONCEPT-Live-Split-Master-Recovery.md)

## Verified recovery on isolated copies

I copied the two retained snapshots from Themba over read-only SSH and checked their hash prefixes against the incident inventory. In two separate temporary directories, normal exports first reproduced the 51/52 result. I selected just the single historical fragment for the missing ID, encoded it as a normal checksummed change file and ran ticketed maintenance. Both `pits maintain --apply` and `jpit maintain --apply` independently restored 52/52. The on-disk histories for all 1,251 existing IDs compared equal before and after, as did the recovered fragment including its original 100 ns timestamp. Neither engine needed to interpret a provider-specific filename. The two fleet directories were accessed read-only.

## Proposed change for Adele and Rainer

For a **flagged cloud pit**, preserve the writer’s accepted mutations in an immutable delta before acknowledging its canonical save. Include only that save’s dirty fragments, preserving IDs, timestamps, sparse changes and tombstones. Use a bounded batch format that both engines validate and replay identically. Document compatibility with deployed readers before enabling it. Local and unflagged writes keep their existing path. Continue to require an exact ticket for canonical writes and use the existing receipt grace and canonical-accounting checks for cleanup.

The additional writes and sync traffic are a deliberate change to CR090’s performance trade-off. This proposal does not promise recovery after every durable representation has been retired and a provider subsequently rolls back the canonical file.

## Acceptance before a release

1. Deterministically reproduce the observed fork after a successful write and writer exit. With the losing canonical version unavailable to normal operations, a surviving writer must recover all 52 IDs from ordinary recovery evidence.
2. Run both directions of C# and Python interoperation. Preserve all baseline histories, the original timestamp and all 51 later IDs. Repeat maintenance to prove replay is idempotent.
3. Exercise interrupted delta publication, ticket loss, duplicates, invalid content, and partial synchronization. A failed publication must never produce a successful acknowledgement that depends on it.
4. Measure single-item and 1,200-item seed latency, file counts and bytes. Confirm that cleanup after grace still meets Gate 6 and that clean reads create no files.
5. Repeat the two-host CR091 run with candidate binaries and `--verify-expiry`. Keep Gate 5 strict and report canonical conflict filenames and hashes alongside the per-host export results.
