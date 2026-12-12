# engenho release 
Once the **RAIkeep Custodian Agent** finishes code + `doc/RAIkeep_RELEASE_NOTES_v<version>.md`, here is the full "whole package" sequence (using `4.7.7` as the example) from `~/Projects/GitHub/RAIkeep`:

### 1. Prepare, Generate Docs (Nemo), Validate, and Test Cloud-Sync
```bash
engenho prepare 4.7.7 --with-cloud-sync
```
This runs in one shot with `$0.00` paid tokens:
- **Stage 0:** Restores dirty `*.csproj.lscache`, verifies `doc/RAIkeep_RELEASE_NOTES_v4.7.7.md`, and checks `ingwe:8000/v1` (`nemotron-3.5-super-vl`).
- **Stage 1:** `scripts/bump-version.py 4.7.7`
- **Stage 2:** `scripts/nemo-release-docs.py 4.7.7` + placeholder/link post-check
- **Stage 3:** `scripts/validate-release.py 4.7.7 4.7.6`
- **Stage 4:** `engenho regression pit-sync --cloud DropboxData --nodes Themba,Ixhiba`
- **Stage 5:** Writes `doc/RELEASE_PREFLIGHT_4.7.7.md`
- **Stage 6:** Leaves changes uncommitted and prints `git diff doc/releases/v4.x/` for review.

*(Add `--dry-run` first if you only want Stage 0 pre-flight checks, or add `--push` right away if you want to skip manual review and go straight to commit/push.)*

### 2. Commit, Push, and Final Release Gate
After reviewing `git diff doc/releases/v4.x/`:
```bash
engenho prepare 4.7.7 --push --skip-bump --skip-nemo
```
Commits & pushes only tracked changes across the 13 submodules + umbrella (`release 4.7.7`) and runs `engenho release 4.7.7 --dry-run`.

### 3. Publish Packages (NuGet & PyPI)
```bash
engenho release 4.7.7
```

### 4. Roll Out the New RAIkeep Suite to the Fleet
```bash
engenho provision all --release 4.7.7
```

---

*(Note on `--md`: `--md` is supported on `engenho show` — e.g. `engenho show live --md` or `engenho show fleet --md` — to output GitHub-flavored Markdown tables for docs and PRs.)*