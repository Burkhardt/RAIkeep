# Installing RAIkeep CLIs across the fleet

Engenho now owns fleet provisioning after a coordinated release. The shell and
PowerShell installers below remain reference implementations; do not run them
as part of release preparation or the release chain.

The reference fleet installer runs from a RAIkeep checkout on macOS or Linux/WSL. It installs
`amafu`, `raid`, `iorg`, `pits`, `rail`, and the Python commands `jpit` and `jsonpit`.
Both the default destination list and SSH logins come from `Observers` in the
executing machine's `~/.config/RAIkeep.json5`. There is no embedded fleet list.
The default version comes from `scripts/release-manifest.json`; an explicit
`X.Y.Z` argument can select another published release.

For example, a general-purpose configuration can contain:

```json5
Observers: [
  { Name: "ServerNode", SshTarget: "operator@server-node" },
  { Name: "WorkstationNode", SshTarget: "operator@workstation-node" }
]
```

`all`, or omitting targets, selects these Observers in configuration order. Use
`local` explicitly to install on the controller. An empty Observer list fails
with an explanation rather than contacting a predefined set of machines.

Select a different configuration with `--config <file>` (or `RAIKEEP_CONFIG`).
SSH keys, ports, jump hosts, and host aliases can stay in the executing account's
normal SSH configuration; `SshTarget` identifies the destination login.

```sh
bash scripts/install-clis.sh --help
bash scripts/install-clis.sh all --dry-run
bash scripts/install-clis.sh ServerNode:windows --skip-python --dry-run
bash scripts/install-clis.sh --config /path/to/RAIkeep.json5 all --dry-run
```

`--dry-run` previews the selected tools/version and checks prerequisites without
installing tools, changing PATH, or setting up cloud storage. A missing requested
prerequisite produces a nonzero exit status. `--check` remains an alias; help and
examples use `--dry-run` consistently.

## Windows and WSL are separate installation environments

Keep one Observer per SSH endpoint. Add an environment suffix when needed:

| Target | Execution environment |
| --- | --- |
| `Themba` | Ubuntu/WSL, as exposed by its configured SSH login |
| `Themba:wsl` | The same Ubuntu/WSL environment |
| `Themba:windows` | Native Windows, through PowerShell interoperability |
| `Ixhiba` or `Ixhiba:windows` | Native Windows, as exposed by its SSH login |
| `Ixhiba:wsl` | An existing default WSL distribution, if one is operational |

The fleet is determined by your configuration. A default/all run follows
the environment exposed by each SSH endpoint; it does not also install Windows
tools on hosts whose SSH endpoint is WSL. Select both targets explicitly to
install in both environments. Windows binaries cannot serve as Linux binaries,
and their Python environments and configuration files are separate.

After the selected version has been published and prerequisites are ready:

```sh
bash scripts/install-clis.sh Themba Themba:windows Ixhiba
```

Use `--no-cloud-setup` for a tools-only installation. The script never installs
WSL, creates a distribution, or opens a cloud-client application. If a WSL target
is unavailable, that target fails rather than falling back to another environment.

## Native Windows prerequisites

Install the .NET 11 SDK and Python 3.12 or newer on Windows before installing the
complete CLI suite, or select `--skip-python` to install the five .NET tools only.
Python inside WSL does not satisfy the Windows prerequisite;
the Microsoft Store placeholder commands alone do not provide Python either.

`--skip-python` leaves any existing `jpit`/`jsonpit` installation unchanged and
does not require, invoke, install, update, or verify Python on the destination.
The Bash controller itself still uses local Python for JSON5 parsing and command
encoding. This controller dependency is separate from destination prerequisites;
the planned Engenho TypeScript port can perform both operations without Python.

The Windows installer uses .NET global tools and one private Python virtual
environment under `%LOCALAPPDATA%\RAIkeep\jsonpit-venv`. It adds their directories
to the user's PATH. Open a new Windows terminal after installation.

From PowerShell in a RAIkeep checkout, the native installer can also run directly:

```powershell
$version = (Get-Content .\scripts\release-manifest.json -Raw | ConvertFrom-Json).current_version
.\scripts\install-clis-windows.ps1 -Version $version -DryRun
.\scripts\install-clis-windows.ps1 -Version $version -DryRun -SkipPython
.\scripts\install-clis-windows.ps1 -Version $version
```

Amafu currently detects cloud roots on macOS and Linux/WSL. Native Windows cloud
configuration must use Windows paths; the installer preserves any existing file
and does not create an empty configuration or copy Linux paths into it. WSL uses
its own Linux configuration and `~/.CloudStorage/` shortcuts.

## Standalone Amafu compatibility

See the [Amafu package guide](../Amafu/README.md#installation) for installer choices.

### Choosing an Amafu 5.0.1 installation

| Host | Installation | Requirements |
| --- | --- | --- |
| macOS 15+ (Intel or Apple silicon), Ubuntu/Linux, Windows 11 or Server | .NET 11 tool | SDK 11 and runtime 11 for installation and execution |
| macOS 14 Sonoma, Ventura on Intel (fleet exception), or .NET 10-pinned hosts | .NET 10 tool | SDK 10 and runtime 10. Idwala is a fleet compatibility case, outside the current [Microsoft macOS support matrix](https://learn.microsoft.com/en-us/dotnet/core/install/macos). |
| Native macOS release, both `osx-arm64` and `osx-x64` | NativeAOT | macOS 14.0 minimum, no .NET installation |
| Native Linux x64 or arm64 and Windows x64 | Matching release asset | No .NET installation. Use the shell installer only on Linux or macOS. |

This exception applies to standalone Amafu. The other RAIkeep v5 .NET tools still require .NET 11.
Windows supports configuration queries. Automatic root discovery targets macOS and Linux/WSL.

For macOS 14, use the managed .NET 10 tool or the native binary. The native
deployment minimum is distinct from Microsoft's supported SDK combinations.

**Ventura warning.** Keep the working .NET 10 installation. Do not unpack
.NET 11 SDK or runtime tarballs into `/usr/local/share/dotnet` on macOS 13.
On Idwala, libraries built for macOS 14 aborted in dyld on
`_swift_getTypeByMangledNameInContext2` before the CLI could select a tool.
If affected, restore a clean, isolated .NET 10 installation and verify the
selected executable with `command -v dotnet` and `dotnet --info`.

#### Managed installation on either SDK

Install the matching [SDK](https://dotnet.microsoft.com/download/dotnet) first.
Check that the SDK and Microsoft.NETCore.App major versions match the chosen
row. On a .NET 10-only host the tool selects `tools/net10.0/any` automatically.
On .NET 11 the same package supplies `tools/net11.0/any`. After 5.0.1 is published,
choose the install or update command as appropriate.

```sh
dotnet --version
dotnet --list-runtimes
dotnet tool install -g Amafu --version 5.0.1
# For an existing installation use this instead
dotnet tool update -g Amafu --version 5.0.1
```

On Unix add `$HOME/.dotnet/tools` to PATH. From a RAIkeep checkout the equivalent
installer choices are `bash scripts/InstallAmafu.sh global 5.0.1`,
`sudo bash scripts/InstallAmafu.sh system 5.0.1` and
`sudo bash scripts/InstallAmafu.sh native 5.0.1`. Pick one. System and native
both install into `/usr/local/bin`. Run Amafu as the ordinary user.

```sh
amafu --version
amafu detect --json
# On an already configured host
amafu list cloud all
amafu reconcile
```

**Homebrew on Apple silicon.** For a Homebrew formula install, verify the
actual runtime root before registering it. A cask can use a different directory.

```sh
export DOTNET_ROOT="$(brew --prefix dotnet)/libexec"
"$DOTNET_ROOT/dotnet" --list-runtimes
export PATH="$DOTNET_ROOT:$HOME/.dotnet/tools:$PATH"
```

For hosts using that verified arm64 root, `/etc/dotnet/install_location_arm64`
should contain its absolute path on one line. Inspect any existing value before
changing it. Non-login SSH commands and launchd jobs may skip shell startup
files. Supply the absolute `DOTNET_ROOT` and PATH in the SSH command or the
job’s `EnvironmentVariables` and verify `amafu --version` in that context.

#### External SyncRootMedia

Confirm the volume is mounted. Create the shortcut only if its name is free.
Inspect any existing link, including a dangling link, before proceeding.

```sh
mkdir -p "$HOME/.CloudStorage"
test -d /Volumes/8TBRAID1/SyncRootMedia && ln -s /Volumes/8TBRAID1/SyncRootMedia "$HOME/.CloudStorage/SyncRootMedia"
amafu detect --json
amafu init --dry-run --create-links
# New configuration only
amafu init --create-links
# For an existing configuration instead, preview and then apply
amafu reconcile
amafu reconcile --apply
```

Valid shortcuts take precedence over configured and standard roots. Discovery
checks macOS Library/CloudStorage, home ServerData and shared ServerData,
or home ServerData and /srv/ServerData on Linux/WSL. SyncRootData and
SyncRootMedia lead the order. On init they supply LiveDataCloud and
LiveMediaCloud. DropboxData and DropboxMedia supply TestDataCloud and
TestMediaCloud. The legacy Dropbox alias qualifies for test data only when
its target is a DropboxData folder. Personal vendor drives imply no roles.

Reconciliation preserves explicit assignments and fills missing live roles.
It leaves missing test roles unset on existing hosts. Detection JSON includes
all four keys with null for unassigned roles, plus aliases and warnings.

## Verified prerequisites on 2026-10-26

- Themba: Ubuntu/WSL has .NET SDK 10.0.401 and Python 3.12.3.
- Themba native Windows: .NET SDK 10.0.401 is present; usable Python is missing.
- Ixhiba native Windows: Windows Server 2022, .NET SDK 10.0.103; Python is missing.
  `wsl.exe` exists but fails to enumerate distributions, so WSL operation is not
  established. Merely finding `wsl.exe` is insufficient.

These checks did not install or update any tools on those machines. The .NET-only
dry run with `--skip-python` can proceed without native Windows Python. Full
native Windows installation still needs verification; requesting Python tools
also requires their Python prerequisites.

## Installer regression tests

```sh
python3 scripts/test-installer-routing.py
python3 scripts/test-python-installer.py
```

These use isolated fixtures and fake package/SSH commands. They verify login
resolution, separate environment routing, prerequisite failure reporting, and
isolated Python installation behavior without provisioning real machines.
