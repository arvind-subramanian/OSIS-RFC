# System Intent: Engineering Continuity Across Humans and AI Agents

## Why engineering understanding should accumulate rather than be repeatedly reconstructed

*Position paper for the Open System Intent Specification (OSIS), release 1.0.0-draft.1. For engineering leaders, architects and senior engineers, in software and beyond. About twenty minutes.*

> **In brief**
>
> - AI agents rebuild their understanding of a system at the start of almost every task, from code, documents, prompts and earlier conversations. Some of that is good engineering practice. But much of what one session learns, and much of what the organisation has decided, is not available to the next session in any reliable form.
> - **System Intent** is the persistent engineering representation of what a system is intended to achieve, how its parts are expected to cooperate, what commitments govern its design, and how those commitments may evolve.
> - OSIS proposes shared semantics for that representation and six operations around it: capture, compose, project, engineer, reconcile and evolve. Together they let understanding accumulate across agents, tools and revisions.
> - Governance is a consequence of this, not its purpose. Because commitments have owners and scope, agents can propose changes safely, conflicts appear before code exists, and review can follow what a change actually affects.
> - The same abstraction appears to work outside software. One unchanged core has been applied to a cloud firewall, a flood-risk platform, a robotic assembly line, a composition of all three, and a payment system held back as a test. The editor wrote all five cases, so this is evidence of plausibility, not of generality. Domain meaning comes from vocabularies, and domain reasoning from independently developed evaluators.
> - OSIS is a draft with working tooling: a schema, a reference engine with three pluggable evaluators, a command-line tool, 104 conformance fixtures, scripted handoffs and a four-domain demo. A pre-publication review found nineteen cases in which a pre-release engine reported success it had not earned. Each is fixed and pinned by a fixture. OSIS is not yet proven, and it includes an evaluation protocol designed so that it can fail.

---

## 1. The reconstruction problem

Engineers have always reconstructed understanding during onboarding, cross-team integration, design review, incident investigation and maintenance. Code, ADRs, specifications and tests carry some of that understanding; experience, conversations and organizational decisions carry the rest. AI agents increase the frequency and concurrency of this longstanding problem.

When an engineer gives a coding agent a task, the agent begins by building a picture of the system. It searches the repository, reads configuration and documentation, inspects tests and perhaps earlier conversations. That is appropriate: implementation knowledge changes constantly, and an agent that does not look will make mistakes.

Three things are less satisfactory.

- **Reconstruction is incomplete.** Code shows what is true now. It does not say which properties are deliberate and which are accidents, or who decided.
- **Reconstruction is inconsistent.** Two agents, or the same agent on two days, can read the same repository and reach different conclusions about what may be changed.
- **What a session learns usually leaves with it.** An agent discovers that a candidate model needs more memory than the platform provides, or that a resolver it wanted to reuse would create a forbidden dependency. That discovery lives in a transcript. The next agent, on the next task, has to discover it again, or does not.

As agents increase the rate at which changes can be proposed, the effort needed to understand their system-level consequences does not necessarily fall at the same rate. The gap is felt in review queues, in integration surprises between teams, and in handoffs between agents that start from nothing.

## 2. What reconstruction cannot recover

Two ordinary examples show the limits.

**Evolving a live AI agent.** A support agent already issues refunds up to $100 without a person. Support product wants it to refund up to $500 on its own and to move to a newer model. An agent working on the change finds a $100 limit in the refund client and a gateway quota of 60,000 tokens per minute, while the new model's provider says it needs 90,000. Is $100 a default, or a control finance owns? Is 60,000 a setting, or capacity the platform team has committed across tenants? Each reading fits the repository, and each permits a different solution.

**A firewall feature.** A cloud firewall's data plane must keep enforcing its last policy for 24 hours if it loses contact with management. An agent adding user-based rules reuses a management-side identity resolver at runtime. The code is clean, and the tests pass with management healthy. Enforcement now depends on management availability.

The same pattern appears in every engineering discipline that is starting to work with agents:

| Domain | A locally reasonable change | What it silently breaks |
| --- | --- | --- |
| Geospatial | An agent swaps in a newer, four-times-finer terrain model | Its heights use a different vertical datum, its extent uses a different coordinate system, its "accuracy" is really resolution, and the simulation that validated the flood model was run on the old terrain |
| Manufacturing | An agent adds a high-speed mode to a robot cell to raise throughput | A gate opening now leads to a deceleration state rather than straight to a safe stop, and the inspection station downstream receives parts faster than it was designed for |
| Payments | A retry path is added for resilience | A duplicate acknowledgement can now capture a payment twice |
| Across domains | A vision model is moved to the cloud for speed | The OT network's security zone forbids that traffic, so the production line's time budget depends on something the security team has ruled out |

In each case the agent's discovery was accurate. What it could not recover was:

1. which properties are commitments rather than accidents;
2. who may change them;
3. what other components rely on, and under which assumptions;
4. which evidence supports which claim, under which configuration.

Two further problems sharpen this outside software. **Domain meaning does not travel**: "latency" means one thing to a network engineer and another to a payments team, and "accuracy" means different things to a surveyor and a vendor. **Independently engineered parts rarely state their assumptions**: a dataset, a machine or a clearing house comes with specifications, not with the conditions under which its guarantees hold. And in every domain, **evidence goes stale** when the system or its environment changes: a recalibrated camera, a new terrain survey, a new library version.

Better retrieval helps when this knowledge exists somewhere. It cannot recover a decision that was never recorded, or authority that was never stated. Even when the knowledge exists in an ADR or a design review, it usually has no owner, no scope and no machine-checkable form, so different agents interpret it differently.

### Persistent knowledge, not only working context

This is not an argument against context. It is a distinction between two kinds of it. **Working context** is assembled for a task and discarded afterwards. **Persistent engineering knowledge** is owned, versioned and governed, and outlives any task. System Intent is the second kind, and it is also a source of the first: OSIS derives a task-scoped projection from it, so each agent starts from what the organisation has established rather than from a blank page.

### Three things this proposal must earn

A standards reviewer must see a reason to exchange intent between independently developed tools, not a new transport or agent runtime. A system architect must see a way to retain current tools and ownership without copying their artefacts. A framework builder must see a small adapter contract rather than a requirement to adopt an entire engineering platform. [ARCHITECTURAL-POSITIONING](ARCHITECTURAL-POSITIONING.md), [ADOPTION-GUIDE](ADOPTION-GUIDE.md) and [FRAMEWORK-INTEGRATION](FRAMEWORK-INTEGRATION.md) make these tests explicit.

The same commitment can be authored by an architect, consumed by an agent, contradicted by a test and reviewed by an infrastructure team. A human's expert judgement is not automatically authoritative; an agent's generated observation is not automatically a requirement. The common representation preserves provenance, standing, scope and applicability. OSIS does not encode all individual understanding, replace engineering judgment, or make every discovery persistent.

## 3. What System Intent contains

| Engineering question | Represented as |
| --- | --- |
| What are we trying to build? | Objectives and capabilities |
| What must the system preserve? | Requirements, constraints and invariants |
| How should its parts cooperate? | Dependencies, interfaces and contracts (assumptions and guarantees) |
| Why were choices made? | Decisions with rationale |
| What remains uncertain? | Assumptions, pending proposals and open obligations |
| What matters but is not decided yet? | Concerns with an elaboration status, and open questions |
| What do our terms mean? | Vocabularies of properties, and explicit mappings that state what they lose |
| How will we know? | Verification obligations and scoped evidence |
| How can it change? | ChangeSets, waivers, amendments and authority |

The distinctions between **accepted intent**, **candidate design**, **discovered knowledge** and **evidence** are kept throughout. Not everything an agent learns becomes governing intent. OSIS supports the *process* by which knowledge becomes intent: it is observed, recorded as a finding or a candidate commitment, reviewed, and accepted by someone with authority.

### One core, domain-specific reasoning

Engineering domains do not share a notion of correctness. A firewall is correct if traffic is handled according to policy. A flood model is correct if it stays within declared applicability and uncertainty. A robot cell is correct if it makes only permissible transitions. A ledger is correct if postings balance and no payment takes effect twice. No single evaluator can establish all of these, and OSIS does not try.

The core standardizes what is common to all of them:

- what is committed, by whom, and for what scope;
- how parts depend on each other's guarantees;
- what an agent is given for a task;
- how results are reported, with unknown itemised.

Domain meaning lives in **vocabularies**. Domain reasoning lives in **evaluators** that plug into the core through a small contract (OSIS-0006): a spatial evaluator, a state-machine evaluator, a budget evaluator, and later whatever a discipline needs. An evaluator that is missing does not make the system look correct. Its obligations stay unresolved, and everything else is still evaluated. The evaluators are not tied to a domain either: the state-machine evaluator that finds the robot interlock violation also finds the double-capture path in the payment system.

## 4. Greenfield and brownfield

**Before a system exists**, there is no code to reconstruct. An architect sets objectives and a few firm commitments. Several agents explore packet-inspection architectures, instance configurations, policy distribution and memory budgets. Each produces assumptions, candidate contracts and findings. OSIS gives that work somewhere to accumulate:

- candidate statements are recorded as *pending*;
- **candidate evaluations** compose them hypothetically, with every result that relies on unaccepted content marked as such;
- findings persist and can be referenced;
- what the architect accepts becomes the baseline the next round of exploration starts from.

**As a system evolves**, the same representation works in the other direction. Agents discover the implementation, the commitments they must preserve are projected to them, their changes are evaluated against accepted contracts, their discoveries are reconciled, and changes to commitments go to the people who own them.

The same model serves both. Continuity across the lifecycle is the point.

## 5. The engineering loop

| Operation | What it does | Status in 1.0 Draft |
| --- | --- | --- |
| **Capture** | Record objectives, commitments, decisions and dependencies with owner, scope and standing | OSIS-0001; schema (OSIS-0200) |
| **Compose** | Connect independently owned intent through interfaces and evaluate whether the commitments fit | OSIS-0002; reference engine |
| **Project** | Derive the governing intent, dependencies, open findings and current evaluation relevant to one task, and say whether anything was omitted | OSIS-0003 (Proposed); reference engine |
| **Engineer** | Agents and people design, investigate, implement, simulate and verify | Outside OSIS: any agent or tool |
| **Reconcile** | Persist discoveries and classify divergence between intent, implementation, environment and evidence | OSIS-0004 (Draft subset for local configuration; the rest Proposed); findings are carried across sessions by projection |
| **Evolve** | Authorize changes to commitments and establish the next baseline | OSIS-0001 governance invariants; acceptance, delegation and waiver checks in the engine; OSIS-0005 (Proposed outline) |

Each operation is useful on its own. Together they close the loop: what one activity learns becomes part of what the next activity starts from.

## 6. Six principles

**P1. Knowledge becomes intent through acceptance.** A commitment has a type, a force (mandatory, preferred or informational), a scope and an owner. It governs only when an authority with jurisdiction accepts it, and that authority is resolved from an independent trust registry, never from the module's own content. Acceptance is a record *about* content, so the same revision can be accepted for one product line and pending for another. Agents may draft and propose. They may also accept, but only within authority independently delegated to them, and never their own unreviewed changes where separation of duties applies.

**P2. Intent narrows; it never widens.** Interpreting OSIS content may restrict what an agent does; it can never grant permissions. A malicious or careless statement in imported intent cannot expand an agent's reach. Each commitment states whether it is *advisory* (communicated), *checked* (detected after the fact) or *enforced* (prevented by a mechanism outside the agent's control), so nobody mistakes a prompt for a guarantee.

**P3. Ask three questions, not one.**
- *Does it fit?* Do the declared commitments entail what is required?
- *Does it work?* Does evidence show the implementation behaves as declared, in this configuration?
- *May we ship?* Has an accountable owner decided?

Each obligation also declares its **evaluation route**:
- *contract*, if it is established by declared commitments;
- *evidence*, if it is established by measurement, as model accuracy is;
- *review*, if it needs a qualified decision, as a privacy constraint does.

An accuracy target met by applicable evidence is satisfied. It is not left "unknown" because no contract could prove it.

**P4. Unknown is an answer, and it is always itemised.** Evaluations distinguish established, conditional, conflicting, not established, unresolved and not applicable. An agent's judgement is recorded as advisory and never establishes an obligation by itself. An accountable attestation can, when the evaluation policy admits it. The engineering status of a system is CONFLICT, OPEN, CONDITIONAL or SATISFIED, and an OPEN status always comes with the list of what is open and why.

**P5. Compose by contract, not by merge.** Components publish what they guarantee and what they assume. An assumption must be discharged by something that guarantees it, or it is lifted visibly to the next level. For larger systems a parent allocates budgets and obligations to slots, with reserves, so teams can change internals within an envelope without renegotiating the architecture. This applies established assume-guarantee reasoning to components owned by different teams and changed by agents.

**P6. The change is the unit of work.** Changes to commitments are ChangeSets against an identified baseline. Temporary exceptions are waivers with expiry; permanent changes are amendments with impact assessment. An impact analysis reports what a change does to interfaces and obligations, and which owners must see it.

## 7. The loop, running

The release includes the support-agent example as a small repository you can run (`example/support-refunds/demo.sh`). Every output below comes from the reference engine.

| Step | Result |
| --- | --- |
| Compose the $500 limit and model Y with the current refund API and gateway quota | **Two CONFLICTs** before any code is written. The $500 requirement contradicts finance's $100 limit. Model Y's quota assumption contradicts the gateway commitment, so its latency guarantee cannot be relied on. The refund evaluation exists but was run on model X, so it is out of scope. |
| Project for agent A | A task view: governing commitments, the dependencies on model Y and on finance's refund API with their terms, the non-goal, the current evaluation. Completeness: complete. Permissions: none. |
| Agent A finishes | It records finding F-001 and drafts a ChangeSet to raise the quota. |
| Govern the ChangeSet | Rejected when the engineer the agent acts for accepts it. Rejected when support product, which has no authority over the gateway, accepts it. Accepted when the platform lead does. |
| Impact of llm-gateway 3.0.0 → 3.1.0 and support-agent 2.0.0 → 2.1.0 | Changing an exact quota is *breaking* for its consumers, even upwards. It is routed to platform and to the owner of the consuming binding. Finance did not amend its limit, so support product keeps $100 and routes larger refunds to a person; that amendment is routed to support product. |
| Compose again | Contracts **COMPATIBLE**. Refund accuracy **SUPPORTED** by an evaluation on model Y. AI disclosure **awaiting review**. Engineering status **OPEN**, with one named item. |
| Project for agent B (a different agent, a new session) | Agent B receives F-001 with its history and the current evaluation. It never sees agent A's transcript. |

No language model is called. The demo shows what OSIS gives an agent and what it keeps afterwards, independently of which agent is used.

## 8. Why a standard, and not just good practice

A team can get much of the value of persistent intent with disciplined YAML, ADRs, policy engines and CI rules, and it should. That is **the value of persistent engineering intent**, and it benefits a single team.

**The value of standardising it** is different. It appears when independently built tools have to cooperate:

- an architecture agent establishes the commitments for a subsystem;
- an implementation agent, from another vendor, builds against them;
- an integration tool in a third organisation evaluates compatibility with its own system.

Without shared semantics, each hop is a custom transformation or a probabilistic reinterpretation, and meaning, scope and authority leak away at every step. With shared semantics, a commitment can travel with its identity, owner, scope, assumptions and evidence intact. That is the case for OSIS as a standard: an ecosystem, not a better wiki.

## 9. What engineering organisations get

- **Continuity across agents and sessions.** Findings, decisions and open obligations persist and are projected to the next task. Fewer rediscoveries; fewer contradictory interpretations.
- **Conflicts found before implementation.** Mismatches between independently owned commitments, such as a token-quota requirement against a gateway commitment, or a dependency against an availability policy, show up when the design is proposed.
- **Review that follows impact.** When an evaluator has checked that a change preserves the interfaces and allocations it touches, *and* the applicable implementation checks pass, lightweight review is defensible. Unchanged intent alone is not enough, because a code-only change can still break a commitment. Changes whose impact is unknown never qualify.
- **Honest status.** Every report separates fit, evidence and decision, and names what remains open.
- **Shared meaning across disciplines.** When the security, infrastructure and production teams each own part of a chain, the report shows how a decision in one reaches a budget in another, in each team's own terms.

## 10. Adopting it

OSIS is organised as capabilities that can be adopted independently. An implementation declares exactly what it supports:

```yaml
implementation: example-tool
specification: 1.0.0-draft.1
capabilities: [intent.read, intent.compose, intent.project]
profiles: [osis.core.scalar.v0, osis.ext.statemachine.v1]
bindings: [osis.json.v0]
```

A coding-agent adapter may need only projection. A platform team may start with composition. The informative adoption levels (L0 record, L1 govern, L2 compose, L3 decompose, L4 extended profiles) remain a useful ladder for planning.

A practical start takes days:

1. Choose one system that agents already change.
2. Write the 20–40 commitments its owners would least like to see broken. Let agents draft candidates from code, ADRs and incident reviews; accept them yourselves.
3. Give agents projections instead of asking them to reconstruct.
4. Compile the two or three most important commitments into CI gates.
5. Keep findings, and measure what changes.

Teams outside software follow the same path, adding a vocabulary of the properties their teams argue about and an evaluator only where computation pays. [ONBOARDING.md](ONBOARDING.md) gives three adoption modes: record, structure and compute.

## 11. Will it rot?

It will if it is treated as documentation. The defences:

- **It is small:** commitments, not descriptions.
- **It is owned:** changes go through owners.
- **It is exercised:** commitments take part in evaluations and gates, so stale ones tend to fail visibly.
- **It is reconciled:** OSIS-0004 outlines drift detection that proposes changes and never applies them.

Agents are good at noticing divergence and drafting fixes. Owners decide.

## 12. How we will know

The evaluation protocol tests OSIS against well-maintained conventional practice that receives the same information. It also isolates the effect of selecting context for a task from the effect of structuring it, and compares structured findings against a strong conventional handoff, not just against raw transcripts. It measures reconstruction directly, through these measures:

- redundant discovery;
- commitment recovery;
- correct interpretation of authority;
- cross-session consistency;
- knowledge carried over between sessions;
- use of stale knowledge.

It also counts the outcomes leaders care about:

- commitments violated;
- conflicts found before implementation;
- total engineering cost.

A longitudinal arm runs several tasks on one system, each in a fresh session, which is the setting where continuity should matter most. If information-equivalent baselines do as well, OSIS is not worth its cost.

## 13. What OSIS is not

- **Not a modelling language.** It records commitments and references existing artefacts; it complements SysML v2 where that is used.
- **Not an agent framework or protocol.** It can be offered through MCP, A2A, an SDK or a CI job.
- **Not an authorization system.** It informs execution policy; it never grants permission.
- **Not a proof of correctness.** It evaluates declared commitments and keeps evidence separate.
- **Not a replacement for ADRs, specifications, tests or review.** It gives them owners, scope and consequences.
- **Not a universal ontology, simulator or solver.** Domain semantics and reasoning are extensions, developed independently.
- **Not a certification.** An interlock check on a declared state machine is not a functional-safety assessment, and a payments check is not a compliance audit.
- **Not a product.**

## 14. Status and invitation

**What exists in 1.0 Draft:**

- Specifications:
  - OSIS-0001 (foundations) and OSIS-0002 (composition), Draft core;
  - OSIS-0003 (projection), Proposed, and OSIS-0200 (JSON binding);
  - OSIS-0004 (reconciliation), a Draft subset with an extended outline, and OSIS-0005 (governed evolution), a Proposed outline;
  - OSIS-0006 (domain extensions), a small Experimental contract;
  - OSIS-0010 (OSIS on Git);
  - case studies in four domains (OSIS-0900 to 0903) and a held-out assessment (0904).
- Tooling:
  - a JSON Schema that every input must satisfy;
  - a reference engine for compose, project and impact, with spatial, state-machine and linear-budget evaluators;
  - a command-line tool;
  - 104 conformance fixtures, including adversarial and malformed inputs and 27 soundness counterexamples;
  - a runnable two-agent example and a four-domain demo;
  - a CI workflow.
- A review guide with a short reading path and pointed questions for each kind of reviewer (REVIEW-GUIDE.md).

**What does not yet exist:**

- an implementation independent of the editor;
- a domain community's own vocabulary or evaluator;
- a complete OSIS-0005;
- a capacity profile, so shared allocations are reported but not checked;
- proofs for the advanced profiles;
- any empirical result.

**What we ask:**

- Try capture and projection on a system you own.
- Argue with a fixture.
- Tell us where the authority model does not match how your organisation decides.
- Run the evaluation, or tell us why it is the wrong experiment.

System understanding should accumulate as a system is engineered, rather than repeatedly disappearing into individual agent sessions, prompts and implementation artefacts. OSIS proposes the shared abstraction through which that understanding can be represented, composed, projected, evaluated and evolved.
