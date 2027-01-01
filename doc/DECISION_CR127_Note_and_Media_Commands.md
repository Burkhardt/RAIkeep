# CR127 · Note revisions and media commands

[Approved request at ce6ebd8](https://github.com/Burkhardt/AOAIM/blob/ce6ebd8/doc/CR127_AOAIM_to_RAIkeep_Note_Preservation_BlackList_Naming_and_RemoveMedia.md)

## Writing a note

`pits`, `umgodi` / `jpit` and `cava` distinguish the value displayed on an item from the fields supplied in a change. A new item displays an empty note. A seed that omits `Note` contributes no note to history. This prevents a change to an unrelated field from blanking earlier text. Always writing the constructor default would lose that distinction. An extra persisted flag would change the storage contract for every reader.

To preserve the note, leave it out of the input. To supply a new value, include a string. To clear the note, supply `""` or use `delete-property <PitName> <ItemId> Note`. The clear adds empty text to history. Public writes containing a null property fail under CR124. Historical null markers retain their original revision identities. Property deletion for `Id`, `Modified` and `Deleted` remains prohibited.

Rebuild callers of the affected C# constructors. Existing binaries can pass a compiled default indistinguishable from an intentional empty string.

## Importing and removing media

Before enabling `iorg organize`, provision a readable `<LiveMediaCloud>/BlackList/BlackList.pit` through JsonPit. An empty policy is valid. Absence cannot establish that a source is allowed. The command therefore stops before writing files if the policy cannot be read, including when the selected destination is local. In that case use the exit status and stderr for diagnosis. There is no disk receipt.

The command reads active IDs and pending changes once per batch. It hashes original bytes before naming or placing each eligible file. Inspect the receipt's `Exceptions` for `Status = Skipped`, `Reason = Blacklisted` and `SourceEntry`. A completely excluded batch succeeds. A caller-maintained `--skip` list would conflate a removal with a prohibition on re-import, so there is no such switch.

Meaningful short names survive import. Only generic IMG and DSC prefixes use camera-model substitution. Naming never probes the destination to choose an identifier. Separate batch preflight still rejects duplicate destinations among eligible inputs.

`iorg clean <ItemId> -i <nr>` previews the selected files. Add `--force` to remove them. AOAIM.API can call `RaiImage.NumberedImage.Remove` directly and check each file's result. Both callers share one selection and deletion implementation. The caller owns any separate decision to blacklist content. Removal alone permits re-import.
