# Bitola Tier 2 cookbook for Monaco

Cize and Yebo can use these examples with Ingwe. Select the smallest matching operation, inspect callers and ask which outcome must survive failure. These TypeScript sketches use application ports. Adapt the ports to the actual service. Run Check (Bitola) before and after, then run the indicated failure test. A clean static scan alone cannot verify recovery or timing.

## 1. Roll back a failed local binary upgrade

Before, cli/update.ts could destroy the running installation with a failed build.

```ts
await compile(live)
```

After, save the original revision before updating the dedicated deployment checkout. Keep all binary paths on one local filesystem.

```ts
const head = await currentRevision()
await buildCandidate(candidateRevision, live + ".tmp")
await assertVersion(live + ".tmp", expected)
await copyVerified(live, live + ".bak")
try {
  await rename(live + ".tmp", live)
  await restart()
  await requireHealthy("/health", deadline)
} catch (error) {
  await rename(live + ".bak", live)
  await restoreDeploymentRevision(head)
  await restart()
  throw error
}
```

Force an unhealthy process and verify the old version, HEAD and health. Limit this pattern to local executables. Never swap replicated files, pits or tickets.

## 2. Publish manifests last and commit metadata after verification

Before, a VideoImportInbox reader could see a stream before any segments arrived.

```ts
await writeItemMeta({ hasAbrStream: true })
await slowCopy(stream)
```

After, encode in local scratch and let iorg file each group.

```ts
const staged = await encodeOnScratch(input)
await organizeAndVerify(staged.segments)
await organizeAndVerify(staged.mediaPlaylists)
await organizeAndVerify(staged.entryManifests) // .mpd and master .m3u8
await verifyReferences(staged)
await writeItemMeta({ hasAbrStream: true })
```

Fail a segment upload. No new entry manifest or positive metadata should be published. Replicas can still observe different arrival orders.

## 3. Finish once and keep logging off the request path

Before, abort and reap could both count the same job.

```ts
job.status = "aborted"
reapedCount++
await new Pit(options).save()
```

After, abort, timeout and successful completion all call one synchronous transition.

```ts
function finish(job: Job, status: Terminal, logger: RunLoggerPort) {
  if (isTerminal(job.status)) return
  job.status = status
  releaseSchedulerKeys(job)
  recordCompletion(status)
  logger.enqueue(snapshot(job))
}
const deadlineMs = Date.now() + timeoutMs
await Promise.race([execute(job), timeoutAt(deadlineMs)])
```

Inject a bounded queue with observable failures. Its daemon worker reuses a Pit handle. On SIGTERM or SIGINT stop intake, drain, save and dispose in finally. Race abort against timeout and check for one metric, one release, one log entry and no stranded flag.

## 4. Redact nested values and supply the real runner

Before, a nested token could leak and a dummy runner could report success.

```ts
log({ ...config, token: "***" })
await run(dummyContext)
```

After, traverse JSON objects and arrays. Preserve boolean indicators and non-secret catalog names such as cloudKeys.

```ts
function redact(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(redact)
  if (!value || typeof value !== "object") return value
  return Object.fromEntries(Object.entries(value).map(([key, v]) =>
    [key, /(?:token|secret|password|api[_-]?key)$/i.test(key) &&
      typeof v !== "boolean" ? "***" : redact(v)]))
}
log(redact(config))
await requireSuccess(await ctx.exec(command, args))
```

Test nested credentials, hasToken, cloudKeys and a real failing command. Extend the secret key list for each schema.

## 5. Share the probe schema and preset catalog

Before, the parser expected rotation even when the probe omitted it.

```ts
const video = parse(await probe("stream=width,height"))
const presets = ["Cinema"]
```

After, make MediaProbeService own both the query and the matching parser.

```ts
const fields = "stream=width,height:stream_side_data=rotation"
const video = parseProbe(await probe(fields))
const presets = VideoPresetsCatalog.map(preset => preset.name)
```

Feed a rotated portrait clip through the service and verify Stadium classification from the catalog.

## 6. Require evidence and make ordering explicit

Before, an empty batch could pass and all work ran serially.

```ts
let peerVerified = true
for (const item of items) await check(item)
```

After, bound independent I/O and serialize work that shares a GPU or requires propagation.

```ts
const checks = await mapBounded(items, 4, check)
const peerVerified = checks.length > 0 && checks.every(result => result.ok)
// SequentialExecutor
await jobs.reduce((prev, job) => prev.then(() => encode(job)), Promise.resolve())
```

Test zero inputs, one failure, bounded concurrency and exact GPU job order. Retain clear ordered loops where appropriate.
