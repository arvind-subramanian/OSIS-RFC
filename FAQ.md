# OSIS: frequently asked questions

*Companion to OVERVIEW.md, release 1.0.0-draft.1. These are the questions experienced engineers ask first, answered as directly as we can, including where the answer is "we don't know yet".*

---

### 1. Isn't this just AGENTS.md plus ADRs plus CI rules?

Partly, and a disciplined team can approximate much of OSIS that way. The honest comparison uses scenarios from the two worked examples:

| Scenario | Instructions and ADRs | CI rules and tests | CODEOWNERS and branch protection | What OSIS adds |
| --- | --- | --- | --- | --- |
| Agent adds a runtime call from the firewall's enforcement path into management (OSIS-0900 C3) | Only if someone wrote it down and the agent heeds it; advisory | Caught if someone wrote a dependency rule | Usually missed: the new call lives in code the agent's own team owns | The rule is traced to an owned commitment with rationale. It is detected on the proposed design before code, and the gate is generated from the commitment rather than maintained separately. |
| Policy compiler accepts 50,000 rules; its slot requires 100,000 (F-6) | Rarely recorded | Found at scale testing, if tested | Not applicable | A cross-team contract mismatch found by composition, before either team ships |
| Telemetry retention contradicts the privacy policy for decrypted flows (F-9) | Possibly, in two separate documents | No | No | Both obligations explicit, with their authorities; a potential conflict flagged; resolution recorded as an owned decision |
| Agent raises its own refund limit to $500; finance's refund API allows $100 (walkthrough) | If documented | Fails in production, or not at all if the API silently caps | Helps if the agent edits the payments repository | Conflict before code, routed to the owner of each side; neither side's change can be approved by the requester |
| New model needs 90,000 tokens per minute; the gateway commits 60,000 (walkthrough) | If documented | Fails under load | Helps if the agent edits the gateway configuration | Conflict before code; the quota change is a ChangeSet that the requester cannot approve |
| Benchmark measured without TLS inspection quoted for the TLS configuration | No | No | No | Evidence carries the configuration it applies to; out-of-scope evidence is not reused |
| Two agents acting for the same engineer write and approve a change | No | No | Partly: the pusher cannot approve, but a second agent account may | Approval is checked against the accountable root of each delegation chain |
| A temporary exception outlives its purpose | No | No | No | Waivers carry expiry; evaluation after expiry restores the obligation |

The pattern is consistent. Existing tools catch a violation when someone has already written a rule for it, usually late. OSIS aims to be the owned source those rules come from, to catch cross-boundary conflicts before implementation, and to give approval and evidence precise meaning when agents are involved. Whether that is worth the cost is an empirical question (question 17).

### 2. Isn't this UML or model-driven engineering again?

No, and the difference is deliberate. Model-driven engineering asked teams to model the system and generate code from the model; the model had to be complete to be useful, and it drifted. OSIS asks for the commitments, typically tens per system, not hundreds of diagrams. It never generates code. It works with partial, mostly natural-language intent and says UNKNOWN where it cannot decide. It references existing ADRs, specifications and tests instead of replacing them. Formal predicates are optional and incremental.

### 3. How is this different from Spec Kit, Kiro or IntentSpec?

Those are feature-scoped. Spec Kit structures work as spec, plan, tasks and implementation. Kiro organises requirements, design and tasks for a feature. IntentSpec, the closest neighbour, defines one intent file per feature with outcomes, constraints, scope, typed evidence and a status lifecycle.

OSIS is system-scoped. It holds commitments that outlive any feature and constrain all later ones: allocations, availability and isolation properties, security and privacy policy, and contracts between independently owned components. It adds what feature specifications do not attempt:

- authority domains;
- acceptance recorded outside the content;
- composition across modules and owners;
- governed change.

The two layers should connect: a feature plan should be checked against the System Intent it must preserve. A mapping to IntentSpec is an open item.

### 4. Who writes it, and what does it cost?

The owning team writes it, starting with the 20–40 commitments it would least like an agent to break. Agents can do most of the drafting by proposing candidate commitments from code, ADRs, incident reviews and configuration, marked as inferred. Humans accept, edit or reject them. This puts human time where it belongs, in deciding what is binding, not in typing.

The ongoing cost is reviewing changes to commitments, which should be rare compared with code changes, and fixing drift that reconciliation reports. We do not yet have measured costs. The evaluation protocol defines how to measure them.

### 5. Won't it rot like documentation?

It will if it is treated as documentation. The defences:

- **It is small.**
- **It is owned.**
- **It is exercised:** commitments participate in evaluations and gates, so a stale one tends to fail visibly.
- **It is reconciled:** OSIS-0004 specifies drift detection that proposes changes but never applies them.

OVERVIEW §9 discusses this, and freshness is one of the proposed metrics.

### 6. If many results are UNKNOWN or OPEN, what is the point?

Each obligation is judged on its declared route: contract, evidence or review. An accuracy target met by applicable evidence is therefore satisfied, not left unknown because no contract could prove it. What remains open is genuinely open, and the value is in the breakdown. A report that says "reply time, refund limit and token quota fit; refund accuracy is supported by evidence on this model; AI disclosure needs a qualified review, owned by support product" is far more useful than a green check that silently covers all five. CONFLICT findings, the cases where commitments demonstrably cannot all hold, are found before code is written. And UNKNOWN items shrink as commitments are formalised, evidence accumulates and qualified reviews are recorded. "Unknown burn-down" is a reasonable thing to track.

### 7. Why can't an LLM reviewer establish that a requirement is met? Isn't that too strict?

Agent assessments are recorded and useful for triage. They cannot establish an obligation, for three reasons:

- They are correlated with each other and often with the agent that wrote the change, so agreement between them is weak evidence.
- They can be steered by the content they review, which is exactly the content an adversary or a careless author controls.
- When something goes wrong, there must be an accountable party.

A natural-language obligation *can* be established by an attestation from a human or external authority, if the evaluation policy names that authority, and the report states that it relied on one. A test sign-off or a risk acceptance is recorded on its own axis and does not change the semantic result. If agent assessment proves reliable under measurement, the evaluation policy is the place to admit it, explicitly and auditably.

### 8. Do I need formal methods?

No. Natural-language commitments are valid intent when accepted, and most of the governance value, levels L0 and L1, needs no evaluator at all. Level L2 uses a deliberately small profile of comparisons such as `latency <= 300 ms` or `memory >= 6 GiB`, with exact units, which a few hundred lines of code can evaluate. Richer reasoning about budgets, percentiles, timing and dependency isolation is optional and Experimental. Formal models such as TLA+ can be referenced as evidence; OSIS does not re-implement them.

### 9. Will agents actually follow it?

Not reliably, and OSIS does not assume they will. What an agent reads is advisory context. The commitments that must hold are compiled into gates outside the agent's control: a dependency rule, a library allow-list, an exporter schema check. Each commitment declares whether it is advisory, checked or enforced, so consumers know which is which. Better context should reduce how often gates fire. The gates are what make the guarantee.

### 10. Won't this slow teams down?

It adds review to changes of commitments, which is where review belongs. Its intended effect on everything else is the opposite. If an evaluator has verified that a change preserves the interfaces and allocations it touches, and the implementation checks compiled from the relevant commitments pass, the change can go through lightweight review, or automated acceptance with an audit trail where policy allows. Unchanged intent alone is not enough: a code-only change can still break a commitment. Senior reviewers can then concentrate on changes that actually touch cross-team commitments. Whether this nets out positive is one of the things the evaluation measures.

### 11. How does it relate to SysML v2?

OMG approved SysML v2, KerML 1.0 and the Systems Modeling API and Services 1.0 in July 2025. A SysML v2 requirement already has assumed and required constraints, so the contract idea is not new; nor is compositional assume-guarantee checking, which tools such as AGREE have done for AADL models for years. Where an organisation uses SysML v2, OSIS statements can reference model elements and requirements through that API rather than copy them. OSIS adds authority and governed change, partial formalisation, separate evidence and review routes, and the agent-facing rules about trust, projection and advisory assessment. It does not attempt to be a modelling language, and a mature model checker could sit behind the OSIS-0006 evaluator contract. ARCHITECTURAL-POSITIONING.md lists the nearest neighbours, including a 2026 preprint on contract-based delegation to agents.

### 12. How does authority work across organisations, such as a cloud provider or a vendor?

They are represented as environment modules. Their published statements, such as quotas, SLAs and feed metadata, are claims admitted at the trust level their source warrants. A provider cannot impose a mandatory obligation on your system: a statement about a subject outside its issuer's authority domain is treated as a request (fixture T30). You can constrain *your binding* to a provider, for example by refusing to integrate without a stated guarantee, without claiming authority over the provider's internals. Trust anchors and cross-organisation identity are deferred to binding specifications.

### 13. Can intent itself be attacked?

Yes, and the specification treats it as engineering data that can be malicious, stale or wrong. The main defences:

- Text cannot widen permissions (prompt injection through intent).
- Authority is resolved against a trust anchor, not read from content.
- Observations from tools, logs and third parties carry trust labels and are never treated as instructions.
- An agent cannot approve its own changes, even through a second agent for the same person, and a delegation permits only what it names. (A pre-release engine let an agent that co-authored a change accept it under an unrelated delegation; fixture S11 pins the fix.)
- Projections must declare any mandatory commitments they omit.
- Evaluators must not leak withheld values through diagnostics or repeated queries.

OSIS-0001 §12 lists the threats and the controls.

### 14. Is OSIS a standard, a product, or a framework?

It is a draft open specification with a reference checker whose purpose is to make the semantics testable. It is not a product, and it does not require any particular tool. The specification text is licensed under CC BY 4.0 and the code and fixtures under Apache 2.0 (GOVERNANCE.md). GOVERNANCE.md also proposes a lifecycle that requires two independent implementations before any part is called stable, and a contribution process; those are still proposals.

### 15. Why "System Intent"? Isn't "intent" overloaded?

It is. "Intent-based networking" means declarative network configuration, and "user intent" means a request. Here, System Intent means the governed commitments of an engineered system: what it must achieve and preserve, what its parts promise each other, and who may change those things. We kept the term because "requirements" is too narrow (it omits assumptions, guarantees, decisions and authority) and "architecture" is too broad. Better suggestions are welcome.

The acronym is shared with the Open Scripture Information Standard, an XML format for Bible texts that dates from the early 2000s. The two are unrelated. When precision matters, write "Open System Intent Specification".

### 16. What is the smallest useful thing I can do this week?

1. Choose one system that agents already change.
2. Write down the commitments the owning team would be most upset to see broken, with owner, force and scope for each. Let an agent draft candidates; accept them yourselves.
3. Turn the two most important ones into CI gates, and note in the intent which gate enforces each.
4. Put the file where agents read context, and route changes to it through the owners.
5. After a month, count how many agent changes hit those gates, how many conflicts were found before code, and how much the file changed.

That is L0 and the beginning of L1, on infrastructure you already have (OSIS-0010).

### 17. What would make you abandon OSIS?

A well-run comparison in which information-equivalent baselines perform as well. Information-equivalent means the same commitments, expressed as AGENTS.md, ADRs and CI rules, given to the same agents on the same tasks. If OSIS shows no reduction in commitment escapes, no earlier detection of cross-boundary conflicts, and no improvement in review routing, at an acceptable maintenance cost, then the structure is not earning its keep. The protocol is designed so that this outcome is possible.

### 18. Is there an implementation?

The release includes a reference engine (compose, project and impact, gated by the OSIS-0200 schema, with the scalar profile and three Experimental extension evaluators), a command-line tool, 104 conformance fixtures including adversarial and malformed inputs, a runnable two-agent example and a four-domain demo. OSIS was informed by the editor's prototype work on agent-driven engineering; IMPLEMENTATIONS.md lists what this release implements. An implementation independent of the editor is the next milestone, and the most valuable contribution a reviewer can make.

### 19. Why does this need to be a standard rather than good practice?

Much of the value of persistent intent is available to a single team with disciplined files, ADRs and CI rules. The case for a *standard* is interoperability. An architecture agent, an implementation agent from another vendor and an integration tool in a third organisation can only hand intent to each other without loss if they agree on what a commitment, its scope, its assumptions and its authority mean. Without that, each hop is a custom transformation or a probabilistic reinterpretation. OVERVIEW §8 makes this argument in full.

### 20. Is OSIS only for software?

No, though that is where agents are most active today. This release applies the same core, unchanged, to a flood-risk platform (OSIS-0901), a robotic assembly line (0902), a composition across manufacturing, OT security, infrastructure and computer vision (0903), and a payments system held back as a test (0904). A module can be a dataset, a machine, a model, an environment or an organisation. An interface is a set of commitments, not an API, and a dependency is a need, not a call. What changes between domains is the vocabulary of properties and the evaluators that reason about them (OSIS-0006).

### 21. Then do you need an ontology of everything?

No, and OSIS deliberately does not provide one. Each module qualifies its properties with a vocabulary its community owns. Two properties are the same only if their qualified names are equal, or if someone has written a mapping that says what it loses. The flood case study (G02) shows why: a newer terrain model offers 0.5 m "resolution" where the platform requires vertical accuracy, and OSIS refuses to treat the two as the same thing.

### 22. Can an evaluator be trusted because it returned a well-formed answer?

No. An evaluator is code installed by the runtime operator and admitted by the snapshot's own governance (OSIS-0006 EXT-06, EXT-07). Every finding records its identity and version. Intent can never supply or install an evaluator. For safety-, security- or finance-relevant uses, qualifying the tool remains the organisation's responsibility, and an OSIS result is never a certification.

### 23. Doesn't research show that extra context files make agents worse?

One careful 2026 study found that AGENTS.md-style context files generally did not improve coding agents' task success and raised cost by more than 20% (Gloaguen et al., arXiv:2602.11988). We take that seriously. It is why the evaluation protocol's decisive comparison is an OSIS projection against the *same selected commitments written as prose*, with cost measured, rather than OSIS against nothing. If structure does not beat prose at equal cost, the protocol will say so, and we will publish it.

### 24. Was this reviewed before you published it?

Yes, partly. An AI-assisted pre-publication review wrote nineteen adversarial inputs against a pre-release engine. All nineteen produced a result the specification should not have allowed. The most serious were evidence judged in the wrong direction for upper limits, an agent accepting a change it had co-authored, a waiver applied outside its scope, and impact analysis routing a weakened requirement as "unchanged". All nineteen are fixed and each is pinned by a fixture (S01–S27, A03, A21; conformance/README.md). That review was not independent human review, and it does not replace it. REVIEW-GUIDE.md says what we most want reviewers to try to break next.

