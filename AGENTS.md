# MNCS agent execution contract

This file is the machine-discoverable binding between agents working in this
repository and the MNCS ecosystem. `mncs-actions` is a **pure Gen-10 MNCS-Lang**
repository with zero tracked Python or shell implementation files.

## 1. Pure MNCS-Lang implementation

All executable semantics live in MNCS-Lang under `native/mncs/actions/*.mncs`
and `programs/mncs_actions_cli.mncs`. GitHub-required declarative YAML under
`actions/*/action.yml` and `.github/workflows/*.yml` must remain minimal
declarative dispatch to `mncs-gen10` with zero embedded host-language business
logic or fallback paths.

## 2. Prefer MNCS stdlib over repository-local substitutes

Do not add a local helper for something `mncs-stdlib` already provides or
should provide. If the stdlib lacks a needed primitive, record a pressure event
and route it to the owning authority.

## 3. Fixed semantic authority table

When MNCS cannot cleanly express or perform a required operation, route it to
the owning authority (enforced by `native/mncs/actions/pressure.mncs` and
`tests/native/pressure_and_obligations_tests.mncs`):

| surface             | semantic authority     |
|---------------------|------------------------|
| pressure semantics  | MNCDS                  |
| rights semantics    | mncs-rights-provenance |
| coordination        | MNCS-Commons           |
| language capability | mncs-language          |
| assurance semantics | mncs-forge             |
| transport           | mncs-actions           |

Foreign-language scaffolding that hides a genuine MNCS deficiency is a
conformance failure.

## 4. Native verification and self-check

Run all native test suites via canonical `mncs-gen10 test`:

```bash
for suite in tests/native/*.mncs; do
  mncs-gen10 test "$suite" \
    --library native \
    --library ../mncs-stdlib/library \
    --library ../MNCS-Commons/src/mncs_commons/mesh/mncs \
    --library ../mncs-test \
    --library ../mncs-test/native \
    --step-budget 20000000 --format json
done
```

Run the native CLI self-check emitting `mncs.check-result/1`:

```bash
mncs-gen10 run-app native-applications/actions-cli.json \
  --library native \
  --library ../mncs-stdlib/library \
  -- self-check
```

## 5. Distributed claims require execution receipts

Any claim involving remote execution must be backed by an execution receipt
(`schemas/execution-receipt.schema.json`) identifying host identity, OS/arch,
native versus emulated execution, toolchain versions, and artifact hash. A
requested remote run that silently fell back locally is a failure (enforced by
`native/mncs/actions/providers.mncs`).

## 6. Badges derive from revision-bound evidence

The badge (`docs/mncs-badge.svg` plus `docs/mncs-badge.json`) renders the
current verdict. Never edit badge artifacts by hand to look green; promotion
must bind the current HEAD commit, established claim status, and aggregate +
manifest digests (enforced by `native/mncs/actions/badge.mncs`).
