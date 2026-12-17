# Native TypeScript tools for CR102

Accepted design for 4.9.0, following AIA CR102 at `dc2b069`. This replaces
the proposed `iorg resolve` subprocess bridge. Calling a CLI per path would add
startup cost and require a .NET installation on every Deno node. Native
libraries let a single activity handle many files. Shared fixtures and
cross-engine replay tests are the cost of keeping three implementations aligned.

## Storage identity

Pass the known storage ID to Lastro. For `Show_201.mp4`, a structured
parse gives Show and number 201. A legacy storage ID of Show_201 still
selects Show_201/Show_201. Use `auditIdentity` to surface competing homes
when no ID is confirmed. Resolve the ambiguity before moving any media.

## Cava

The new `cava` executable ships with `cava-json`. Existing `pits`, `umgodi`
and `jpit` callers keep their commands. Cava follows the C# additive model.
Use `seed` or `add` with a sparse payload. Use `--patch` for existing IDs only.
A separate set, put or upsert verb could encourage replacing a stale full
record and losing concurrent changes. Read projections never imply a write.
Keep existing CLI calls for operations outside the candidate's help.

```sh
cava get Driver Max --select Address.Zip --json
cava get Driver --where "Address.Zip == '8001'" --select Id,Email --json
cava history Driver Max --revisions --json
```

`--without` previews a full revision exclusion. Use the complete revision ID
and a reason for `revoke` and `reinstate`. First activation requires the
CR101 fleet upgrade and explicit opt-in. No automatic migration.

## Bitola

Use `bitola check --json src` for CI or
`bitola check --json --stdin --filename ActivityScript.ts` for Monaco.
Both use the same syntax analysis as the Deno lint plugin. The JSON object
contains tool, version, ok and diagnostics. Each diagnostic carries file,
ruleId, severity, message, suggestion, line, column, endLine and endColumn.
Positions are one-based UTF-16 with exclusive ends. The standalone command
exits 0 on success, 1 on gated findings and 2 on invocation errors.

RAI024 warns on manual ItemTree operations. Replace E1–E6 with Lastro,
then enable `--fail-on warning`. RAI025 flags direct pit access and gates
the standalone checker by default. Migrate to Cava. A preceding
`// bitola-ignore RAI025 -- reason` documents a narrow exception. Review
exceptions in the storage layer. The Deno lint runner has its own exit
policy, so use the standalone threshold for warning-only adoption.

## Shared CLI presentation and command compatibility

For 4.9.0, use PitSeeder's command semantics and OsLib's CliHelpStyle as the
reference for Cava. Compare Python independently. A separate short usage
screen made existing operations hard to discover. Calling a .NET executable
for help would require a second runtime. Lastro now exports CliHelpStyle so
both Cava and Bitola render banners, options, glyphs and syntax natively.
Bitola's lint plugin remains independent of terminal presentation.

Cava supports list, get, seed, export, grep, history, revoke, reinstate,
audit, delete-property, delete-item and maintain. Use the verb first.
The aliases ls, add, del-prop and del remain available. Use -r or --pitroot
for an explicit local path and -c for a configured cloud. Supply both for
a tenant within a cloud. An ambiguous write target is rejected. Existing
--root and --require-existing calls still work. Use grep -e for regex
and export --out-dir for files. The global -e still denotes export.
Use --json in scripts and -n to suppress the heading for people. Use
--apply only when maintenance should change files. The CLI retains -w
process activity without retaining authority over the master ticket.

Bitola keeps the bare --version response and adds -v for the named version.
Its --json diagnostic contract and exit codes remain unchanged. Use
bitola check -n to omit the new heading in text logs.

The release validator runs the native package tests, checks every Cava help
screen against pits, compares shared Python rows, and checks exports and
shared pit behavior. A help match alone cannot establish command correctness.
The fleet recovery criterion remains with Engenho.

## Repeat writes and local command results

Follow JsonPit's AppendFragment for live writes. Compare the incoming
fragment with the latest fragment while ignoring Modified. Comparing the
entire projected item would change sparse update semantics. Historical
replay still preserves distinct timestamps. Cava reports source entry
counts after saving and lists unchanged IDs on debug stderr.

Scripts should check for nonzero status before interpreting grep JSON.
A missing pit and a valid search with zero matches previously both produced
an empty array in Cava. Only the latter succeeds now. Use list -al for
local discovery. The local path takes precedence over the all-cloud heading.
The three implementations reject list --json. Python retains argparse's
usage status 2 and the others use 1. Check deletion status and read the pit
for state rather than parsing the human confirmation. The Cava candidate
now follows pits for deletion text and rejects --json on deletion.

## Command validation and audit retention

Use the [single-pit strict patch decision and executable example](CR102_Quartet_Seed_and_Strict_Patch.md)
when migrating early Cava scripts. Supply all four named JSON5 files for ordinary
quartet imports. Use stdin only with a named pit. Scope revision exclusions to
one pit and use the seed exit status for imports. Cava rejects JSON output on
seed, invalid providers, empty property paths and nonpositive pruning intervals.
Accepting ignored switches would make successful exit codes misleading.

For umgodi and jpit, spell options in full or use documented aliases. Prefix
abbreviations can change meaning when new options appear. Use --window for
writes and omit it on list. Both entry points now accept --version after a verb.
A missing or deleted item gives a failed delete without writing a tombstone.
pits keeps its banner out of export --json so callers can decode stdout directly.

Python now implements the advertised maintain --archive-events behavior.
Preview without --apply. With --apply, only retire loose files after verifying
the archived bytes and rechecking the source. Reuse matching entries after an
interrupted run. Preserve loose evidence on a corrupt or conflicting archive.
This keeps audit history accessible across engines and avoids silent loss.

## Local ticket timing

Python used the default 15-second flag interval plus 5 seconds of buffer for
each local save. It also treated a different local process on the same host
as the previous writer. Following pits, local claims now return immediately
after acquiring the ticket. The previous process still observes cooldown.
Cloud writers retain the machine cooldown and propagation delay. Disabling
tickets for local writes would leave concurrent processes unprotected.

## Optimistic ticket arbitration

RAI's clarification supersedes the local serialization implementation in
CR095 and the proposed temporary-directory workaround for Ixhiba. A claim
is an optimistic proposal. The only shared authority is the current
`Master.flag` ticket. No file lock, auxiliary claim file, named interprocess
mutex or temporary-file swap is part of this protocol. Private thread
guards protect an instance's own state and confer no rights over a pit.

1. Check the current ticket and cooldown. An eligible writer records Held
   and its process activity. A contender without authority publishes its
   pending edits as ChangeFiles.
2. For cloud pits, allow the configured propagation interval even if only
   one claimant is visible. A local pit has zero propagation wait.
3. Recheck owner, claim timestamp, expiry and competing flag evidence.
   A competing copy is evidence to resolve. A provider can also choose a
   winner without producing a visible copy. On flagged cloud pits the
   CR100 immutable batches support replay in either case.
4. Write the canonical pit in place only with a valid ticket. Return only
   a ticket that still belongs to the writer. Keep the previous writer
   and timestamp for cooldown. RAI019 guards this lifecycle. RAI011
   concerns detached business item updates.

Putting a lock in TempDir would isolate it from replication while retaining
a second authority on one host. An abandoned claim could outlive its
creator. Existing auxiliary files have no authority and need no migration.
Use matching builds on all hosts. Lastro provides TextFile.writeInPlace
for replicated files. Its general writeAllText helper remains separate.

In-place updates can briefly expose incomplete bytes. Checking a ticket
and writing a file are separate operations. The simultaneous local writer
test exercises contention and replay without proving every interleaving.
Only the Engenho run evaluates real replication and post-grace recovery.
