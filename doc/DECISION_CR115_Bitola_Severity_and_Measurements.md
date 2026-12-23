# Bitola severity thresholds and function measurements

CR115 changes `bitola check` and the Bitola library. Engenho needs enforceable
architecture checks while Matiz needs structural data even for clean editor buffers.

## CI and editor behavior

Use an ordered threshold. The default `error` gate leaves warnings and
recommendations visible. Existing Engenho invocations with `--fail-on warning`
continue to block errors and warnings. Projects wanting every finding to block
can opt into `--fail-on recommendation`. A nonempty diagnostic list alone
would block adoption on existing sources. Hiding advisory results would
remove the information Matiz and maintainers need.

CLI JSON `ok` reflects this gate. Library `analyze(file, source)` uses the
default gate. The exported `passes(diagnostics, threshold)` supports stricter
clients. Keep `inspect(file, source)` for clients using offset spans. Consumers
with exhaustive severity switches must add `recommendation` and map it to Info.
The Deno plugin retains RAI024–026 because Deno controls its own lint exit policy.

Use TypeScript parser diagnostics from the same source tree. A recovered
partial tree could falsely indicate clean code, so parser errors block every
threshold and return empty measurements. Type checking stays with the host.

## Measurement boundaries

Each named function, method or named arrow receives one record. Line bounds
are inclusive. Body length counts distinct nonblank lines occupied by tokens,
excluding the function’s outer block braces and comment-only lines.
Physical body counts and stage banners include nested source. Named inner
functions start new branch and depth counts. Inline anonymous callbacks
contribute to the enclosing function. An else-if chain shares one depth.
Branches count each if, loop, case, catch, ternary, logical AND and logical OR.
Stage banners use numbered line comments such as `// --- Stage 2` and `// === Stage 3`.

The CLI concatenates the same seven-field records in scan order. For file
identity use one buffer per request. Adding a filename or a fuzzy grade to
each record would change the shared contract. Matiz owns grading.

RAI029 looks for code structure in literal text, excluding interpolation
expressions. It is a heuristic. Use a reasoned, rule-specific exemption
above the source when intentional. RAI026 and syntax errors remain mandatory.
