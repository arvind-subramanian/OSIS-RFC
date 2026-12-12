# OSIS conformance fixtures and reference engine

**Release 1.0.0-draft.1.** Core scalar profile `osis.core.scalar.v0`; Experimental extension profiles `osis.ext.spatial.v0`, `osis.ext.statemachine.v1` and `osis.ext.linear.v1` (OSIS-0006); interchange binding `osis.json.v0` (OSIS-0200).

- `fixtures/`: 104 self-contained cases, named after the scenarios they make executable:

  | Prefix | Source |
  | --- | --- |
  | T | OSIS-0002 §19.2 |
  | A | OSIS-0001 §11; A30–A32 are adversarial inputs for extension profiles |
  | W | Walkthrough (../guides/EXAMPLE-Support-Refunds.md) |
  | P | Projection, OSIS-0003 |
  | I | Impact |
  | G | Geospatial, OSIS-0901 |
  | M | Manufacturing, OSIS-0902 |
  | X | Cross-domain, OSIS-0903 |
  | F | Held-out payments, OSIS-0904 |
  | V | Property identity, OSIS-0006 §3 |
  | L | Linear profile reused for the firewall, OSIS-0900 §7.3 |
  | S | Soundness counterexamples (below) |

- `osis_check.py`: the reference engine (compose, project, impact) and the fixture runner. It needs PyYAML and jsonschema.
- `evaluators/`: the three reference extension evaluators. The runtime supplies them, intent never does. A snapshot may rely on one only if it lists it in `evaluation_policy.admitted_evaluators`.
- `../schema/osis-core-v0.schema.json`: the schema every input must satisfy before it is evaluated.
- `test_integrity.py`: nine regression tests for identity, disclosure and scope (run as `python conformance/test_integrity.py` from the repository root).
- `robustness.py`: expectation sensitivity and structural fuzzing (below).

```bash
pip install -r requirements.txt
python osis_check.py                 # all fixtures; exit code 1 on any failure
python osis_check.py fixtures/M02.yaml -v
```

The fixtures, not the engine, are the interoperability asset. Where the engine and an RFC disagree, the RFC is normative and the difference is a bug.

A fixture may set `runtime_evaluators: [profiles]` to simulate a runtime in which only those evaluators are installed (G05).

## Soundness counterexamples

Before publication, an AI-assisted adversarial review wrote nineteen inputs against a pre-release engine. Each produced a result the specification should not allow. All nineteen are fixed, and each fix is pinned by a fixture that the pre-release engine fails. S16 and S27 are negative controls, and A17 records a case that was handled but not tested.

| Review ID | What the pre-release engine did | Fixture | Requirement |
| --- | --- | --- | --- |
| V1 | Judged evidence as if higher were always better: an error of 0.8–0.9 m "supported" a 0.3 m limit | S01–S04 | COMP-44 |
| V2 | Summed the tightest bound of any property of the same dimension | S07, S08 | COMP-47 |
| V3 | Let an agent accept a change it co-authored, under an unrelated delegation | S11 | FND-29 |
| V4 | Applied a staging-only waiver, with no rationale, in production | S12, S13 | FND-22 |
| V5 | Dropped a waived policy from a projection that still called itself complete | S14 | PRJ-17 |
| V6 | Reported COMPATIBLE for "at most 100 ms" and "at least 200 ms" on one subject | S15, S16 | COMP-46 |
| V7 | Treated an empty evidence scope as matching every context | S05 | COMP-41 |
| V8 | Called a new natural-language precondition a checked refinement | S17 | COMP-52 |
| V9 | Routed a 1000-fold weakened requirement as "interface unchanged (checked)" | S18, A21 | COMP-51 |
| V10 | Routed nobody when a binding was deleted and a three-year waiver added | S19 | COMP-51 |
| G1 | Could not express that a guarantee holds only under some conditions | S20 | COMP-48 |
| G2 | Reported two 6 GiB consumers of one 8 GiB allocation as satisfied, silently | S21 | COMP-50 (reported; capacity is not modelled) |
| G3 | Treated a misspelt forbidden state as never reached | S22 | EXT-11 |
| G4 | Ignored the reviewed digest on an acceptance record | A03 | FND-30 |
| G5 | Counted a review whose grounds said "rejected" as acceptance | S23 | FND-31 |
| G6 | Applied a mapping from resolution to accuracy that no consumer had accepted | S24 | COMP-53 |
| G7 | Established a 99th-percentile budget from two median bounds | S09, S10 | COMP-47 |
| G8 | Let an evidence record's stated result override its own figures | S06 | COMP-45 |
| G9 | Ignored a context fact contradicting a provider's load assumption | S25–S27 | COMP-49 |

Each fix was chosen to fail safe: where the engine cannot tell, the result is UNRESOLVED or NOT_ASSESSED, never a pass.

## Extension and domain fixtures

| Area | Fixtures | What is pinned |
| --- | --- | --- |
| Extension evaluators | G01, M01, M02, F01 | Evaluator identity in every finding; counterexamples |
| Admission and absence | G04, G05, F02 | Not admitted or not installed leaves the obligation UNRESOLVED; the others still evaluate; the status stays OPEN |
| No silent transformation | G02 | Different CRS: UNRESOLVED, not reprojected; resolution is not accuracy |
| Property identity and mapping | V01, V02, G03 | Same name in different vocabularies is not the same property; an undefined property is UNRESOLVED; a mapping is applied with its loss reported |
| Cross-profile composition | M02, X01, X02, L01 | A contradicted condition propagates to an aggregate; an aggregate CONFLICT only when the lower bounds already exceed the budget |
| Domain evidence | G01, G02, M03 | Simulation and capability evidence scoped to a dataset or calibration |
| Concerns, questions, domain knowledge | G06, P04, P05 | Never obligations; projected separately; aggregates and shared properties projected |
| Profile value validation | A30, A31, A32 | Malformed values are INVALID_INPUT, not verdicts |

## Robustness checks

Run `python conformance/robustness.py` from the repository root. Results for engine 1.0.0-draft.1:

| Check | Result |
| --- | --- |
| Expectation sensitivity: corrupt every string value in every fixture's expected result | 511 of 511 detected |
| Malformed and adversarial input fixtures | 45 (including A30–A32 and S01–S27) |
| Structural fuzzing: 4,000 random deletions and type substitutions across all fixture inputs (seed 1) | No exceptions: 3,160 INVALID_INPUT, 840 defined results. A further 20,000 cases (seed 7) also raised none |

Preparing these results found one crash: an undefined unit on an aggregate obligation raised an exception instead of a result. It now returns UNRESOLVED with reason `semantic_mapping`, as OSIS-0002 §10.2 requires for an undefined unit.

Expectation sensitivity shows that the runner detects a wrong expected result. It does not show that the engine is correct: the fixtures are only as good as the cases they encode.

## Fixture format

A fixture holds an `input` snapshot (OSIS-0200) and a partial `expect`. Projection fixtures add `operation: project` and a `task`; impact fixtures use `operation: impact` with `base` and `candidate` snapshots.

```yaml
id: T48
title: '...'
covers: [FND-03, COMP-36]
input:
  evaluation_time: '2026-11-01T00:00:00Z'
  mode: baseline                    # or candidate
  trust_registry:                   # the only source of authority (FND-23)
    authority: {'urn:ex:app': [team-app], 'urn:ex:svc': [team-svc]}
    domains:   {}                   # optional: subjects a module's issuer may govern
    delegations: {}                 # optional: narrowly delegated authority, e.g. for agents
  modules: [...]                    # statements carry type, force, scope, route, predicate or text
  acceptance: [...]
  bindings: [...]                   # consumer: obligation or assumption; provider: guarantee
  evidence: [...]                   # claim, method, scope (or universal: true), result or interval
expect:
  scoped_aggregate: UNKNOWN
  findings: {'urn:ex:app@1.0.0#latency': {status: UNRESOLVED, reason: provider_not_accepted}}
  error_contains: '...'             # for INVALID_INPUT cases: the specific error expected
  absent_text: ['42']               # strings that must not appear anywhere (disclosure)
```

## What a compose report contains

| Field | Meaning |
| --- | --- |
| `mode` | baseline or candidate; candidate findings that rely on unaccepted content carry `hypothetical: true` |
| `scoped_aggregate`, `system_aggregate` | Semantic aggregate over contract-route obligations; NO_APPLICABLE_OBLIGATIONS when there are none |
| `findings` | Contract-route results: `status`, `kind` or `reason`, `basis`, `claim_type: semantic` |
| `obligations` | Every obligation with its route (contract, evidence, review) and outcome |
| `engineering_status`, `open_obligations` | CONFLICT, OPEN, CONDITIONAL or SATISFIED, and the list of what is open |
| `assurance` | Evidence assessment per claim: SUPPORTED, CONTRADICTED, CONFLICTING, INCONCLUSIVE, STALE or NOT_ASSESSED with a reason |
| `governance` | Dispositions, ChangeSet results, rejected acceptance records and acceptance records not bound to a content digest |
| `shared_reliance` | Guarantees that discharge more than one obligation; shared capacity is not checked (COMP-50) |
| `pending`, `requests`, `excluded`, `waivers_applied`, `advisory`, `limitations`, `reproducible`, `snapshot` | As named; `snapshot` is an order-insensitive digest of the inputs |

## Coverage

| Executable now (104) | Needs a later level |
| --- | --- |
| T01 T02 T03 T03b T05 T06 T07 T08 T09 T10 T11 T12 T14 T16 T17 T18 T30 T33 T34 T36 T38 T39 T40 T44 T47 T48 T48b T49 T50 T51 T52 T53 T54 T54b; A03 A12 A17 A18 A20 A21 A23 A25–A32; W1–W3; P01–P05; I01 I02 I03; G01–G06; M01–M04; X01 X02; F01 F02; V01 V02; L01; S01–S27 | Hierarchy (L3): T19a–c, T20, T21, T21b, T25, T26, T37, T41, T45. Extended profiles (L4): T04, T22–T24, T27–T29, T31, T32, T42, T43. Operational: T13, T15, T35. Planned: T46. |

## Known simplifications

- One binding per consumer obligation; multi-provider bindings are rejected rather than guessed.
- Evidence applicability uses exact matching of method and scope keys against the evaluation context. Richer applicability rules belong to an assurance profile.
- Joint consistency is checked between scalar obligations on the same property of the same subject whose scopes can hold together. A contradiction that depends on a mapping between properties, such as OSIS-0900 F-9, is correctly not detected.
- Impact compares guarantees and assumptions per interface by identifier, using the scalar refinement criterion, and classifies changes to mandatory obligations (COMP-51). A changed guarantee in an extension profile is classified `unknown`, since refinement is defined only for the scalar profile (I03).
- Shared capacity is reported, not checked: one guarantee relied on by several obligations is listed under `shared_reliance` (COMP-50).
- Context facts discharge assumptions only for keys listed in `evaluation_policy.trusted_context`; any fact may contradict one (COMP-49).
- A delegation's `permits` distinguishes descriptive changes from commitment changes only. Finer grants, such as "this property, within this range", are not yet expressible.
- The spatial evaluator uses axis-aligned bounding boxes and never reprojects. The state-machine evaluator checks declared models, with no timing. The linear evaluator implements `series_sum` only, over hard bounds, and cannot check measurement boundaries or omitted overheads.
- Joint satisfiability of retained conditions is checked for scalar conditions only.
