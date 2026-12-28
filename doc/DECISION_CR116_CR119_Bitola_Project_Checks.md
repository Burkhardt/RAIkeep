# Bitola project checks and editor integration

The bitola check command keeps its existing arguments and exit thresholds. The CLI selects the nearest project configuration for the first input. A resolved project uses typed analysis. Standalone text and stdin retain text analysis. The JSON mode field identifies the path. A fallback explanation accompanies unsupported project options, mixed roots or unresolved Deno mappings. Run unrelated projects separately. Directory discovery skips build outputs including .next, coverage and dependencies.

Requiring a compiler project for stdin would break Monaco snippets. Relying solely on variable spelling misses renamed identities. Editors can instead pass their TypeScript 6.0.3 program and checker to analyzeProgram. Consumers should share the compiler peer and inspect mode before relying on inferred types. Bitola does not replace compiler type checking.

RAI043 needs multiple files. Scanning one editor buffer cannot establish that an export has no callers. Inspect manifest exports and framework entry points before removing symbols. Use bitola.publicApi in package.json or deno.json for public libraries. The new recommendations affect --fail-on recommendation. Existing warnings and errors still govern --fail-on warning. No migration of pit data or CLI arguments is required.
