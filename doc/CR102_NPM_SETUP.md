# CR102 one-time npm setup

GitHub public repositories exist at [lastro](https://github.com/Burkhardt/lastro),
[cava-json](https://github.com/Burkhardt/cava-json) and
[bitola](https://github.com/Burkhardt/bitola). Local origins point there.
The GitHub repository names and CLI commands stay unchanged.

## Preview publication completed

On December 16 the three public previews were verified under the raikeep
organization. No approvals remain. Do not repeat staging for these versions.

```sh
npm install @raikeep/lastro@bootstrap @raikeep/cava-json@bootstrap @raikeep/bitola@bootstrap
```

The next release step is [Connect GitHub Actions](#connect-github-actions).

## Original preview procedure for reference

Create or join the [raikeep npm organization](https://www.npmjs.com/org/create).
Confirm your account can publish public packages in the `@raikeep` scope.
Use version `0.0.0-bootstrap.0` for the public developer preview. The
[package policy](https://docs.npmjs.com/policies/disputes/#squatting) requires
genuine functionality. Discard any earlier three-file archives from consideration.
If a metadata-only build is pending in staging, review and reject that specific
stage before proceeding. If it was already published, use a new version.

The following is the operator procedure agreed in CR102. Use the intended npm
owner account with two-factor authentication. Verify `npm whoami` and
`npm config get registry` before any upload. Stop if a name is already owned.

Build from the umbrella root with each package’s development dependencies
installed. The script compiles temporary copies, leaves the 4.9.0 sources
unchanged and refuses to mix tarballs in the output directory.

```sh
out=$(mktemp -d)
python3 scripts/pack-npm-bootstrap.py "$out"
for file in "$out"/*.tgz; do tar -tzf "$file"; done
```

Verify each archive includes `package/dist/index.js` and declarations.
Cava and Bitola must also include `package/dist/cli.js`. The previews
contain public code. Keep the bootstrap preview on disposable local data.
[AC-4](RAIkeep_RELEASE_NOTES_v4.9.0.md#accepted-live-run) covers the later candidate.
The next commands upload prereleases to npm staging. Review each stage ID
before approval. Approval makes that registration publicly visible.

```sh
npm stage publish "$out/raikeep-lastro-0.0.0-bootstrap.0.tgz" --access public --tag bootstrap
npm stage publish "$out/raikeep-cava-json-0.0.0-bootstrap.0.tgz" --access public --tag bootstrap
npm stage publish "$out/raikeep-bitola-0.0.0-bootstrap.0.tgz" --access public --tag bootstrap
npm stage list
```

Publish Lastro first. Both Cava and Bitola depend on its exact version for 4.9.0.
For each returned ID, run `npm stage view ID` and check the scoped name,
version and archive. Run `npm stage approve ID` only after review.

Confirm each package appears under the raikeep organization. A staging request
alone is insufficient evidence of ownership. Leave 4.9.0 for the release.

## Connect GitHub Actions

Wait until the reviewed source is on main and the release workflows are ready.
Open the package settings on npmjs.com for each package and select GitHub
Actions under Trusted Publisher. Use the exact association below.

| npm | GitHub owner | Repository | Workflow filename |
|---|---|---|---|
| `@raikeep/lastro` | Burkhardt | lastro | publish-npm.yml |
| `@raikeep/cava-json` | Burkhardt | cava-json | publish-npm.yml |
| `@raikeep/bitola` | Burkhardt | bitola | publish-npm.yml |

Leave the environment empty. Allow npm publish and disable npm dist-tag.
Save each connection with 2FA. Set publishing access to require 2FA and
disallow tokens. Keep registry tokens out of repository secrets. Run only
the approved release via Engenho. Verify version, tarball and provenance on
npm before relying on a package, and validate the GitHub binary checksums.
