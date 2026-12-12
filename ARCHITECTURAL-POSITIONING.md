# OSIS: scope, standards boundary and open questions

**Informative — Request for technical review.**

## Problem before standard

Teams and agents repeatedly assemble engineering understanding from fragmented sources. Some reconstruction is essential: implementation changes. But knowing a service currently avoids an external dependency is not knowing whether that is a deliberate availability commitment. OSIS proposes portable, scoped and versioned engineering commitments, and mechanisms for exchanging findings and evaluating changes against them. Persistent notes and a strong harness may solve the problem for one organization. A common specification is justified only if independent tools can exchange these semantics with less bespoke integration work.

## Boundary relative to existing mechanisms

| Mechanism | Its contribution | Proposed OSIS complement / non-goal |
|---|---|---|
| [MCP](https://modelcontextprotocol.io/) | Access to resources and tools | Exchange intent artefacts via existing transport; no new tool protocol |
| [A2A](https://a2a-protocol.org/) | Task and artefact exchange | Supply governing commitments and findings as artefacts; no orchestration |
| [AGENTS.md](https://agents.md/) | Repository instructions | Render a projection as guidance without authority transfer; preserve omissions |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) and other runtimes | Execution, state, memory, checkpoints | Independent intent identity and applicability; no replacement runtime |
| [Harness engineering](https://openai.com/index/harness-engineering/) | Repository knowledge, feedback and validation | Portable commitments, cross-owner composition, persistent findings; reuse harness checks |
| Spec-driven development | Specifications guiding implementations | Intent can persist and evolve across different workflows; no code-generation requirement |
| ADRs, Git, OpenAPI, IaC, tests | Existing sources and review/verification machinery | Reference them; distinguish facts, decisions, dependencies and governing commitments |
| [SysML v2](https://www.omg.org/sysml/SysML-2.htm), contract-based design | Machine-operable system models; requirements with assumed and required constraints; compositional reasoning | Reference model elements rather than copy them; reuse evaluators; no claim of mathematical novelty or superiority |
| [AGREE](https://github.com/loonwerks/AGREE) for AADL | Mature assume-guarantee model checking over architecture models | A candidate evaluator behind the OSIS-0006 contract, not a competitor; OSIS adds ownership, acceptance and agent-facing projection |
| [Contract-based agentic systems engineering](https://arxiv.org/abs/2610.33349) (preprint, 2026) | Derives the requirement for an agent-delegated component from the system requirement and its neighbours' contracts, stored as SysML v2 requirements | Closest research neighbour to OSIS composition. OSIS does not compute quotients; such a kernel could produce the residual contracts of OSIS-0002 §14.4 |
| [Open Knowledge Format](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing) (Google Cloud, 2026) | A minimal, portable directory of markdown concepts for agents | A possible carrier for informative knowledge; it has no notion of commitment, authority or composition, which is the part OSIS adds |
| [W3C AI Agent Memory Interoperability Community Group](https://www.w3.org/community/ai-agent-memory-interop) | Aims at portable, verifiable agent memory across vendors | OSIS findings are not agent memory: they are reviewable engineering records with standing and scope. The boundary needs agreeing with this group |

These are architectural relationships, checked against published sources in November and December 2026, not certified bindings or an exhaustive comparative standards analysis. No live integration with these named products has been tested here. OSIS is not a ratified standard.

## Small exchange surface

The first candidate interoperability slice is a projection consumer, finding producer and freshness check with separate composition and impact reports. Standalone intent modules, evidence and proposals reuse input representations. The schema is an experimental minimum: a second implementation must establish semantics, not merely parse JSON. Adoption of this slice does not require an engine that composes hierarchical contracts or implements distributed governance.

## Evidence that should temper expectations

A [2026 study of repository context files](https://arxiv.org/abs/2602.11988) found that AGENTS.md-style files generally did not improve coding agents' task success, and raised inference cost by more than 20%. It did not test OSIS. It does mean that "more structured context helps agents" is not a safe assumption. An OSIS projection has to beat the same content written as prose, at equal or lower cost, which is the comparison EVALUATION-PROTOCOL §3 makes decisive.

## Review questions

Standards reviewers: is the minimum shared semantic surface justified and independently implementable? What already solves it? Would an existing standard/profile be preferable? Architects: which commitments would you maintain, who owns them, and does the benefit exceed maintenance costs? Framework builders: can the adapter be integrated without new execution state, trusted permissions or duplicated memory? See the release evidence report for what was actually run.
