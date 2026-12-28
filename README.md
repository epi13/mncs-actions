# mncs-actions

<!-- MNCS:generated:begin -->
## Project entry

Machine-native GitHub Actions and reusable automation primitives for verification, evidence, provenance, coordination, and language-pressure workflows across the MNCS ecosystem.

```bash
bin/mncs-actions self-check
```

```bash
bin/mncs-actions test-family-and-traversal
```

Declared capabilities (declarations do not establish execution health):

- `family-verification/1` — evidence-automation (experimental)

Semantic sources and ownership: `.mncs/projections.json`.
<!-- MNCS:generated:end -->

## Running the native checks

Use Gen-10 on PATH with sibling checkouts of Stdlib, Test and MNCS-Commons.
The [CI workflow](.github/workflows/ci.yml) pins the compiler and dependencies.
Set `MNCS_LIBRARY_PATH` to the absolute Stdlib library directory before
invoking a launcher. In a linked worktree set `MNCS_STDLIB_ROOT`,
`MNCS_TEST_ROOT` and `MNCS_COMMONS_ROOT` to the respective checkout roots.

```bash
export MNCS_LIBRARY_PATH="$(realpath ../mncs-stdlib/library)"
bin/mncs-actions self-check
bin/mncs-actions test-aggregate
bin/mncs-actions test-family-and-traversal
bin/mncs-actions-coherence tests/empty-external-request.json result.json
```

On Windows use a Gen-10 build with the Compiler structured publication fix. Run `mncs.exe run-launcher bin/mncs-actions self-check` and
the same form for the other commands. The [manifest](.mncs/project.json)
lists the seven native suites and the CLI self-check. CI runs every suite
and uploads its receipt. The [reusable workflow](.github/workflows/mncs-family-verify.yml)
requires at least one matching suite. See [the example](examples/native.yml).

## What the commands establish

- The suite routes run Gen-10 tests of the actual modules under
  [native/mncs/actions](native/mncs/actions). The selection regression checks
  that a repository must match a complete identifier in the supplied plan.
- The coherence launcher reads an external evidence request and writes
  decisions, a dispatch queue and a summary. It requires an input path
  and an output path. Use a fresh output file.
- The CLI self-check emits a native check result for internal contracts.
  The existing verify, run-check, aggregate, render-badge, mncs-test,
  mncs-debug and pressure verbs invoke that same self-check. Their result
  does not establish the status of a caller's project, run its providers,
  publish evidence or promote a badge. Use the native suite receipts for
  this repository's verification.

The [schemas](schemas) and [design documents](docs) describe wider family
contracts. Older host-adapter workflows and examples are available in
Git history at `39dffd8`. The committed badge reflects its own recorded
revision. Consult the workflow runs for the latest results.

## Ecosystem boundary

| Concern | Owning repository | Role of this repository |
| --- | --- | --- |
| Development and promotion rules | MNCDS / MNCS | Invoke and transport checks |
| Language and compiler capability | mncs-language | Surface compiler results and capability gaps |
| Test semantics and TestResult | mncs-test | Invoke and transport; do not reinterpret tests |
| Debugger semantics and witnesses | mncs-debug | Invoke, validate, and transport bounded evidence |
| Cross-repository coordination | Commons | Emit records that can be consumed by coordination workflows |
| Rights and provenance semantics | mncs-rights-provenance | Carry references and digests; do not redefine authorization |
| Pressure experiments and candidate work | Forge | Run bounded verification and preserve evidence |
| GitHub execution glue | mncs-actions | Provide reusable Actions and workflows |

The action should not silently invent canonical evidence relationships, rights, or promotion authority. Those belong to the appropriate MNCS-family contract.
