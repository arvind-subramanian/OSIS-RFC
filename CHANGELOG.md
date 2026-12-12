# OSIS changelog

## 1.0.0-draft.1 — first public draft (1.0 Draft)

TODO(editor): publication date

The first public release of the Open System Intent Specification, published as a Request for Comments. No part is yet Candidate or Stable (GOVERNANCE.md §2).

### Specifications

- OSIS-0001 (foundations and architectural invariants) and OSIS-0002 (composition, interfaces and results): Draft core, levels L0–L2; L3 Proposed; L4 Experimental.
- OSIS-0003 (task projection and freshness), OSIS-0200 (JSON binding and schema) and OSIS-0006 (domain extensions), at the maturity each document states.
- OSIS-0004 (reconciliation): a Draft subset for local configuration files; the full lifecycle is Proposed.
- OSIS-0005 (governed evolution): a Proposed outline.
- OSIS-0010 (OSIS on Git): Informative.
- OSIS-0900 to OSIS-0904: case studies in cloud security, geospatial modelling, manufacturing and a cross-domain line, and a held-out payments assessment.

### Tooling and evidence

- Repository organised for publication: specification/, guides/, review/; requirement index; link and index checks in CI.
- A reference engine for compose, project and impact, with spatial, state-machine and linear-budget evaluators, and a command-line tool with CI exit codes.
- 104 conformance fixtures, including 27 soundness counterexamples found by an AI-assisted adversarial review before publication, and nine integrity regression tests.
- `conformance/robustness.py`: expectation sensitivity (511 of 511 corrupted expectations detected) and structural fuzzing (4,000 cases, no exceptions).
- Runnable examples: a one-file first example with three teams and one conflict (`example/first-steps/`), an AI support agent that issues refunds (`example/support-refunds/`, walkthrough in guides/EXAMPLE-Support-Refunds.md), a four-domain demo, and a collaborative example with a real file finding and a JavaScript consumer.

### Known limitations

review/INTEROPERABILITY-REPORT.md and README.md ("What this release does not claim") list what has not been established, including an independent implementation, a written soundness argument and any measured benefit.
