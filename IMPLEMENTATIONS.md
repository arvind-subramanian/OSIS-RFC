# Implementations and prototype work

*Release 1.0.0-draft.1.*

OSIS did not begin as an abstract modelling exercise. It was informed by prototype work on agent-driven engineering. This page lists what is implemented in this release and how to report another implementation. The specification must stand without any particular implementation; this page exists so that readers can see where its ideas come from and what has actually been tried.

## 1. Implementations in this release

| Implementation | Capabilities | Profiles and bindings | Status |
| --- | --- | --- | --- |
| Reference engine (`conformance/osis_check.py`) | `intent.read`, `intent.govern` (acceptance, waivers, ChangeSets, delegation), `intent.compose`, `intent.project`, `intent.impact` | `osis.core.scalar.v0`; `osis.ext.spatial.v0`, `osis.ext.statemachine.v1`, `osis.ext.linear.v1` (Experimental); `osis.json.v0` | Informative. All 104 fixtures pass; `conformance/robustness.py` reports expectation sensitivity and 4,000-case structural fuzzing with no exceptions. Governance is logical record evaluation, not authentication or publication. |
| Command-line tool (`tools/osis.py`) | The same operations, plus multi-file snapshots and CI exit codes | As above | Informative. Drives the runnable example. |
| Runnable example (`example/support-refunds/`) | Capture, compose, project, finding, govern, impact, handoff | As above | Illustrates the loop. No language model is called. |
| Cross-domain demo (`example/cross-domain/`) | Compose across geospatial, manufacturing, cross-domain and payments snapshots | All four profiles | Illustrative figures; verdicts are pinned by fixtures |
| Reference evaluators (`conformance/evaluators/`) | Spatial relations, state-machine reachability, series-sum budgets | One profile each; manifests in `extensions/` | Experimental. Bounding boxes only; declared models only; series sums only. |

Each conformance declaration follows OSIS-0001 §1.1:

```yaml
implementation: osis-reference-engine
specification: 1.0.0-draft.1
capabilities: [intent.read, intent.govern, intent.compose, intent.project, intent.impact]
profiles: [osis.core.scalar.v0, osis.ext.spatial.v0, osis.ext.statemachine.v1, osis.ext.linear.v1]
bindings: [osis.json.v0]
```

Additional experimental components: `tools/osis_exchange.py` implements the exchange envelope, conservative freshness and one local JSON detector; the collaborative example runs a separate JavaScript projection consumer. Neither is a complete `intent.reconcile` implementation. No live MCP, A2A or agent runtime integration, no independent evaluator. See [INTEROPERABILITY-REPORT](INTEROPERABILITY-REPORT.md).

## 2. Prototype work that informed OSIS

OSIS was informed by the editor's prototype work on agent-driven engineering. That prototype is not part of this release, and nothing in this release depends on it. A description of which parts of it implement OSIS will be published separately, once each status has been confirmed.

## 3. Reporting a new implementation

Open an "Implementation report" issue with:

- the conformance declaration;
- which fixtures pass;
- any fixture you believe is wrong, and why.

Disagreements with fixtures are the most useful reports the specification receives (GOVERNANCE.md §3).
