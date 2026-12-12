# Specification

Normative RFCs and informative case studies for OSIS release 1.0.0-draft.1.

| Document | Title | Kind | Maturity | Requirement prefix |
| --- | --- | --- | --- | --- |
| [OSIS-0001](OSIS-0001.md) | System Intent: Foundations and Architectural Invariants | Normative | Draft | `FND` |
| [OSIS-0002](OSIS-0002.md) | Composable System Intent, Hierarchy and Intent Interfaces | Normative | Draft; L3 Proposed; L4 Experimental | `COMP` |
| [OSIS-0003](OSIS-0003.md) | Task Projection and Completeness | Normative | Draft | `PRJ` |
| [OSIS-0004](OSIS-0004.md) | Reconciliation and Change | Normative | Draft subset; lifecycle proposed | `REC` |
| [OSIS-0005](OSIS-0005.md) | Proposal and Acceptance | Normative | Proposed outline | — |
| [OSIS-0006](OSIS-0006.md) | Extensions: Vocabularies and Evaluators | Normative | Draft; Experimental | `EXT` |
| [OSIS-0010](OSIS-0010.md) | Binding to Git, CODEOWNERS and CI | Informative | Informative | — |
| [OSIS-0200](OSIS-0200.md) | Interchange Binding | Normative | Draft | — |
| [OSIS-0900](OSIS-0900.md) | Cloud NGFW worked example | Informative case study | Draft for discussion | `SEC`, `PRV`, `AV` (illustrative) |
| [OSIS-0901](OSIS-0901.md) | Geospatial / flood case study | Informative case study | Executable | — |
| [OSIS-0902](OSIS-0902.md) | Manufacturing case study | Informative case study | Executable | — |
| [OSIS-0903](OSIS-0903.md) | Cross-domain case study | Informative case study | Executable | — |
| [OSIS-0904](OSIS-0904.md) | Held-out payments assessment | Informative case study | Assessment | — |

See also the generated [requirements index](REQUIREMENTS-INDEX.md).

## Reading requirement identifiers

A requirement identifier is a stable reference. It is never renumbered. Fixtures, findings and reviews cite it.

| Prefix | Document | Meaning |
| --- | --- | --- |
| `FND` | OSIS-0001 | Foundations |
| `COMP` | OSIS-0002 | Composition and results |
| `PRJ` | OSIS-0003 | Projection |
| `REC` | OSIS-0004 | Reconciliation |
| `EXT` | OSIS-0006 | Extensions |
| `SEC`, `PRV`, `AV` | OSIS-0900 | Illustrative prefixes in the cloud NGFW case study |

Other code families readers meet:

- Divergence classes **D1–D7** (OSIS-0004).
- Conformance levels **L0–L4**.
- Fixture prefixes (from [`conformance/README.md`](../conformance/README.md)):

| Prefix | Source |
| --- | --- |
| T | OSIS-0002 §19.2 |
| A | OSIS-0001 §11; A30–A32 adversarial extension inputs |
| W | Walkthrough ([EXAMPLE-Support-Refunds](../guides/EXAMPLE-Support-Refunds.md)) |
| P | Projection, OSIS-0003 |
| I | Impact |
| G | Geospatial, OSIS-0901 |
| M | Manufacturing, OSIS-0902 |
| X | Cross-domain, OSIS-0903 |
| F | Held-out payments, OSIS-0904 |
| V | Property identity, OSIS-0006 §3 |
| L | Linear profile / firewall, OSIS-0900 §7.3 |
| S | Soundness counterexamples |
