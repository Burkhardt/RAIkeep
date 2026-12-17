# RAIkeep contributor conventions

## JsonPit persistence decisions

Before changing a writer, claim, maintenance or recovery path in any engine,
read [the ticket decision](doc/DECISION_CR102_Native_TypeScript.md#optimistic-ticket-arbitration)
and [the concurrency boundaries](doc/Details%20of%20CR003.md).
Apply them to the providers themselves, including workarounds for platform errors.

- Master.flag is the only shared ticket. Never add a file lock, auxiliary
  claim file (even in TempDir), interprocess mutex or lock service.
  A private in-memory guard may protect one object's state only.
- Write replicated pit and flag files in place. Never swap, rename over,
  or delete and recreate them. Exclusive creation of immutable ChangeFiles
  and receipts is separate from claiming authority.
- Expect competing claims. Respect measured cloud timing, recheck ownership
  and expiry, preserve conflict evidence and replay changes. Local writers
  still need a ticket and observe process cooldown with zero propagation wait.
- Add a regression for each new failure mode. Run
  `python3 scripts/check-pit-coordination.py` after building local Debug rail
  and Bitola. RAI026 is a minimum check. Review dynamic paths and indirect
  calls manually. Delegate live cross-host timing to Rita's Engenho runner.

## Cloud configuration and tests

This agreement applies to every RAIkeep custodian and every C# and Python
test, including unit tests, CLI tests, and release checks. Treat the user's
actual `~/.config/RAIkeep.json5` as read-only, on disk and after loading it.
Never edit, replace, shadow, or override it for testing. This includes
redirecting `HOME` to a substitute config, mocking the configuration loader,
and changing provider mappings in memory.

For cloud tests, read `TestCloud` from that configuration and resolve its
configured cloud drive. When it selects Dropbox, create an isolated,
run-specific test directory inside the actual Dropbox root. Clean up only
the directory owned by that run. A temporary directory named `Dropbox`
does not qualify. If the runner lacks the required configuration or drive,
skip the cloud-dependent test and report the reason. This applies to GitHub
Actions as well as developer machines.

Only an explicit exemption from Dr. Burkhardt permits a deviation. Apply it
only to the tests and conditions he authorized.

For 4.7.1, RAI (Dr. Burkhardt) exempted the existing Amafu bootstrap, detection, and
configuration tests, locally and on GitHub Actions, to use substitute test
configuration and simulated provider directories. This does not apply to
other projects or allow modifying the user's actual configuration.

## Public commit subjects

GitHub’s commit list is a public release ledger. Write each subject as a short,
plain-English description of the delivered behavior. Do not prefix subjects with
`feat:`, `fix:`, `chore:`, `docs:`, `release:`, or `Prepare`.

Use the user-visible change when one exists:

- `Clean EventFile naming and legacy hash validation`
- `Add async unzip and typed CR049 command support`
- `Add strict pits seed request`

For a commit that only synchronizes a release and has no stronger behavioral
summary, use `Coordinated X.Y.Z release`.

Do not rewrite published history solely to change older commit subjects.

## Public CLI decisions

When adding, removing, or changing a public command or option, check in the
decision and its rationale. Identify the affected CLIs, alternatives considered,
caller impact and migration path, and link the decision from the relevant
change or release note. Record why the chosen direction serves users when
aligning commands across engines.

## CLI help presentation

Follow [cli-style.md](https://github.com/Burkhardt/RAIkeep/blob/main/doc/cli-style.md)
when changing help screens. Use space-padded columns, shared glyph colors,
consistent syntax highlights, and bold/italic emphasis. Preserve plain redirected
output and machine-output contracts. Keep the standalone Amafu formatter source
synchronized with OsLib via `python3 scripts/sync-cli-style.py --check`.
