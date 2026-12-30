# CR123 · Renditions and media roots

## Decision for iorg and Engenho

Encoders write completed files to fast local scratch. Engenho delegates MediaTree changes to iorg. RaiImage already supplied exact storage homes and iorg could rewrite an existing destination during import. The previous numbered-image cleanup and whole-item cleanup could not safely express removing one video preset.

Use these commands on a configured media provider. Substitute the actual provider and tree names.

```sh
iorg promote RBVist2601 --rendition Daylight --poster -c DropboxMedia -t Demo
iorg organize --exact-id RBVist2601 --replace -s /scratch/RBVist2601.mp4 -c DropboxMedia -t Demo
iorg clean RBVist2601 --rendition Daylight --poster -c DropboxMedia -t Demo
```

Promotion copies the selected video into the master and retains the source for retry. It creates a missing master. Specify `--ext mov` for MOV instead of the default mp4. Only `--poster` selects the matching preset JPEG. Both inputs must exist when requested. Cleanup previews the selection. Repeat with `--force` to delete those exact leaves. Never omit `--rendition` to remove a preset, as the existing item-wide cleanup has broader scope.

Replacement uses the existing import receipt and exact-name handling. A new replacement verb would duplicate both. Use one nonempty local file with its canonical leaf and an existing destination. Directories, archives and source removal are excluded. Continue to use ordinary exact import for initial placement. The storage ID is authoritative even when parsing the leaf would yield another ID.

## Write contract

Under CR022 an existing destination is streamed in place, truncated to the final position, closed and read back to verify length and SHA-256. New destinations use exclusive creation. No rename-over, swap, lock or cloud staging file. In-place updates can be observed mid-write. Success verifies local bytes only. Replicas converge later. A video and poster are separate writes. An interrupted copy can leave a partial file and a failed second write can leave only the video updated. Retain the source, check the outcome and retry before cleanup.

## Root selection and migration

With an explicit media provider and tree, omit the root, use `-r .`, or pass the caller's usual `-a Domain`. All three address the tree immediately below the provider root. Existing callers that deliberately used a nested path on a media drive should specify that path explicitly with `-r`. Data providers retain `-a Domain` → `Domain/Image/<tree>`. Explicit local roots still work. No domain names or provider brands are hardcoded.

Use `MediaTreeRoot.Resolve(provider, tree, domain)` in C# or `Os.mediaTreeRoot(provider, tree, domain)` in Lastro. The domain is optional for media roles. No existing media is migrated or repaired automatically.
