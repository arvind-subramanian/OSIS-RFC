# OSIS governance

*Release 1.0.0-draft.1. Licensing (§1) is decided. The rest is a proposal by the editor for discussion.*

## 1. Licensing

| Material | Licence | Rationale |
| --- | --- | --- |
| Specification text (RFCs, overview, FAQ, examples) | CC BY 4.0 | Allows anyone to quote, adapt and implement with attribution |
| Reference checker and fixtures | Apache License 2.0 | A permissive licence with an explicit patent grant, suitable for commercial and open implementations |

The licence texts are in [LICENSE](LICENSE) (Apache 2.0) and [LICENSE-SPEC.txt](LICENSE-SPEC.txt) (CC BY 4.0), and [NOTICE](NOTICE) says which applies to which files. Contributions are accepted under the same licences, with a Developer Certificate of Origin sign-off on each contribution ([CONTRIBUTING](CONTRIBUTING.md)). A patent policy for the specification itself, such as a royalty-free commitment by contributors, is not yet decided. It will be decided before any part becomes Candidate, and before any move to a neutral home. Until then, organisations whose policies require a patent commitment before contributing should say so; that tells us the decision is needed sooner.

## 2. Maturity lifecycle

OSIS-0001 §1.1 defines the first three maturity labels. The full lifecycle is:

| Label | Meaning | Entry criteria |
| --- | --- | --- |
| Experimental | A sketch of what a later profile must handle | Editor's judgement |
| Proposed | The design is offered for review; semantics are incomplete | A written rationale and at least one worked example |
| Draft | Intended to be stable; wording may change | Fixtures for the principal cases; no open objection of substance about the design |
| Candidate | Ready for implementation feedback | Complete fixtures for the level; one implementation independent of the editor passes them |
| Stable | Suitable for interoperable products | Two independent implementations pass the fixtures and interoperate on shared inputs; a 60-day public review closes with no unresolved objection of substance |

At release 1.0.0-draft.1, levels L0–L2 are Draft, L3 is Proposed, and L4 is Experimental. No part is yet Candidate. OSIS-0006 and the three extension evaluators are Experimental; the vocabularies are illustrative.

## 3. Rules for changing the specification

1. **No normative change without a fixture**, or a stated reason why the behaviour cannot yet be expressed as one. Fixtures are the shared ground truth; prose follows them.
2. **A disagreement with a fixture is filed against the fixture.** Such disagreements usually expose an ambiguity, and they are the most valuable feedback the specification receives.
3. **Identifiers are never reused.** FND, COMP, REC, T and A identifiers that are withdrawn remain reserved and listed as withdrawn.
4. **Breaking changes are allowed before a part is Candidate** and are listed in the changelog with their migration consequence.
5. **Claims about external work must be checked against its published documentation** and dated. Comparative claims require evidence.

## 4. Decision-making

While the specification is a draft, the editor maintains it and decides with recorded rationale, seeking rough consensus in open issues. Objections of substance, meaning objections that identify a technical or practical flaw rather than a preference, are recorded with their resolution. Before any part becomes Stable, the intention is to move the specification to a neutral home with a multi-party steering group, so that no single vendor or implementation controls it.

## 5. Conflicts of interest

Contributors who maintain an implementation, including the editor, disclose it when they propose changes that affect conformance. The reference checker exists to make the semantics testable. It confers no conformance advantage on any product.

## 6. Name

"OSIS" and "Open System Intent Specification" may be used to describe implementations that state the release, levels, roles and profiles they support (OSIS-0001 §11), and the fixtures they pass. Claims of "OSIS conformance" without that statement are discouraged.
