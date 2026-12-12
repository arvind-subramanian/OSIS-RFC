# OSIS 1.0 Draft — Review evidence and remaining gaps

**Status: experimental project RFC, release 1.0.0-draft.1.** This report distinguishes executable results from proposed capabilities. It is not an independent conformance certification or user study.

## Reproduction

```sh
pip install -r conformance/requirements.txt
python conformance/osis_check.py
python conformance/test_integrity.py
python conformance/robustness.py
python3 -I -B conformance/osis_check.py conformance/fixtures/S*.yaml   # the soundness counterexamples alone
bash example/support-refunds/demo.sh
bash example/cross-domain/demo.sh
python example/collaborative-engineering/demo.py  # Node.js 18+
```

Observed for release 1.0.0-draft.1 (Python 3.13, PyYAML 6.0.3, jsonschema 4.26.0, Node 22):

| Test | Result |
|---|---|
| Conformance fixtures | 104/104 passed |
| Soundness counterexamples (S fixtures) | 27/27 passed; each except the negative controls S16 and S27 fails against the pre-release engine |
| Expectation sensitivity | 511 of 511 corrupted expected values detected |
| Structural fuzzing | 4,000 mutated inputs, no exceptions (a further 20,000 with another seed, none) |
| Integrity regressions | 9/9 passed |
| Support-refunds script | Exit 0, scripted review and handoff |
| Cross-domain script | All nine expected exit verdicts matched |
| Collaborative script | Passed: separately compatible candidates, incompatible combined candidate; actual local file finding; freshness change; JS consumer; subsequent matching file |

## What reviewers can challenge

| Audience | Executable evidence | Not yet established |
|---|---|---|
| Agentic AI experts / standards | Portable JSON envelopes, separate JS consumer; explicit scope relative to existing protocols | Independent evaluator semantics, normative cross-language canonicalization, standardization need, actual multi-framework exchange |
| Architects | Existing module includes, candidate compatibility, narrow real configuration reconciliation | Real multi-repository deployments, economic benefit, reference/evidence invalidation and maintenance costs in production |
| Framework builders | Local CLI adapter, projection, finding handoff, conservative freshness check | MCP/A2A server, LangGraph or coding-agent integration, authenticated remote service, runtime invalidation hooks |
| Formal methods | Decidable scalar fragment with exact arithmetic; no vacuous entailment; joint consistency; 27 soundness fixtures | A written soundness argument for the scalar fragment; any proof for L3/L4; capacity and temporal profiles |
| Security and safety | Authority only from the trust registry; authors cannot accept; delegations limited to what they permit; content-bound acceptance; waivers scoped and shown | Authenticated identities and signatures; tamper-evident history; a threat-model review by someone outside the project |
| Evaluation | A protocol with information-equivalent arms, sample-size table and a pilot design | Any result |

## Soundness counterexamples

Before publication, an AI-assisted adversarial review found nineteen inputs on which a pre-release engine reported success, or silence, where the specification required otherwise. All nineteen are fixed, and COMP-44 to COMP-53, FND-29 to FND-31, PRJ-17 and EXT-11 state the rules the fixes enforce. The table in `conformance/README.md` maps each finding to its fixture. Two evaluators changed results for some inputs, which under EXT-09 makes them new profiles: `osis.ext.linear.v1` and `osis.ext.statemachine.v1`.

What the corrections do not establish: that no further unsound cases exist. The review was AI-assisted and targeted. An independent formal review of the scalar fragment, and an independent implementation, remain the next gates.

## Integrity issues addressed before publication

| Issue | How the reference handles it | Remaining limitation |
|---|---|---|
| Ordered arrays share digest | Restricted path-specific unordered collections, full SHA-256 | Canonical cross-language numeric/Unicode specification and authenticated signatures not established |
| Withheld interface content in projection and aggregate | Direct predicate redaction and aggregate exclusion, explicit coverage | Not a comprehensive disclosure/security audit; metadata, free text and externally supplied findings require trusted views |
| Projection completeness | Local interfaces and declared dependency traversal; separate task relevance | Undeclared edges, selector coverage and task mapping not established |
| Conditional mappings | Exact context scope, unresolved if absent or mismatched | Rich applicability predicates and semantic mapping validation remain open |
| Evaluation identity | Separate snapshot/evaluator identity | Does not hash evaluator binaries or prove reproducibility across implementations |
| Contradicted provider evidence | Direct reliance assurance; no SATISFIED when adverse direct reliance is present | Transitive assurance and broader readiness policy not implemented |
| Approval digest | Review tied to concrete candidate, missing content is unbound; acceptance records with a digest are checked against content (FND-30) | Authenticated and atomic publication, and baseline and policy binding, remain proposed |
| Linear aggregation semantics | Explicit preconditions; one named stage property, percentiles refused (COMP-47) | Measurement boundaries and omitted overheads still rely on the author |
| Active composition alternatives | Specify explicit caller-selected active set | Automatic variant activation not implemented; original cross-domain edge example still contains cloud module/binding |
| Vocabulary identity | Snapshot pins supplied vocabularies | Per-property cross-version identities not implemented |

## Next review gate

Obtain an independent review of the proposed semantic subset, write an independently authored evaluator from the RFCs and schemas, integrate one existing agent framework through MCP or a native adapter, and run the longitudinal mixed-team evaluation with information-equivalent baselines. Do not claim measured adoption benefit or readiness until these results exist. The new output schema is structural and intentionally incomplete for nested report semantics. General-purpose reconciliation and governed evolution are proposed beyond the narrow executed subset. No real autonomous agent, simulation, authenticated participant or actual organization was involved in the demonstrations.
