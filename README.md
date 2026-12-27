# mncs-actions

<!-- MNCS:generated:begin -->
## Project entry

Machine-native GitHub Actions and reusable automation primitives for verification, evidence, provenance, coordination, and language-pressure workflows across the MNCS ecosystem.

```bash
for suite in tests/native/*.mncs; do
  mncs-gen10 test "$suite" --library native --library ../mncs-stdlib/library --library ../MNCS-Commons/src/mncs_commons/mesh/mncs --library ../mncs-test --library ../mncs-test/native --step-budget 20000000 --format json
done
```

See [evidence/gen10-native-actions-convergence-20261227.json](evidence/gen10-native-actions-convergence-20261227.json) for the Gen-10 pure-MNCS Actions implementation and verification evidence.

Declared capabilities (declarations do not establish execution health):

- `family-verification/1` — evidence-automation (experimental)

Semantic sources and ownership: `.mncs/projections.json`.
<!-- MNCS:generated:end -->

![MNCS badge](docs/mncs-badge.svg)

Machine-native GitHub Actions and reusable automation primitives for verification, evidence, provenance, coordination, and language-pressure workflows across the MNCS ecosystem.

> **Status:** experimental foundation. The contracts in this repository are versioned, but they are not yet presented as a completed MNCS standard.

## Purpose

mncs-actions is the GitHub integration layer around the MNCS family. It turns repository events into repeatable, inspectable operations while leaving canonical semantics to the repositories that own them.

Primitives:

- `actions/verify`: run one project verifier, always emit an execution
  receipt, and package an evidence manifest only when a valid claim is
  established (`PASS`/`FAIL`/`UNKNOWN`, else `INVALID`).
- `actions/run-check`: run one family-owned provider and package its
  `check-result` plus receipt for later aggregation.
- `actions/mncs-test`: invoke the canonical `mncs-test` provider. For ordinary
  Profile 0.17 source, the compiler supplies the first-class test inventory;
  the action transports the provider result and does not duplicate test
  semantics. With `debug-on-failure`, a structured FAIL selects the separate
  `mncs-debug` provider and packages explanatory evidence without changing the
  test verdict.
- `actions/mncs-debug`: invoke the registered canonical `mncs-debug` provider
  from a `mncs.test-result/1` artifact or an explicit request, validate its
  witness, and package bounded trace/inspection/provenance/replay evidence.
  Debug `UNKNOWN` remains distinct from test `FAIL` and is optional by
  default.
- `actions/aggregate`: compose validated check-results into one
  aggregate verdict with explicit required/optional policy.
- `actions/render-badge`: render a deterministic SVG presentation badge and
  a machine-readable sidecar bound to aggregate evidence.
- `.github/workflows/mncs-family-verify.yml`: reusable family workflow
  composing the above (`mncs-validation`, `rights-provenance`,
  `project-tests`, optional backends, and precomputed additional checks).
  Internal actions are pinned to a
  synchronized immutable commit SHA so a caller pinning workflow revision
  X executes exactly action revision X (never `./actions/...`, which
  would resolve inside the caller repo, and never `@main`; see
  `docs/revision-coherence.md`); empty provider commands mean
  intentionally absent (absent optional = no effect, absent required =
  `UNKNOWN`), while explicitly listed-but-missing files stay `INVALID`.
- `.github/workflows/family-contract-canary.yml`: a separate GitHub-hosted
  deterministic canary that checks out the six current family repositories at
  the revisions recorded in `family-contracts.json`. Required canary tests
  fail if a checkout or test is skipped. This is compatibility evidence for
  fixed revisions, not proof about moving repository heads.
- `.github/workflows/mncs-development-canary.yml`: a fixed-revision vertical
  canary for the Profile 0.17 test → debug → Actions → Forge path. Its exact
  non-carrier revisions live in `family-development-contract.json`; the
  Actions workflow subject is the carrier revision and is recorded in the
  receipts.
- `family-producer-descriptors.json`: a versioned, data-only registry of the
  six bounded owner operations. Descriptors select allowlisted adapters and
  inputs; they cannot contain executable shell or Python.
- `scripts/family_producer.py` and `scripts/assemble_family_evidence.py`:
  producer-job and artifact-only aggregation stages. The latter verifies
  the bounded v2 content-addressed envelope (exact membership, digests,
  sizes, path/link checks, and revision bindings) and never checks out or
  executes a family repo.
- `schemas/family-integration-evidence.schema.json` and
  `schemas/development-pressure-evidence.schema.json`: public machine
  contracts for family observations and unresolved MNCDS-shaped obligations.
- `.github/workflows/moving-head-family-drift.yml`: a scheduled/manual
  observation that resolves each family `main` head to an exact candidate SHA,
  runs owner-native contracts, and never edits the fixed contract.
- `.github/workflows/family-contract-advance.yml`: a manual candidate path for
  evidence review; promotion still requires an explicit reviewed change to
  `family-contracts.json` followed by the fixed canary.

## Selective development evidence

For a source change, Ravel can produce a digest-bound
`mncs.verification-plan/1`. Pass it to `actions/mncs-test` with
`verification-plan`; the action forwards the exact identities to mncs-test and
`run-check` records the plan, selection level, affected surface, and typed
escalation reasons in the execution receipt and evidence manifest. A malformed
or incomplete plan is `NOT_ESTABLISHED`, never an implicit broad or narrow
claim.

`actions/mncs-debug` defaults to `diagnostic-depth: minimal` (validation,
inspection, and the typed mncs-debug sufficiency decision). If that decision
names one missing projection, the transport invokes only that projection and
rechecks sufficiency against the same witness. Request `standard` for explicit
trace/provenance or `deep` for replay and minimization. These are bounded
queries over the existing failing execution; the wrapper does not rerun
successful tests. Receipts retain the plan, sufficiency, requested operation,
and provider references so Forge can consume an existing handoff instead of
repeating it. `explicit_user_request` and
`insufficient_diagnostic_evidence` remain distinct reasons.

~~~yaml
- uses: epi13/mncs-actions/actions/verify@<pinned-sha>
  with:
    command: ./scripts/verify-mncs.sh
    result-file: .mncs/verification-result.json
    evidence-directory: .mncs/evidence
    fail-on-unknown: true
~~~

Pin an immutable reviewed commit SHA in production (see
`docs/revision-coherence.md`); never `@main` or another floating ref.

## Result contract

A verifier must write a JSON result before the action finishes:

~~~json
{
  "schema_version": "mncs.verification-result/1",
  "verdict": "PASS",
  "summary": "All required checks passed.",
  "checks": [
    {
      "id": "compile",
      "verdict": "PASS",
      "summary": "The project compiled successfully."
    }
  ]
}
~~~

The action validates the contract with the canonical `lib/mncs_actions.py`
validator, copies the result into an evidence directory, writes an
execution receipt (`execution-receipt.json`), and — only when the claim is
valid — writes an evidence manifest containing:

- the result digest;
- repository, ref, commit, workflow, run, actor, and event provenance;
- the command exit code;
- the final verification verdict;
- a reference to the sibling execution receipt.

UNKNOWN is intentionally not converted into PASS. It means that the system could not establish a positive or negative result under a valid contract. Callers decide whether an unknown result is acceptable for a particular boundary.

Malformed/missing/invalid results are `NOT_ESTABLISHED` (`INVALID` at the
action boundary) with a valid receipt but no manifest and no fabricated
UNKNOWN. A valid FAIL result is also a failing action. A valid UNKNOWN result succeeds only when fail-on-unknown is false.

`manifest-digest` is the correct digest output; `provenance-digest` is a
deprecated alias with the identical value (it always hashed the whole
canonical manifest, not only provenance).

## Composable checks

Providers emit `mncs.check-result/1` (`schemas/check-result.schema.json`):

~~~json
{
  "schema_version": "mncs.check-result/1",
  "id": "rights-provenance",
  "provider": "mncs-rights-provenance",
  "verdict": "UNKNOWN",
  "summary": "rights outcome review-required -> UNKNOWN",
  "unresolved": ["human review outstanding"]
}
~~~

`actions/aggregate` composes them (`schemas/aggregate-result.schema.json`):
required FAIL -> FAIL; required UNKNOWN/missing -> UNKNOWN; all required
PASS -> PASS. Optional UNKNOWN stays visible in `unresolved`. The reusable
family workflow accepts additional provider result paths without a new
hard-coded role and requires every supplied id to be explicitly declared as
required or optional.

Adapters (`adapters/`): `rights_adapter.py` maps
`pass -> PASS` (requires identity match), `blocked`/`invalid -> FAIL`
(valid negative), `pass-with-findings`/`review-required`/`unknown ->
UNKNOWN`, unrecognized vocabulary -> `UNKNOWN` with a drift note;
missing/contradictory reports establish no claim (`NOT_ESTABLISHED`,
never fabricated); `validator_adapter.py` maps `mncs-rs` `valid` +
`computed_status` directly, `valid=false -> FAIL`; `changeset_adapter.py`
mechanically validates the current rights-lineage ChangeSet bridge while
leaving MNCDS/Commons semantics with their owners. See `docs/adapters.md`.

The ChangeSet bridge uses the exact canonical JSON transport profile currently
implemented by `mncs-rights-provenance` v0.3. `mncs-actions` does not claim to
be a general RFC 8785 implementation; a cross-repository vector test detects
producer/consumer drift. Its recognized derivation strings are a versioned
transport constraint copied from that owner schema, not a local relationship
authority.

## Repository layout

~~~text
actions/verify/       Single-verifier action (receipt + manifest)
actions/run-check/    One provider check + receipt
actions/mncs-test/    Canonical test provider transport + evidence
actions/mncs-debug/   Canonical debugger transport + evidence
actions/aggregate/    Required/optional composition + receipt + manifest
actions/render-badge/ Deterministic SVG badge + machine-readable sidecar
adapters/             Family mappings (own no policy)
lib/mncs_actions.py   Canonical validation/aggregation implementation
schemas/              Versioned machine-readable contracts
tests/                Deterministic fixture-backed matrix
examples/             Consumer workflow examples
docs/                 Architecture and integration notes
.github/workflows/    Repository self-tests + reusable family workflow
~~~

## Self-hosted family verification

This repository consumes its own reusable workflow
(`.github/workflows/mncs-family.yml`) on every push to `main` and every pull
request. The declared boundary is
`mncs-actions-orchestration-boundary`: the owner-native pytest suite
(`project-tests`, via `scripts/mncs_project_check.py`) and immutable
action-ref hygiene (`action-pins`, via `scripts/mncs_pins_check.py`) are
required; semantic truth stays with the owner repositories. The aggregate
verdict renders the badge above (`docs/mncs-badge.svg` plus the
machine-readable `docs/mncs-badge.json` sidecar) on `main` pushes.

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

## Family protocol membrane

The family protocol separates producer, evidence provider, semantic authority,
remediation owner, transport authority, and originating project. Producer
envelopes bind exact raw contract/descriptor/file bytes and revisions; the
assembler independently validates the complete file set before writing
integration evidence. Protocol JSON and transport sizes/counts are bounded,
links and path aliases are rejected, and a declared rights context must carry
its pinned native authority record. These constraints establish what was
transported and observed, not that an owner claim is semantically true.

Workflow success and MNCS evidence are separate signals. `UNKNOWN` remains
visible, Forge isolation gaps remain unknown, and `NOT_REPRODUCED` pressure
remains unresolved until the owning authority establishes resolution.

## Presentation badge

`actions/render-badge` is deliberately downstream of aggregation. It maps an
established `PASS`, `FAIL`, or `UNKNOWN` verdict to a deterministic SVG and
emits `mncs.badge/1` JSON beside it. If no claim was established, callers may
render `INVALID`; that is a presentation state, never a claim verdict.

The sidecar can carry the aggregate-result and manifest digests, subject
repository/revision, declared boundary, and revision-binding annotations. It
contains no timestamp, so identical inputs produce byte-identical output.

```yaml
- uses: epi13/mncs-actions/actions/render-badge@<pinned-sha>
  with:
    verdict: ${{ steps.aggregate.outputs.verdict || 'INVALID' }}
    aggregate-digest: ${{ steps.aggregate.outputs.aggregate-digest }}
    manifest-digest: ${{ steps.aggregate.outputs.manifest-digest }}
    output-file: .mncs/mncs-badge.svg
    sidecar-file: .mncs/mncs-badge.json
```

## Development

Runtime actions use Bash and Python 3's standard library. Development and
family-canary tests use the fully resolved, hash-pinned dependency set in
`requirements-dev.lock` (generated from the direct pins in
`requirements-dev.txt`). Run the
local checks with:

~~~bash
bash -n actions/verify/verify.sh
bash -n actions/run-check/run_check.sh
bash -n actions/aggregate/aggregate.sh
python3 -m pytest tests/ -q
python3 scripts/check-action-pins.py
python3 scripts/family_contracts.py validate family-contracts.json
~~~

The GitHub workflows exercise the composed actions plus the reusable family
workflow against deterministic fixtures. `ubuntu-latest` remains a moving
hosted runner/toolchain boundary; action commits, sibling revisions, and
development packages are pinned and execution provenance records the runner
identity.

## Roadmap

1. Stabilize the result and evidence contracts through use in the family repositories.
2. Carry rights/provenance and validator references without duplicating their models (v2 typed family bindings now cover the pinned rights context).
3. Extend coordination and ChangeSet coverage beyond the bounded rights-lineage bridge when MNCDS/Commons publish a dedicated stable contract (current provider composition seam and mechanical bridge are implemented).
4. Add capability-gap and promotion-boundary actions once their owning contracts are stable.
5. Implement the action logic in MNCS where the language can express it without weakening observability or security (current host-language escape: process execution, filesystem, hashing, GitHub environment, and JSON canonicalization have no safe MNCS expression yet).
