# Release Notes: RAIkeep v4.7.6 — CR099

## 1. Provider decision

RAIkeep accepts CR099 for v4.7.6 with Rainer’s December 10 amendment to legacy-key handling. The amendment supersedes the test-key fallback and validation of ignored legacy declarations in the proposal at AIA commit `aec8b9b`. Adele and Dr. Rainer Burkhardt requested the change. Adele’s acceptance in section 6 closes the RAIkeep custodian’s obligation to CR099. [Original CR099](https://github.com/Burkhardt/AIA/blob/aec8b9b1f680eada3f694166940194d16efbda04/doc/CR099_AIA_to_RAIkeep_Four_Cloud_Roles_Live_Test_Data_Media.md)

## 2. R1 — Role resolution and validation

OsLib exposes the following properties. Python exposes the corresponding snake-case attributes on inqaba’s `InqConfig`, also used by umgodi-json as `OsConfig`.

| Requirement | Implemented lookup, in precedence order | When absent |
| --- | --- | --- |
| R1.1 · Live data | `LiveDataCloud`, `LiveCloud`, first entry in `DefaultCloudOrder` | Reading the required role reports a configuration error if all three sources are absent. |
| R1.2 · Live media | `LiveMediaCloud` | Null |
| R1.3 · Test data | `TestDataCloud` only | Null even when the file contains `TestCloud`. |
| R1.4 · Test media | `TestMediaCloud` | Null |

The existing OsLib and Python data accessors remain API aliases. A configuration containing only the legacy live declaration also exposes its value as `Os.Config.LiveDataCloud`. Under amended R1.5, each current role and any active `LiveCloud` fallback must name a provider with a nonblank root. A stale or invalid `LiveCloud` is ignored when `LiveDataCloud` exists. Legacy `TestCloud` is ignored in both lookup and validation. This lets hosts retain old declarations temporarily for older binaries while requiring an explicit opt-in to data testing on 4.7.6.

A production host may omit both test roles. Operators may explicitly select the same provider for two roles. Test roles never inherit a live provider.

## 3. R2 — Amafu role queries and migration

Pass `live-data`, `live-media`, `test-data`, or `test-media` to `amafu list` to print a provider name. For example, `amafu list cloud test-media` prints the configured media test directory. An unset optional role yields exit code 4, an explanatory diagnostic on stderr, and empty stdout. Existing scripts using `amafu list test`, `amafu list live`, or their cloud-path forms continue to resolve data roles.

The existing list verb gives scripts a single lookup for both legacy and current configuration files. Inferring media from the data provider would send image operations to a directory the operator never designated. To opt a host into media testing, declare `TestMediaCloud` and its provider mapping.

## 4. R3 — Cloud test routing

JsonPit, OsLib, PitSeeder and umgodi-json pit fixtures require an explicit `TestDataCloud`. This updates R3’s original legacy fallback to match amended R1.3. JsonPit’s SSH fixture also checks the peer’s declared test data provider before using its directory. ImgSeeder and RaiImage media fixtures select the test media role. Missing test roles cause the corresponding cloud fixtures to skip. The release parity helpers also use the configured test data provider. The umgodi fixture no longer copies a timing file between providers.

## 5. R4 — Acceptance evidence

| CR099 verification case | Evidence |
| --- | --- |
| R4.1 · Four roles declared | OsLib and inqaba resolved all four role names independently. Amafu emitted each expected provider and root, including data aliases when legacy and current keys coexist. |
| R4.2 · Legacy configuration | As amended, C#, Python and Amafu used a lone legacy live declaration and ignored a lone legacy test declaration. Stale legacy values alongside valid current keys were ignored. |
| R4.3 · Production configuration | Pure role tests verified absent test roles return null. Amafu returned exit 4 and empty stdout for missing roles. With live media configured on the verification host and test media absent, the three media integration tests skipped. |
| R4.4 · Invalid mapping | C# and Python rejected missing provider mappings for each current key and for the active legacy live fallback. Amafu returned a configuration error for an invalid role mapping. |

On the earlier run, one ImgSeeder and two RaiImage integration tests skipped because Nkosikazi had no `TestMediaCloud`. With `TestDataCloud=DropboxData` and `TestMediaCloud=DropboxMedia`, all three passed on the configured media drive. The amended focused run passed **83 .NET tests** (64 Amafu, 10 OsLib, 5 PitSeeder, 1 JsonPit, 1 ImgSeeder, 2 RaiImage) and **48 Python tests** (31 inqaba, 17 umgodi-json), with zero skips or failures. The shared CLI formatter source check passed.

## 6. Release status

The coordinated manifest and package metadata target 4.7.6. Adele (7010) accepted CR099 R1–R4 in full, including Rainer’s December 10 amendment to R1.3, R1.5, R3 and R4.2. She verified these release notes, `OsLib/CloudRoles.cs` and `inqaba/inqaba/config.py`, and accepted the test evidence in section 5.

Adele owns the v4.7.6 release preflight, full validator run, and commit and push across all 13 repositories.
