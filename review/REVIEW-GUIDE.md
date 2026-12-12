# Reviewing OSIS 1.0 Draft

*Release 1.0.0-draft.1. Informative. If you have been asked to review OSIS, start here.*

**Where to send findings:** [Editor: add the issue tracker URL and a contact address before publishing]. Security-relevant findings go to [SECURITY.md](../SECURITY.md) first.

OSIS is about 78,000 words across 30 documents. Please do not read it all. This guide gives each kind of reviewer a path of about thirty minutes, the risk we think you are right to worry about, what this release can actually show you, and the questions where your answer would change the specification most.

## The claim under test

Engineering commitments can be represented once, with owners, scope, assumptions and evidence, and carried across people, agents and tools. Then a proposed change can be checked against them before it is made, and routed to the people it affects. The claim is that this does measurably better than the same commitments written as prose in AGENTS.md, ADRs and CI rules, at a cost a team will pay.

Nothing in this release shows that claim is true. It shows that the representation can be specified precisely enough to test, in five domains, with a reference engine whose results you can reproduce.

## What we already know is weak

We would rather you hear these from us.

| Weakness | Where it shows |
| --- | --- |
| No implementation independent of the editor. Every executable result comes from one engine written by the same person as the text. | IMPLEMENTATIONS.md |
| No empirical result. The evaluation protocol exists; no study has run. | EVALUATION-PROTOCOL.md |
| A pre-publication review found nineteen inputs on which a pre-release engine reported success, or silence, that the specification did not allow. All nineteen are fixed and pinned by fixtures. That review was AI-assisted and targeted, so other unsound cases may exist. | `conformance/README.md`; INTEROPERABILITY-REPORT.md |
| Contracts are checked only in a restricted scalar fragment. Capacity, temporal and statistical reasoning are sketches. Shared allocations are reported, not checked. | OSIS-0002 §10, Annex A |
| Delegated authority distinguishes only descriptive changes from changes to commitments. | OSIS-0001 §6.8 |
| The five case studies are hypothetical and were all written by the editor, including the held-out one. | OSIS-0904 §1 |
| Identities are strings. There are no authenticated principals or signatures. | OSIS-0001 §12 |
| Licensing is decided; a patent policy is not. | GOVERNANCE.md §1 |

## Find your row

| You are | What OSIS might give you | The risk you are right to worry about | What this release can show you |
| --- | --- | --- | --- |
| [Formal methods researcher](#formal-methods-researchers) | Contracts and obligations a machine can check | Does ESTABLISHED ever mean less than it says? | 27 soundness fixtures, each a counterexample found before publication |
| [Security or safety reviewer](#security-and-safety-reviewers) | A trail of who accepted, waived and relied on what | Can an agent widen its own authority, or hide a relaxed rule? | Separation-of-duties and waiver fixtures |
| [Independent implementer](#independent-implementers) | A small core with executable fixtures | Can verdicts be reproduced from the text alone? | 104 fixtures; JSON Schema |
| [AI evaluation expert](#ai-evaluation-experts) | A falsifiable engineering hypothesis | Could the planned study detect an effect, and attribute it to OSIS? | A protocol and pilot design; no data |
| [Senior software architect](#senior-software-architects) | Commitments that survive team and agent handoffs | Does it save more than it costs to write and keep true? | Demos; no deployment |
| [Systems engineering expert](#systems-engineering-experts) | Composable commitments across disciplines | What does it add to SysML v2 and contract tools you already have? | Four non-software case studies |
| [Agent framework builder](#agent-framework-builders) | Persistent, scoped task context and findings | Is a confident wrong status worse than none, and is the adapter cheap? | A local adapter, exchange envelope and JavaScript consumer |
| [Agent standards leader](#agent-standards-leaders) | Engineering knowledge agents from different vendors can exchange | Is this premature, and is the scope too wide? | A narrow first exchange slice; no multi-vendor exchange |
| [Domain engineer outside software](#domain-engineers-outside-software) | Your commitments respected by people and tools from other disciplines | Can you write and read it without the author's help? | Onboarding guide; illustrative vocabularies |
| [Organisation deciding whether to contribute](#organisations-deciding-whether-to-contribute) | A project you can safely build on | May we use it, and contribute to it? | CC BY 4.0 and Apache 2.0; DCO |

## Formal methods researchers

**What you may get.** A restricted assume-guarantee fragment, with exact arithmetic, no vacuous entailment, explicit unknowns, and a published boundary between what is checked and what is only declared.

**The risk.** Unsound composition, or a report that says more than the reasoning supports. Before publication this risk was real. A pre-release engine judged upper-bound evidence the wrong way round, summed a bound from an unrelated property, built a 99th-percentile budget from two medians, and treated a misspelt forbidden state as unreachable.

**What this release shows.** Each of those cases is now a fixture that the pre-release engine fails. Where the engine cannot tell, it now says UNRESOLVED rather than passing. Two evaluators changed results, so under the specification's own rule (EXT-09) they are new profiles, `osis.ext.linear.v1` and `osis.ext.statemachine.v1`.

**Read (30 minutes).** OSIS-0002 §8 (composition), §10.2 (the scalar profile), §11 (results) and §14.1 (refinement); `conformance/README.md`, "Soundness counterexamples".

**Try to break.** Write a snapshot on which the engine reports ESTABLISHED or SATISFIED and the declared commitments do not support it. A fixture that fails is the most valuable thing you can send.

**Questions.**
1. Is the scalar fragment, as written in §10.2, a sound basis for the claims §11 lets the engine make? What is missing from the text that a proof would need?
2. Should OSIS compute residual contracts (quotients) for delegated components, as recent work on contract-based delegation to agents does, or leave that to evaluators?
3. Which existing tool, such as AGREE or Pacti, should sit behind the OSIS-0006 evaluator contract first?

**What would change our mind.** A counterexample in the scalar fragment that cannot be fixed without abandoning the three-route model of contract, evidence and review.

## Security and safety reviewers

**What you may get.** Authority that comes only from a trust registry, never from content. Separation of duties that treats agents acting for one person as one principal. Waivers that are scoped, expire, and stay visible to agents.

**The risk.** An agent, or content it wrote, gains authority or hides a relaxation. Before publication, an agent that co-authored a change could accept it under a "fix-typos" delegation. A waiver for staging applied in production. A waived policy vanished from the agent's projection, which still called itself complete. Changed content kept its acceptance.

**What this release shows.** Fixtures S11 to S14, A03, A17 and S23 now pin the safe behaviour. A review can reject, not only accept. Acceptance records can bind the exact content reviewed.

**Read (30 minutes).** OSIS-0001 §6.5, §6.7, §6.8, §7 (FND-15, FND-18 to FND-23, FND-29 to FND-31) and §12; OSIS-0003 §5 and §8; SECURITY.md.

**Try to break.** Gain or keep authority you should not have; make a relaxed or withheld commitment disappear from a projection; make changed content count as accepted; learn a withheld value from verdicts.

**Questions.**
1. Is "authors cannot accept, and delegations permit only what they name" the right separation-of-duties rule for mixed human and agent teams?
2. What is the minimum identity and signature binding OSIS needs before any team should rely on it?
3. Which of the threats in OSIS-0001 §12 are missing?

**What would change our mind.** A realistic workflow in which these controls either block legitimate work every time, or can be bypassed by an ordinary agent.

## Independent implementers

**What you may get.** A small, testable core: the JSON binding, a schema, and fixtures that are the ground truth.

**The risk.** The fixtures encode one engine's habits rather than the text, so a second implementation cannot agree without reading the reference code.

**What this release shows.** 104 fixtures, each naming the requirements it covers. Expectation-sensitivity and fuzzing results are in `conformance/README.md`. No second implementation exists, so this risk is untested.

**Read (30 minutes).** OSIS-0200 (the binding, including §4.1 for records outside modules); `schema/osis-core-v0.schema.json`; `conformance/README.md`; then the fixtures for one capability.

**Try.** Implement compose for the scalar profile from the text, without reading `osis_check.py`, and report every fixture you disagree with. Each disagreement is either our bug or an ambiguity in the text.

**Questions.**
1. Which requirement could you not implement without guessing?
2. Which fixture expectation do you think is wrong?
3. Is the report format stable enough to build on?

**What would change our mind.** Two careful implementations that disagree on many fixtures for reasons the text cannot settle.

## AI evaluation experts

**What you may get.** A hypothesis designed to be refutable: structured, owned, scoped intent beats the same selected content as prose, at equal or lower cost.

**The risk.** There is no evidence yet, and the full design may be unable to produce believable evidence. It may be underpowered, its arms may leak information, its graders may see which arm they are grading, or its tasks may favour OSIS. Outside evidence raises the bar: a 2026 study found that repository context files often fail to help coding agents and raise cost by more than 20%.

**What this release shows.** Information-equivalent arms, with A3 against A2s as the decisive comparison. A sample-size table, H11 to H15 marked exploratory, and a pilot that measures what the main study needs before anyone sizes it.

**Read (30 minutes).** EVALUATION-PROTOCOL.md §§2–3, §5, §8, §8a, §9 and §12.

**Questions.**
1. What result from this design would you not believe, and why?
2. Is the pilot the right first experiment, or is there a cheaper one that would kill the idea faster?
3. What should count as a commitment violation, and who should adjudicate it?

**What would change our mind.** A convincing argument that no affordable study could separate the effect of the representation from the effect of choosing better context.

## Senior software architects

**What you may get.** Commitments that keep their owner, scope and reason when an agent or a new team picks up the work. Conflicts between teams found on the proposed design, before code. Review routed by what a change affects.

**The risk.** Specification overhead, duplication with ADRs, design docs, OpenAPI and CI, and intent that goes stale.

**What this release shows.** Runnable demos in which two independently compatible changes conflict when combined, and a weakened requirement or a deleted binding is routed to the people it affects. There is no measured cost and no real deployment.

**Read (30 minutes).** OVERVIEW §§1–5; ADOPTION-GUIDE; run `bash example/support-refunds/demo.sh`; OSIS-0010 (OSIS on Git).

**Try.** Write down the ten commitments your team would least like an agent to break, as an OSIS module. Time it, and tell us which existing document each one duplicates.

**Questions.**
1. Which of those ten would you actually maintain, and who would own them?
2. Where does OSIS duplicate something you already keep, and which copy should win when they disagree?
3. What would make this worth the upkeep in your organisation?

**What would change our mind.** Teams that try it and find that disciplined ADRs and CI rules give the same results for less work.

## Systems engineering experts

**What you may get.** Commitments that compose across disciplines and owners: a security zone, a safety interlock, a flood model's datum and a production line's budget evaluated in one snapshot, with domain reasoning in separate evaluators.

**The risk.** Overlap with SysML v2, whose requirements already have assumed and required constraints, and with mature contract tools such as AGREE.

**What this release shows.** Four non-software case studies, with spatial, state-machine and linear evaluators. There is no worked mapping to a real SysML v2 model yet.

**Read (30 minutes).** OSIS-0901 or OSIS-0902, whichever is nearer your field; OSIS-0006 §§1–5; FAQ 11; ARCHITECTURAL-POSITIONING.md.

**Questions.**
1. What is lost, duplicated or genuinely new if a SysML v2 requirement is referenced from OSIS rather than restated?
2. Is "authority, acceptance and agent-facing projection" a real addition, or something your toolchain already governs?
3. Which domain evaluator would you trust behind OSIS-0006, and on what terms?

**What would change our mind.** A mapping in which every OSIS concept already exists in SysML v2 and its API, with the same governance.

## Agent framework builders

**What you may get.** Task context that persists across sessions and agents: governing commitments, dependencies, findings and their freshness, with no authority conferred by the context itself.

**The risk.** Integration complexity and context upkeep. Worse, a confident but wrong status inside an agent loop, which is worse than no status.

**What this release shows.** A local command-line adapter, a portable exchange envelope, a freshness check, and a JavaScript consumer that reads projections without Python. The soundness fixes mostly turn wrong passes into explicit unknowns, which an agent loop can act on. There is no live MCP, A2A or framework integration.

**Read (30 minutes).** FRAMEWORK-INTEGRATION.md; OSIS-0003 §§4, 5 and 11; run `python example/collaborative-engineering/demo.py`.

**Questions.**
1. Could you build the adapter without new execution state, trusted permissions or a second memory system?
2. How should an agent treat UNRESOLVED and OPEN: stop, ask, or proceed and record?
3. Where should OSIS findings stop and agent memory begin?

**What would change our mind.** An adapter that costs more to keep correct than the context it supplies is worth to the agent.

## Agent standards leaders

**What you may get.** A candidate shared meaning for engineering commitments and findings, so that agents and tools from different vendors can hand them over without loss.

**The risk.** Premature standardisation and excessive scope.

**What this release shows.** A deliberately narrow first slice: a projection consumer, a finding producer and a freshness check (ARCHITECTURAL-POSITIONING.md). There is no multi-vendor exchange, no independent implementation and no evidence of benefit. We are asking for scope advice, not endorsement.

**Read (30 minutes).** ARCHITECTURAL-POSITIONING.md; OSIS-0200 §8; FAQ 14, 17 and 19.

**Questions.**
1. Which exchange between two vendors is blocked today for lack of this, if any?
2. What is the smallest slice worth agreeing on, and where should it live: an existing project such as MCP, A2A or AGENTS.md, or a separate one?
3. What evidence would you need before this belongs in a standards process at all?

**What would change our mind.** A showing that the first slice is already served by existing protocols plus conventions.

## Domain engineers outside software

**What you may get.** Your discipline's commitments, such as a datum, an interlock or a settlement deadline, carried with their meaning when software teams and agents change things around them.

**The risk.** It may be too hard to write and read without the author's help, and the illustrative vocabularies may get your field wrong.

**What this release shows.** An onboarding guide, illustrative vocabularies, and case studies in geospatial modelling, manufacturing and payments. No domain community has reviewed them.

**Read (30 minutes).** ONBOARDING.md; the case study nearest your field; OSIS-0006 §3 (property identity).

**Try.** Write intent for one system you know, then interpret two of the reports in your case study. Tell us where the words meant something else in your field.

**What would change our mind.** Domain engineers who cannot represent their most important commitments without a change to the core.

## Organisations deciding whether to contribute

**What you may get.** A specification and reference code you can use and extend: text under CC BY 4.0, code and fixtures under Apache 2.0, contributions with a DCO sign-off.

**The risk.** An open patent position, a single editor, and no neutral home yet.

**Read.** GOVERNANCE.md, NOTICE, CONTRIBUTING.md.

**Question.** What would your organisation need, and by when, to contribute: a patent commitment, a neutral foundation, a steering group, or something else?

## How to send a finding

The best finding is a fixture: a snapshot and the result you expected, which fails today (CONTRIBUTING.md). Next best is a short note in this form:

```text
Audience:      which row above you are reviewing as
Claim tested:  the requirement or sentence (for example COMP-46, or OSIS-0002 §8.3 paragraph 3)
What I did:    input, command, or reasoning
What happened: the result, or the reading of the text
What I expected, and why
Severity:      wrong pass / wrong block / ambiguity / missing / editorial
```

Disagreements are filed against the fixture or the text they concern. Each is recorded with its resolution (GOVERNANCE.md §4).

## How the review is staged

Reviewers most likely to break the design are invited first, and those who might standardise it last.

| Wave | Who | Starts when |
| --- | --- | --- |
| 1 | Formal methods, security and safety, an independent implementer; and an evaluation expert on the protocol | Now |
| 2 | Architects and domain engineers, on a real system | Wave 1 findings are triaged |
| 3 | Systems engineering experts, on a mapping from a real SysML v2 model | The mapping is written |
| 4 | Agent framework builders, on a thin adapter | Wave 1 findings are closed |
| 5 | Agent standards leaders | An independent implementation and a pilot result exist |

Any reviewer is welcome at any time. The order says whose findings we most need before the next group's time is worth asking for.
