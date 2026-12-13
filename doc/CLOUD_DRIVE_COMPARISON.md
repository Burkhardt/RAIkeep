# Choosing a cloud drive for multi-host JsonPit tests

Run the comparison on Nkosikazi with the current fleet configuration. It answers two questions: which providers can carry verified writes on both links in both directions, and what CR090 timing windows those observations suggest. A separate single-host test suite can use shorter timings because all participants read the same local filesystem.

## Run and read the comparison

From the RAIkeep umbrella checkout:

```zsh
run_dir=$(mktemp -d)
probe=scripts/cloud-benchmark/measure.py
.release-venv/bin/python "$probe" --inventory --output "$run_dir/inventory.json"
.release-venv/bin/python "$probe" --output "$run_dir/measurements.json"
.release-venv/bin/python "$probe" --report "$run_dir/measurements.json"
```

The first command that runs the probe checks configured directories. The second measures replication. The third renders the saved results offline. Use a new output file per run. Progress goes to stderr and the Markdown matrix goes to stdout. Each completed route is recorded with its sample durations in the JSON file.

The four rows cover OneDrive, Dropbox, GoogleDrive and ICloudDrive. Columns show Nkosikazi to Mzansi, Mzansi to Nkosikazi, Nkosikazi to Themba and Themba to Nkosikazi. Themba refers to the configured SSH observer. Each endpoint reads its own actual RAIkeep configuration. Missing mappings, inaccessible roots, failed reads and timeouts appear in the report. A configured directory can still be offline, so inventory alone cannot establish a working route.

## What a sample measures

The coordinator sends a Python worker and the repository's Inqaba JSON5 reader over SSH. Peers need Python 3 with support for the supplied parser and noninteractive SSH. The worker writes generated, incompressible probe bytes under a unique directory at the selected provider root. No business data is required. The creating host removes its run directory when the route finishes. If cleanup fails or the process is killed, the recorded directory name identifies the residue.

Scenarios are run serially to measure the installed sync clients under their current settings. Each round writes a small flag, a fresh 1 KiB delta, a canonical file (256 KiB, then 4 MiB at the same path), and a burst of 16 fresh deltas. Later rounds update the same flag and canonical path. Success requires matching SHA-256 digests on the receiving host, including every member of the burst. Old contents and file placeholders cannot count as successful delivery.

A monotonic clock on Nkosikazi measures from before the write request through confirmation from the reader. Times include process startup, SSH, local write and flush, provider replication, polling and reading. This is an upper observation of end-to-end readiness. It does not require the hosts' wall clocks to agree. One slow or missing item stops that route and excludes the provider from fleet-wide recommendations. Individual sample times and local write durations remain available for analysis.

To explore workload limits, repeat with larger canonical files, a larger burst or more rounds. For example:

```zsh
.release-venv/bin/python "$probe" --rounds 5 --large-pit-kib 8192 --burst 64 --timeout 240 --output "$run_dir/stress.json"
```

## How to use a recommendation

At least three successful rounds of every scenario on all four routes qualify a provider. For each provider the proposed flag window rounds up the slowest flag read. The pit window covers the slowest canonical or change-file workload. The proposed buffer adds 25% of the larger window, with a five-second minimum. The ticket also allows the worst observed local write (at least five seconds) and one extra second to satisfy the strict timing inequality. These margins are reporting choices. Repeat under representative load before adopting them.

Smaller combined flag and pit windows rank ahead of larger ones. Only complete providers enter this comparison. A sole qualifying provider establishes feasibility; broader speed comparisons require another complete provider. Pricing, privacy, storage capacity and hosts outside these two links are outside the ranking. The suite reports proposals only. The operator controls any later change to TestCloud or timing.json5.

Zébio's [fleet measurement report](https://github.com/Burkhardt/AIA/blob/main/doc/MEASUREMENT_FLEET_CLOUD_SYNC_CR090.md) is supplementary background on the earlier OneDrive calibration.
