# Open System Intent Specification (OSIS)

**Release 1.0.0-draft.1 (1.0 Draft): Request for Comments**

> System understanding should accumulate as a system is engineered, instead of repeatedly disappearing into individual human or agent sessions, handoffs, prompts and implementation artefacts.
>
> OSIS is an open draft specification for **System Intent**: the persistent engineering representation of what a system is intended to achieve, how its parts are expected to cooperate, what commitments govern its design, and how those commitments may evolve. It is designed so that people, agents and independently built tools can share that understanding without losing its meaning, scope or authority, whether the system is a firewall, a flood model, a production line or a payment flow.

## Reviewing this release

OSIS 1.0 Draft is published for external technical review. **[REVIEW-GUIDE](review/REVIEW-GUIDE.md)** gives each kind of reviewer a thirty-minute path, the risk we think you are right to worry about, what this release can actually show you, and the questions where your answer matters most. It also lists the weaknesses we already know about.

| You are | What you may get | The question we most want you to press |
| --- | --- | --- |
| Formal methods researcher | Contracts a machine can check, with explicit unknowns | Does ESTABLISHED ever mean less than it says? |
| Security or safety reviewer | A trail of who accepted, waived and relied on what | Can an agent widen its own authority, or hide a relaxed rule? |
| Independent implementer | A small core with executable fixtures | Can verdicts be reproduced from the text alone? |
| AI evaluation expert | A falsifiable engineering hypothesis | Could the planned study detect an effect, and attribute it? |
| Senior software architect | Commitments that survive team and agent handoffs | Does it save more than it costs to keep true? |
| Systems engineering expert | Composable commitments across disciplines | What does it add to SysML v2 and contract tools? |
| Agent framework builder | Persistent, scoped task context and findings | Is the adapter cheap, and is a wrong status ever confident? |
| Agent standards leader | Engineering knowledge that crosses vendors | Is it premature, and is the scope too wide? |
| Domain engineer outside software | Your commitments respected by other disciplines | Can you write and read it without the author's help? |

**Where to send findings:** [Editor: add the issue tracker URL and a contact address before publishing]. The best finding is a fixture that fails ([CONTRIBUTING](CONTRIBUTING.md)). Security-relevant findings go to [SECURITY](SECURITY.md) first.

**Reviewed before publication.** An adversarial review of a pre-release engine found nineteen inputs on which it reported success, or stayed silent, where the specification did not allow it. Examples: evidence judged the wrong way round for upper limits, and an agent accepting a change it had co-authored. All nineteen are fixed, and each is pinned by a fixture ([conformance/README](conformance/README.md)). [INTEROPERABILITY-REPORT](review/INTEROPERABILITY-REPORT.md) records what was run and what is still missing.

## See it work in two minutes

```bash
pip install -r conformance/requirements.txt
python tools/osis.py compose example/first-steps/snapshot.yaml   # the smallest example: three teams, one conflict
bash example/support-refunds/demo.sh         # one change to a live AI agent, two agents, end to end
bash example/cross-domain/demo.sh            # one core, four engineering domains
python example/collaborative-engineering/demo.py  # Node.js required: real file finding, portable handoff
```

**The two-agent loop** (an AI support agent that issues refunds):

| Step | What happens |
| --- | --- |
| 1 | Support product wants its live agent to refund up to $500 on its own and to move to model Y. Finance's refund API allows $100, and model Y needs 90,000 gateway tokens per minute against an accepted 60,000. The result is **CONFLICT, before any code is written**. |
| 2 | Agent A gets a task projection: the governing commitments, its dependencies and their assumptions, and the current evaluation. It is complete and grants no permissions. |
| 3 | Agent A records a finding and drafts a quota change. The change is rejected when the engineer it acts for approves it, and when support product does. The platform lead receives `reviewed_candidate` for the exact candidate digest; publication is separate. |
| 4 | An impact report routes the quota change to platform and the model's owners, and support product's decision to keep the $100 limit to support product. |
| 5 | Re-evaluated, the contracts fit, refund accuracy is supported by an evaluation on model Y, and AI disclosure awaits review. |
| 6 | Agent B, in a new session, starts from agent A's finding, not from its transcript. |

**The same core in four domains** (cross-domain demo):

| Domain | A locally reasonable change | What OSIS reports |
| --- | --- | --- |
| Geospatial ([OSIS-0901](specification/OSIS-0901.md)) | Swap in a four-times-finer terrain model | Datum CONFLICT; coverage UNRESOLVED because the coordinate systems differ and nothing reprojects silently; "resolution" refused as accuracy; the validating simulation no longer applies |
| Manufacturing ([OSIS-0902](specification/OSIS-0902.md)) | Add a high-speed robot mode | A state-machine counterexample to the gate interlock; the downstream station's arrival assumption contradicted; the line budget not established, with the cause named |
| Cross-domain ([OSIS-0903](specification/OSIS-0903.md)) | Move inspection to the cloud, then to the edge | Cloud: the OT security zone forbids it. Edge: secure and resourced, but even its fastest declared latency breaks the line budget. |
| Payments, held out ([OSIS-0904](specification/OSIS-0904.md)) | A retry path for resilience | A reachable double capture; ledger conservation UNRESOLVED because no evaluator for it exists, which is recorded as a gap rather than hidden |

## Start here

| You are | Read | Time |
| --- | --- | --- |
| An engineering leader | [OVERVIEW](guides/OVERVIEW.md); executive summary of [OSIS-0900](specification/OSIS-0900.md) | 25 minutes |
| A reviewer | [REVIEW-GUIDE](review/REVIEW-GUIDE.md), then the path for your row | 30 minutes |
| A sceptic | [FAQ](guides/FAQ.md) questions 1, 7, 17, 19, 23 and 24; [EVALUATION-PROTOCOL](review/EVALUATION-PROTOCOL.md); [OSIS-0904](specification/OSIS-0904.md) §1 | 25 minutes |
| A domain engineer outside software | [ONBOARDING](guides/ONBOARDING.md); the case study nearest your field; [OSIS-0006](specification/OSIS-0006.md) | 1 hour |
| An architect or senior engineer | OVERVIEW; the demos; [OSIS-0001](specification/OSIS-0001.md) §§1–6; [OSIS-0002](specification/OSIS-0002.md) §§2–8, 11, 17; [OSIS-0003](specification/OSIS-0003.md) | 2–3 hours |
| An implementer | [OSIS-0200](specification/OSIS-0200.md) and the schema; [OSIS-0006](specification/OSIS-0006.md) and `extensions/`; [conformance/](conformance/README.md); OSIS-0001–0003 | |

## What is in this release

| Document | Question it answers | Status |
| --- | --- | --- |
| [REVIEW-GUIDE](review/REVIEW-GUIDE.md) | What should I, as a reviewer, read and try to break? | Informative |
| [OVERVIEW](guides/OVERVIEW.md) | Why should engineering understanding persist across agents, and what does that take? | Position paper |
| [FAQ](guides/FAQ.md) | The hard questions | Informative |
| [OSIS-0001](specification/OSIS-0001.md) | What is System Intent, and which invariants keep it trustworthy when agents read and write it? | Draft core |
| [OSIS-0002](specification/OSIS-0002.md) | How do independently owned components compose, and how are results reported? | Draft core; L3 Proposed; L4 Experimental |
| [OSIS-0003](specification/OSIS-0003.md) | What does an agent receive for a task, and how do we know nothing governing was left out? | Draft |
| [OSIS-0004](specification/OSIS-0004.md) | How does intent stay true as code, equipment, data and evidence change? | Draft subset; lifecycle proposed |
| [OSIS-0005](specification/OSIS-0005.md) | How do independently proposed changes become accepted revisions? | Proposed outline |
| [OSIS-0006](specification/OSIS-0006.md) | How do domain meaning and domain reasoning plug in without changing the core or gaining authority? | Draft; Experimental |
| [OSIS-0010](specification/OSIS-0010.md) | How does this run on Git, CODEOWNERS and CI? | Informative |
| [OSIS-0200](specification/OSIS-0200.md) | What exactly do tools exchange? | Draft; [schema](schema/osis-core-v0.schema.json) |
| [OSIS-0900](specification/OSIS-0900.md) | Does it hold up on a multi-plane, multi-team product? | Case study: cloud security |
| [OSIS-0901](specification/OSIS-0901.md), [0902](specification/OSIS-0902.md), [0903](specification/OSIS-0903.md) | Does it hold up outside software, and across disciplines? | Case studies, executable |
| [OSIS-0904](specification/OSIS-0904.md) | What did a held-out domain need? | Assessment |
| [ONBOARDING](guides/ONBOARDING.md) | How does a new discipline start? | Informative |
| [Walkthrough](guides/EXAMPLE-Support-Refunds.md) and [examples](example/) | One change end to end; four domains | Runnable |
| [Evaluation protocol](review/EVALUATION-PROTOCOL.md) | How would we know if this is wrong? | For pre-registration |
| [Implementations](review/IMPLEMENTATIONS.md) | What is implemented, and how to report another implementation | Informative |
| [ARCHITECTURAL-POSITIONING](guides/ARCHITECTURAL-POSITIONING.md) | Where OSIS sits among MCP, A2A, AGENTS.md, SysML v2, contract tools and agent-memory work | Informative |
| [ADOPTION-GUIDE](guides/ADOPTION-GUIDE.md), [FRAMEWORK-INTEGRATION](guides/FRAMEWORK-INTEGRATION.md) | How a team or an agent framework would start | Informative |
| [conformance/](conformance/README.md), [extensions/](extensions/), [tools/](tools/osis.py) | 104 fixtures plus integrity regressions, the reference engine and evaluators, extension manifests and vocabularies, the CLI | Informative |
| [Governance](GOVERNANCE.md), [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), [Changelog](CHANGELOG.md) | Licensing, lifecycle, how to contribute and report, release notes | |

## The engineering loop

**Capture → Compose → Project → Engineer → Reconcile → Evolve.** Each operation is useful alone; together they let what one activity learns become the starting point of the next. OSIS supports systems that do not exist yet, through candidate intent and candidate evaluation, and systems that are evolving, through preservation, reconciliation and governed change.

## Six principles

1. **Knowledge becomes intent through acceptance.** Authority comes from an independent trust registry. Agents act only within authority delegated to them, and an agent's best-practice advice is knowledge, not a requirement.
2. **Intent narrows; it never widens.** Text cannot grant permissions, and neither can an extension.
3. **Three questions, judged on the right route.** Does it fit (contract)? Does it work (evidence)? May we ship (governance)? Each obligation is judged on the route its owner declared.
4. **Unknown is an answer, and it is always itemised.** A missing evaluator leaves its obligations unresolved; it never makes a system look correct.
5. **Compose by contract, not by merge.** One core; domain meaning in vocabularies; domain reasoning in evaluators.
6. **The change is the unit of work.**

## Implementing it

Conformance is declared by capability (`intent.read`, `intent.govern`, `intent.compose`, `intent.project`, `intent.impact`, `intent.reconcile`) and by the profiles supported. A coding-agent adapter may implement only projection. An evaluator for a new domain is a small module that implements the OSIS-0006 contract; the three reference evaluators are 50 to 100 lines each. CI can call `python tools/osis.py compose <snapshot>`, which exits 2 on CONFLICT and 3 on INVALID_INPUT. See `.github/workflows/osis.yml`.

## What this release does not claim

It does not claim:

- an implementation independent of the editor;
- that a domain community has reviewed the vocabularies, which are illustrative;
- an exhaustive report binding (the experimental subset is defined in OSIS-0200 §8);
- that the scalar fragment is proven sound (a pre-publication review found nineteen unsound results, now fixed; others may exist);
- proofs for the L3 and L4 profiles;
- a complete governed evolution implementation (OSIS-0005 is proposed);
- any measured benefit, live agent integration or independent evaluator;
- any safety, security or financial certification.

The case studies are hypothetical and their figures are illustrative. No simulation was run, and the evaluators reason only over declared bounds and declared models. The held-out domain was chosen and modelled by the editor, which makes it a weak test (OSIS-0904 §1). The evaluation protocol exists so that the benefit claims can fail.

## How to help

- Send a fixture that fails: a case where OSIS passes what it should not, or blocks what it should allow.
- Implement the scalar core from the text, without reading the reference engine, and tell us where you had to guess.
- Capture and project one system you own, in any discipline.
- Write a vocabulary or an evaluator for your field, and tell us what the contract lacked.
- Tell us where the authority model does not match how your organisation decides.
- Run the pilot in EVALUATION-PROTOCOL §12, or tell us why it is the wrong experiment.

## Licence and name

Specification text is licensed under [CC BY 4.0](LICENSE-SPEC.txt); code, schemas and fixtures under the [Apache License 2.0](LICENSE). [NOTICE](NOTICE) says which applies where.

OSIS is a project specification in draft status. It is not a ratified industry standard or an IETF RFC. It is unrelated to the Open Scripture Information Standard, which uses the same acronym.
