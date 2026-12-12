# Adopting OSIS in an existing engineering team

**Informative.** Keep Git, ADRs, tests, issue trackers, deployment tools and agents. OSIS is optional for every participant; it is not a new project management system.

## Record → Connect → Evaluate

| Step | Author | Engineering outcome |
|---|---|---|
| Record | Component owner records a handful of accepted constraints, decisions and open questions, referencing exact sources | Shared human/agent task context |
| Connect | Two owners declare assumptions, guarantees and explicit bindings | Identify incompatible commitments and affected consumers |
| Evaluate | Integrating owner pins an active snapshot; connect supported checks and evidence to CI | Early scoped findings, no silent unknowns |

Use a local module per owner, an independently maintained trust registry and a composition snapshot that pins revisions. Refer to an existing source when it contains the authoritative commitment; declare the additional governing meaning only when necessary; derive values with provenance and review. For instance, a token quota of 60,000 in a gateway configuration file is an observation. A quota of 60,000 that the platform team has committed to the support tenant is an accepted commitment. Do not convert the first into the second without review. Natural-language intent is valid; the tool will leave unsupported semantics open.

## Run a working first slice

From repository root:

```sh
pip install -r conformance/requirements.txt
python tools/osis.py compose example/support-refunds/snapshots/1-limit-500-model-y.yaml
python tools/osis_exchange.py project example/support-refunds/snapshots/1-limit-500-model-y.yaml example/support-refunds/tasks/agent-a.yaml
python example/collaborative-engineering/demo.py
```

The first command intentionally reports a refund-limit conflict and a token-quota conflict (exit 2). The second prints a portable projection. The third requires Node.js and produces a live local file observation and cross-language handoff. It does not call an LLM. `example/support-refunds/intent` contains real input-binding examples; reuse its structure rather than a new metamodel. `tools/osis.py` resolves local includes for trusted local authoring only; do not use it as a service for arbitrary uploaded manifests.

## Ownership and review

At a PR, assess the candidate against the current integration baseline, retain evidence and unresolved items, and request approval from the appropriate owner. If another team's change lands, rebuild the candidate using the latest accepted revisions, re-evaluate and obtain a new disposition if affected. This is a workflow, not an automated merge guarantee. A reviewed candidate is not itself accepted intent. The supplied trust registry is a logical policy input, not an authenticated identity provider. Do not use the prototype as a deployment gate without independent validation and suitable fail-closed policies. CLI exit 0 means evaluated without a conflict, not ready to ship; inspect open obligations, assurance and blocking questions.

Measure the time spent authoring, updating and reviewing intent as well as avoided rework. Stop adding statements that do not help a real task or integration. Assess against existing strong documentation and CI, not an artificially weak baseline.
