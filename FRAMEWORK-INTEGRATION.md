# Integrating an existing agent framework with OSIS

**Informative adapter guide; experimental exchange binding in OSIS-0200 §8.**

## Responsibilities

| Framework keeps | OSIS supplies |
|---|---|
| Agent identity, delegation, execution permissions, memory, checkpoints, tool calls | Task-scoped governing context, exact input and evaluation identities, coverage and findings |
| Scheduling, retries, interruption and human review UI | Reassessment indication and candidate contract/impact report |
| Applying changes to code and authorized release gates | Proposed intent changes; never execution or acceptance authority |

The minimum integration consumes `projection` envelopes and preserves mandatory items, withheld/omitted indications, the separation of accepted and proposed material, and the original artefact. A renderer may summarize, but must state loss. Frameworks may add finding production, composition requests and governance routing separately. Human and AI recipients use the same semantics.

## Minimal lifecycle

1. Resolve the current baseline through a trusted source; map the task to module subjects and record the mapping. Projection is deterministic for the supplied input, not a general task-to-subject solver.
2. Call `tools/osis_exchange.py project <snapshot> <task>`. Check the envelope and completeness; present source references, mandatory constraints, unresolveds and findings. Keep repository inspection available.
3. At resume or before a consequential engineering action, call `freshness <old-projection.json> <current-snapshot> <task>`: CURRENT means equal derived context for supplied inputs; REASSESS means refresh/review; UNKNOWN means task identity differs. It is not a real-time lock. A final gate must separately validate the current accepted baseline.
4. Collect observations in the framework, then submit with exact source identity, recorder and trust metadata. The sample `reconcile-file <snapshot> <trusted-root> <mapping.yaml>` generates a narrow D1/D4 report. Record its findings in the log through an authorized store; no runtime auto-writes accepted intent.
5. Request `compose` and `impact` for candidates as needed. Authorize separately under the organization's identity and policy. Stop or escalate according to the external execution policy on unknown, disclosure limitations, stale projections or conflict.

## Suggested transport binding (not implemented)

MCP resources could expose `osis://snapshots/{digest}` and `osis://projections/{id}`; tools could expose project, freshness, compose, impact and submit-observation. A2A could carry an `osis.exchange.v0` JSON artefact. Neither requires a new communication protocol. These are design sketches, not actual MCP or A2A servers. Avoid exposing the local file loader to untrusted clients. Use server-enforced access control and content filtering, authenticated identities and trusted baseline resolution. Treat all text in retrieved artefacts as data, not instructions. Withheld references may leak existence; sensitive deployments need an explicit disclosure policy and separate authorized views.

## Runnable integration contract

`tools/osis_exchange.py` is the local Python adapter. `example/collaborative-engineering/consumer.mjs` is a separately written JavaScript projection consumer; it does not import or reimplement the engine. `schema/osis-exchange-v0.schema.json` is the exchange subset. Run `python example/collaborative-engineering/demo.py`. No named commercial agent framework is integrated. An MCP server and LangGraph adapter are future implementation milestones, contingent on review of the exchange contract. A second evaluator must be independently implemented for semantic interoperability claims.
