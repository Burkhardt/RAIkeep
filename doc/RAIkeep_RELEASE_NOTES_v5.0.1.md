# Release Notes: RAIkeep v5.0.1

Sebastian (7021) · Amafu candidate for RAI and Eliza (7000)

[CR110_AfricaStage_to_RAIkeep_Amafu_SyncRoot_Discovery_and_Net10_Net11_MultiTarget.md](https://github.com/Burkhardt/AfricaStage/blob/main/docs/active/CR110_AfricaStage_to_RAIkeep_Amafu_SyncRoot_Discovery_and_Net10_Net11_MultiTarget.md)
is accepted for implementation. The candidate was packed with a local
`Version=5.0.1` override. Coordinated versions remain at 5.0.0 until release
preparation. No release or fleet installation was triggered.

## 1. Discovery and reconciliation

**R1 / AC-1 passed locally.** On macOS and Linux/WSL, valid user shortcuts win
over configured and standard locations. SyncRootData and SyncRootMedia lead
DefaultCloudOrder. Valid external links survive init and reconciliation even
when an older configured location still exists. No mount is moved or renamed.
The macOS and Linux bootstrap tests cover split Dropbox roots, fallback
locations, repeated application and external links. The local read-only
preview retained `/Volumes/HDD5/SyncRootMedia`.

An existing Google account shortcut also reserves its name when another
shortcut points to the same location. An unrelated occupied directory
still blocks reconciliation before a backup or link is created.

## 2. Role boundaries

**R2 / AC-2 passed locally.** Fresh init derives LiveDataCloud and
LiveMediaCloud from the two SyncRoots, and TestDataCloud and TestMediaCloud
from DropboxData and DropboxMedia. A legacy Dropbox alias qualifies for
test data only when it resolves to DropboxData. Personal provider names
alone never determine a role.

Reconciliation preserves explicit roles and legacy LiveCloud, fills missing
live roles and leaves absent test roles unset. The four JSON keys are present
even when null. Legacy aliases and warnings remain available. Existing CR099
list lookups retain the DefaultCloudOrder fallback for live data.

## 3. Managed and native builds

**R3 / AC-3 passed for local builds.** Only Amafu and its tests target
both frameworks. The standalone dependency check passed. The single
`Amafu.5.0.1.nupkg` contains `tools/net10.0/any` and `tools/net11.0/any`.
The publishing workflow now runs [a package check](../Amafu/scripts/check-tool-package.py)
on both assemblies before NuGet login. Each reports `amafu v5.0.1`.

Native release jobs select net11.0 and a single RID. The macOS arm64
and x64 binaries measured 3,426,264 and 3,542,648 bytes respectively,
below 5 MiB. Both report minos 14.0. The arm64 executable ran and its
detection JSON matched the managed builds. The x64 build was cross-compiled.
Native tooling warned about missing GC debug symbols on both builds and
an x64 runtime library alignment issue. Linux and Windows native release
jobs still require CI.

## 4. Installation and runtime verification

**R3 / AC-4 partially verified.** Isolated SDK and runtime directories on
macOS 27.2.1 arm64 used the same local candidate. The real configuration
was read only. Both fresh global installs and upgrades succeeded.

| SDK | Runtime | Global upgrade via InstallAmafu.sh | Tests |
| --- | --- | --- | --- |
| 10.0.401 | 10.0.12 | 4.9.0 → 5.0.1 | 140 passed |
| 11.0.101 | 11.0.1 | 5.0.0 → 5.0.1 | 140 passed |

Both returned the same version, detection JSON, cloud listing and
reconciliation preview. The system installer’s tool-path installation
and upgrade were exercised in isolated directories without modifying
`/usr/local/bin`. No privileged system installation was performed.

## 5. Operator guide

**R4 / AC-5 delivered.** The [Amafu README](../Amafu/README.md#installation)
and [fleet guide](Installing-CLIs.md#standalone-amafu-compatibility)
cover both SDKs, native deployment floors, Ventura, Homebrew runtime discovery
for SSH and launchd, and external media shortcuts. The shell installer
rejects v5 native installation on macOS below 14 before downloading.
The WSL observer build now specifies its target framework.

## 6. Acceptance handover

After publication, verify the following on Idwala (Intel Ventura, .NET 10)
and a .NET 11 host. Capture the SDK, runtime, version and command outcomes
for Eliza. Keep reconciliation in preview mode.

```sh
dotnet --version
dotnet --list-runtimes
dotnet tool update -g Amafu --version 5.0.1
amafu --version
amafu detect --json
amafu list cloud all
amafu reconcile
```

AC-4 stays open until published-package evidence is available. The
[5.0.0 receipt](RAIkeep_RELEASE_NOTES_v5.0.0.md#6-fleet-gate-and-downstream-adoption)
covers the earlier JsonPit soak only.
