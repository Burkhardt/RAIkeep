# Mandatory direct pit access checks

CR116 Increment 1 applies to Bitola, rail, the RaiGuard compiler analyzer and
Vikela. Direct reads can omit pending ChangeFiles and revision decisions.
Direct writes bypass optimistic Master.flag tickets. A warning or a
justification comment leaves both failure modes possible. The standalone
tools therefore treat recognizable direct pit access as a mandatory error.
Use the appropriate Pit API for the operation.

A known filename suffix is enough. The analyzer need not know the directory.
Dynamic filenames remain a limit of static analysis. The TypeScript providers
own their internal file operations. RAI026 still applies inside them.

## Migration

- Bitola ignores no RAI025 finding on the strength of a comment.
  RAI001 and RAI002 are advisory and accept a reason. Existing warning gates
  stay usable as consumers replace raw calls. Review before promoting these
  two rules to warning in the release adopted by Engenho v0.9.0.
- Remove rail ignore directives and RaiRuleExemption annotations for RAI025.
  They no longer silence it. The compiler descriptor is non-configurable.
- Remove RAI025 from Vikela's CLI and project disable lists. These options
  now return usage error 2. Change Pylint selectors from W9025 to E9025.
  The symbolic name remains vikela-direct-pit.
- Run the standalone checkers in CI. A host such as Pylint or Deno lint
  controls which plugins it loads and which diagnostics it displays.
  Host-level filtering cannot establish that the standalone check passed.

This increment keeps the current CLI JSON schema, Matiz measurements and
TypeScript version. No automatic rewrite can infer the intended historical
projection, access mode or ordering requirements.
