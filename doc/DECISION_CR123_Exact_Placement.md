# Exact placement for finished media

CR123 adds `--exact-id <ItemId>` to `iorg organize`. Camera imports infer
identity and sequence from the filename. Video encoders already know both
the storage ID and the intended spelling of each rendition. Running the
camera rules a second time splits a set and can leave a stale poster active.

## Choice and migration

Use one explicit ID per invocation. The import constructs one RaiImage
`ItemTreePath` and copies eligible leaf names into its 8x2 bucket.
A preserve-names switch alone would still require guessing the folder.
Repurposing `--item-id` would change the existing bare album.json contract.
Keep camera normalization as the default so existing imports need no change.

Engenho should finish encoding on scratch, supply a directory dedicated
to one item and check the detailed JSON receipt. The supplied ID controls
placement even when a filename has a different prefix. The importer does
not verify that the files belong to that item. Do not mix items.
The existing supported-file filter, preflight, in-place update and content
verification remain active. Old misfiled leaves are never reconciled here.

## Reader visibility

Verification establishes the final contents after a successful write.
Uncoordinated readers on another replica can still see an intermediate
state. R2 needs a defined reader protocol or a narrower guarantee before
we can promise uninterrupted reads. CR022 rules out swapping a temporary
file over the destination.
