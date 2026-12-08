# Item and collection reads in pits, jpit and umgodi

**Decision accepted on 2026-12-08. CR098 extends this decision for the 4.7.5 candidate.**

Add `get <PitName> <ItemId> [--at <timestamp>] [--select <path>]` to
C# `pits` and restore it to Python `umgodi` and its `jpit` entry point.
A caller who knows the ID should be able to read one item or attribute,
including its value at a given time. Combining the options applies the selector
to the item as it existed at that time.

Python previously supported this operation. The [4.7.0 change](https://github.com/Burkhardt/umgodi-json/commit/bdc852d8c309d2133727468decb911929fffe0c9)
aligned commands with `pits` and removed `get`. The release record gives no
individual rationale for dropping the exact-ID read. Export plus selection
requires callers to handle a whole-pit array. Grep searches field values.
History answers which fragments were recorded. Each serves a different need.
Existing callers can keep using all three commands.

CR098 settles the public names. `--where` tests a condition against the
materialized item at the requested time. `--select` then chooses the result fields. An exact ID and a predicate are
mutually exclusive. Omitting both reads the collection. The C# implementation
uses LINQ to JSON and Python evaluates the same grammar in process. Historical
callers can translate `get --jq '.Email'` to `get --select Email`. For general
jq programs, pipe the JSON output to jq in the shell. CR098 also retires the
embedded jq option from grep and history. The provider report records the
contract and verification. [4.7.5 provider report](RAIkeep_RELEASE_NOTES_v4.7.5.md)

On 2026-12-08 Rainer recalled objecting to the pairing of `get` and `put`
because it suggested a conventional CRUD workflow in which the caller reads,
edits and replaces a whole item. This recollection clarifies the design intent.
The accepted command pair is `get` for reading a projection and `add` for
submitting a fragment. For example, changing Max's email takes only
`{"Id":"Max","Email":"max@example.org"}`. A concurrent change to his phone
number survives because the fragment omits it. Passing the edited projection
to `add` could replay the old phone number even though the verb is `add`.

## Delivery plan

1. **Implement the same read contract in both CLIs.** Resolve one existing pit
   with the normal root and cloud options. Open it read-only, look up the exact
   ID, and write one projected JSON object to stdout. Reuse JsonPit's
   `GetAt` projection and Python's `pit.get`. Use the established
   offset-explicit ISO-8601 timestamp rules. Hide tombstoned items by default
   and restore the former Python `--with-deleted` option in both CLIs.
   Apply the selector to the projected object and report selection errors.
   A missing pit or item returns a nonzero exit with a diagnostic on stderr.

2. **Cover snapshot write-back in rail/RaiGuard and Vikela.** Extend the
   existing [RAI011 contract](HANDOVER_CR077_Implementation_and_Verification.md)
   where coverage is missing. In each language, test a detached projected
   item read at current or historical time, edited, then resubmitted as a
   whole item to `Add`/`add`. Include an alias or copy and a caller that
   decodes `get` stdout, edits the object and resubmits it via a recognizable
   CLI `add --source` invocation. Trace the value from read to write within
   analyzable code. Document supported invocation forms and limits, including
   independent shell sessions. Warn at the write and suggest sending the ID
   plus only the intended property changes. Replaying an old full item can
   overwrite an unrelated edit made by another writer between the two calls.
   Negative fixtures must cover read-only display, a scalar used in a fresh
   sparse delta, and supported live-handle edits on the owning pit.

3. **Prove parity and absence of read side effects.** Run `pits`, `umgodi`
   and `jpit` on the same local fixture. Compare current state, exact ID vs.
   a similar ID, before/at/after an update and deletion, missing item, missing
   pit, invalid timestamp, selection failure and a combined historical attribute
   query. For example, with two different Email values in the fixture,
   `get Person Max --at 2026-12-01T10:00:00Z --select '.Email'` must return
   the one valid at that instant. Check stdout, stderr and exit status, and
   verify that reads leave pit files unchanged and create no directories,
   tickets or change files. Replace the old removed-verb assertion for
   `get` with positive coverage. Keep the explicit regression case that
   rejects `put`, along with the other retired-verb cases.

4. **Document and release.** Update command and contextual help, parity
   fixtures, and read examples. Show a historical field read and a sparse
   update that preserves concurrent changes. Run both CLI and analyzer test
   suites and the release parity check. Cite this decision in the release
   note with the version that actually ships the commands.
