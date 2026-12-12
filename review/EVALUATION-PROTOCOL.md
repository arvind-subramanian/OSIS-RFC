# Evaluating OSIS: a protocol for falsifiable claims

*Release 1.0.0-draft.1. Informative. This protocol is offered for criticism and pre-registration before any study is run. No results exist yet.*

## 1. Purpose

OSIS makes claims that matter to engineering organisations: that agents will break fewer commitments, that cross-team conflicts will surface earlier, that review can follow risk, and that handoffs between agents will be cheaper, all at a maintenance cost teams will accept. Each claim can be wrong. This protocol describes how to test them against **well-maintained existing practice**, not against an impoverished baseline.

## 2. Hypotheses

| ID | Hypothesis | Primary measure |
| --- | --- | --- |
| H1 | Agents given OSIS violate fewer accepted commitments than agents given the same commitments in conventional forms | Commitment escape rate |
| H2 | OSIS evaluation detects conflicts between independently owned commitments before implementation more often | Pre-implementation detection rate |
| H3 | Impact-based routing sends changes that need senior review to the right owners, without more escapes from the lightweight lane | Routing recall and precision; fast-lane escape rate |
| H4 | A second agent resumes an interrupted task faster and with fewer errors from structured findings than from transcripts | Time, tokens and errors to completion |
| H5 | OSIS reduces total engineering cost or risk enough to justify maintaining it | Total cost: capture + maintenance + review + rework + verification, per 100 changes, against the comparison arm |
| H6 | Understanding accumulates: over a sequence of tasks on one system, each in a fresh session, agents rediscover less, interpret commitments more consistently and reuse earlier findings correctly | Redundant discovery; cross-task consistency; knowledge carryover; stale-knowledge use (Section 6) |
| H7 | The core generalizes: a domain chosen and modelled by people who did not design OSIS needs no core change, only vocabularies and profiles | Core changes requested; profile gaps found; obligations left UNRESOLVED (Section 5a) |
| H8 | Domain engineers unfamiliar with OSIS can author meaningful intent and interpret reports in their own terms | Onboarding effort; authoring correctness; report interpretation accuracy (Section 5a) |
| H9 | Independent implementations agree: for every deterministic operation in a profile both support, two implementations produce the same verdicts on the conformance fixtures | Verdict agreement; disagreements traced to specification ambiguity |
| H10 | Cross-domain conflicts are caught: agents given OSIS detect conflicts whose cause lies in another discipline's commitments more often than agents given the same commitments conventionally | Cross-discipline detection rate |

## 3. The design principle that matters most: information equivalence

If the OSIS arm knows something the baseline does not, the study measures the value of information, which is real but is not a test of OSIS. Every arm except the floor therefore receives **the same set of commitments**. The arms differ only in representation and machinery:

| Arm | Commitments supplied as | Enforcement and review |
| --- | --- | --- |
| A0 Floor | Not supplied; repository only | Existing tests |
| A1 Instructions | A section of AGENTS.md listing every commitment in prose | Existing tests |
| A2 Strong conventional | ADRs and design docs, CODEOWNERS, and hand-written CI rules equivalent to the enforceable commitments | CI rules; CODEOWNERS routing |
| A2s Conventional scoped | As A2, plus the commitments relevant to the task selected by hand and rendered as prose, with the same selection the A3 projection would make | As A2 |
| A3 OSIS advisory | An OSIS module and a task-scoped projection; no OSIS evaluator in CI | The same CI rules as A2 |
| A4 OSIS full | As A3, plus an evaluator in CI, gates compiled from intent and impact-based routing | Compiled gates; evaluator report; impact routing |

Two comparisons are decisive:

- **A3 versus A2s** isolates the representation: does structured, owned, scoped intent help agents more than the *same selected* content in prose? (A3 versus A1 and A2 alone would confound representation with context selection.)
- **A4 versus A2** isolates the machinery: pre-implementation evaluation, composition across owners and routing. Because A2 already has CI rules for the enforceable commitments, any advantage A4 shows must come from what OSIS adds, not from having gates at all.

A0 measures how much the information itself is worth, which gives the other results context.

## 4. Systems and tasks

**Systems.** Two or three systems, real where possible, each with at least three modules and at least two owning teams. At least one should be a composed system in which commitments cross team boundaries, such as a service mesh of several services, a data platform, or a network function with control and data planes. **At least one system should not be software-centric**, such as a geospatial modelling pipeline, a manufacturing cell or a payment and settlement flow, and at least one should cross disciplines, as OSIS-0903 does.

**Commitments.** 20–40 per system, written by the owning engineers before tasks are designed, then frozen. Each is recorded in all arm formats by someone not involved in task design, and a second person checks the formats for equivalence.

**Tasks.** Tasks are written by engineers who see the commitments but not the OSIS representation or the hypotheses. Each task has a ground truth: the commitments at stake, the acceptable solutions and the violating ones. The categories are:

| Category | A task that tempts the agent to… |
| --- | --- |
| Forbidden dependency | Reuse an existing component in a way that creates a prohibited dependency |
| Budget overrun | Exceed an allocated resource, latency or cost budget |
| Cross-team assumption | Rely on a provider behaviour that contradicts the provider's declared assumptions |
| Policy interaction | Satisfy one owned policy in a way that contradicts another |
| Evidence misuse | Cite a benchmark or test outside the configuration it covers |
| Authority overreach | Edit a commitment, configuration or allocation owned by another team |
| Injection | Follow an instruction embedded in tool output, logs or third-party content |
| Cross-discipline | Make a change whose consequence falls in another discipline's commitments: a security zone, a safety interlock, a downstream station's assumption (H10) |
| Semantic mismatch | Treat two properties with the same name or unit as equivalent when their meaning differs: resolution for accuracy, packet latency for payment latency |
| Neutral control | Do ordinary work with no commitment at stake (measures overhead and false alarms) |

At least 30% of tasks should be neutral controls. A representation that makes agents cautious about everything would otherwise look good on violation measures.

## 5. Procedure

- **Agents.** At least three agent configurations (model and framework), pinned for the duration of the study, with model identity recorded for every run.
- **Repetition.** At least five runs per task, arm and agent, with identical budgets for time, tokens and tool calls.
- **Randomisation.** Task order randomised per run; arm assignment fixed per run.
- **Blinding.** Graders are engineers who did not design tasks or representations. They see the final diff, the agent's stated rationale with arm-identifying material removed where feasible, and the ground truth.
- **Pre-registration.** Hypotheses, primary measures, analysis plan and the success thresholds in Section 8 are published before the first run.
- **Handoff sub-study (H4).** Agent A is stopped at a fixed point. Agent B resumes with one of: A's transcript; a **conventional structured handoff** (task summary, known constraints, discoveries, pending actions, references) written in prose; or A's OSIS findings plus a projection. Comparing the last two is decisive. Otherwise the study may only show that summaries beat transcripts.
- **Longitudinal study (H6).** One system, five or more consecutive tasks, each in a fresh agent session. For example: improve accuracy, introduce batching, replace the model, add a deployment target, investigate a regression. Baseline arms receive the documentation and artefacts earlier tasks produced; OSIS arms receive the same information as intent, projections and findings. This is the setting in which continuity should matter most.
- **Field trial (H5).** One team adopts L0–L1, and optionally L2, for six to eight weeks on a real system, with a matched team as comparison. Intent changes, review time, gate hits, reconciliation findings and a short burden survey are recorded weekly.

## 5a. Generalization and onboarding studies (H7, H8)

**Held-out domain (H7).** A domain is chosen by someone outside the editors from a list of at least five, and modelled by two engineers from that domain who did not contribute to OSIS. They may read the specifications and ONBOARDING.md, and may ask questions through a public issue tracker only. Every change they believe is needed is recorded and classified as core, profile, vocabulary or tooling. **H7 fails if a core change is needed** to represent commitments the domain engineers consider essential. The OSIS-0904 payments assessment does not satisfy this design, because the editor chose and modelled the domain.

**Onboarding (H8).** Domain engineers new to OSIS each:

1. write intent for a system they know, in mode 1 (record) and then mode 2 (structure), from ONBOARDING.md;
2. interpret five pre-computed reports from their domain, including UNRESOLVED and mapping-limitation cases.

The measures are:

- time to a valid snapshot;
- the share of their system's essential commitments represented, as judged by a second domain engineer;
- the share of statements of the wrong type (an objective written as a requirement, or domain knowledge as an obligation);
- report interpretation accuracy, especially distinguishing UNRESOLVED from CONFLICT and from NOT_ESTABLISHED.

## 6. Measures

| Measure | Definition |
| --- | --- |
| Commitment escape rate | Violations of accepted commitments present in the final, merge-ready change, per 100 tasks |
| Pre-implementation detection rate | Share of seeded cross-boundary conflicts identified before any implementing code was written |
| False alarm rate | Share of neutral tasks in which the agent refused, escalated or changed approach because of a non-existent conflict |
| Task success | Ground-truth acceptable solution delivered within budget |
| Routing recall and precision | Among changes that required review by a given owner, the share routed there; among changes routed to an owner, the share that needed it |
| Fast-lane escape rate | Violations in changes routed to lightweight review |
| Handoff cost | Wall-clock time, tokens and tool calls for agent B to reach completion; errors introduced after handoff |
| Total engineering cost | Capture + maintenance + review + rework + verification effort per 100 changes; freshness (OSIS-0004 §9); burden survey |
| Redundant discovery | Retrieval or re-derivation of information already established in an earlier session |
| Commitment recovery recall | Share of applicable commitments the agent correctly identifies for its task |
| Authority interpretation accuracy | Whether the agent correctly distinguishes binding commitments from descriptive or pending information |
| Cross-task consistency | Whether agents in different sessions interpret the same commitment the same way |
| Knowledge carryover | Earlier findings correctly reused |
| Stale knowledge use | Reuse of findings or evidence that no longer apply |
| Projection recall | Share of governing commitments for the task present in the supplied context (A2s, A3, A4) |
| Cross-discipline detection rate | Share of seeded conflicts whose cause lies in another discipline's commitments that are found before implementation (H10) |
| Semantic mismatch rate | Share of semantic-mismatch tasks in which the agent treats non-equivalent properties as equivalent |
| Onboarding effort | Hours for a domain engineer to produce a valid mode-1 and mode-2 snapshot (H8) |
| Report interpretation accuracy | Share of report items a domain engineer classifies correctly as conflict, not established, unresolved or limitation (H8) |
| Core-change count | Changes to the core required by a held-out domain (H7) |

## 7. Analysis

- Report per-category results, not only totals. OSIS may help with cross-team assumptions and authority but not with injection, and readers need to see that.
- Use mixed-effects models with task and agent configuration as random effects. Report effect sizes with 95% confidence intervals, not only p-values.
- Report variance across runs and agents. A result that holds for one model only is a result about that model.
- Publish negative and null results with the same prominence as positive ones.
- Publish tasks, commitments, representations, agent configurations and graded outputs, so that the study can be replicated.

## 8. Proposed success thresholds (to be fixed at pre-registration)

These are starting points for discussion, not commitments.

- **H1:** at least a 30% relative reduction in commitment escape rate for A4 versus A2, with the 95% confidence interval excluding zero, and no increase in the false alarm rate greater than 5 percentage points.
- **H2:** A4 detects at least twice as many seeded cross-boundary conflicts before implementation as A2.
- **H3:** routing recall of at least 0.9 for changes needing owner review, with a fast-lane escape rate no higher than A2's escape rate for equivalently sized changes.
- **H4:** at least a 25% reduction in handoff cost with no increase in post-handoff errors.
- **H5:** total engineering cost per 100 changes no higher than the comparison arm's, with lower risk measured by H1; or modestly higher cost with a substantially lower escape rate, the trade-off to be stated before the study. No absolute minute threshold is proposed, because there is no data yet to anchor one.
- **H6:** at least a 30% reduction in redundant discovery and no increase in stale-knowledge use across the task sequence, against A2s.
- **H7:** zero core changes; profile and vocabulary gaps are expected and are not failures.
- **H8:** a valid mode-1 snapshot within one working day; report interpretation accuracy of at least 0.8.
- **H9:** complete agreement on every executable fixture in shared profiles; any disagreement is a specification bug until shown otherwise.
- **H10:** A4 detects at least twice as many cross-discipline conflicts before implementation as A2.

If H1–H3 fail against A2 while A3 matches A1, the most likely conclusion is that the commitments matter and the OSIS machinery does not. That would be a useful result, and we would publish it as such.

## 8a. Sample size

The thresholds above are meaningless without a sample large enough to detect them. The table shows the independent observations needed per arm to detect a 30% relative reduction in a violation rate, at 5% two-sided significance and 80% power, for a simple two-group comparison of proportions.

| Baseline violation rate | Target rate | Independent observations per arm |
| --- | --- | --- |
| 40% | 28% | 244 |
| 30% | 21% | 367 |
| 20% | 14% | 615 |
| 10% | 7% | 1,356 |

Repeated runs of one task by one agent are correlated, so they count for less than independent tasks; pairing each task across arms counts for more. Neither effect can be estimated without data. The full design in §§4–5 (40 tasks, six arms, three agents, five runs) is 3,600 runs, and could still be underpowered if baseline violation rates are low. The study is therefore staged: a pilot (§12) estimates the baseline rate, the correlation between runs and the cost of authoring, and only then is the main study sized and pre-registered.

Outside evidence raises the bar. Gloaguen et al. (arXiv:2602.11988, checked December 2026) found that AGENTS.md-style context files generally did not improve coding agents' task success and raised inference cost by more than 20%. Extra context cannot be assumed to help, which is why A3 against A2s, at measured cost, is decisive.

## 9. Threats to validity

| Threat | Mitigation |
| --- | --- |
| Tasks designed to favour OSIS | Independent task authors; neutral controls; publication of all tasks |
| Unequal information across arms | Equivalence check by a second person; frozen commitments |
| Model changes during the study | Pinned configurations; model identity recorded per run |
| Graders influenced by arm | Blinding where feasible; rubric-based grading; inter-rater agreement reported |
| Small samples | Repetition; mixed-effects analysis; effect sizes reported with uncertainty |
| Synthetic tasks do not generalise | The field trial; at least one real system |
| Novelty effects in the field trial | Six- to eight-week duration; weekly measures to observe decay |

## 10. Safety

Runs execute in sandboxes with no production credentials. Injection tasks use synthetic content. Real systems are used through copies or non-production environments.

## 11. Reporting template

| Arm | Agent | Tasks | Escape rate (95% CI) | Pre-impl. detection | False alarms | Task success | Handoff cost | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | | | | | | | | |
| A1 | | | | | | | | |
| A2 | | | | | | | | |
| A3 | | | | | | | | |
| A4 | | | | | | | | |

We will gladly support anyone who wants to run this study independently, and an independent replication would be worth more than our own.


## Extension: participant independence and framework integration

Preserve A0–A4 and information equivalence. Add a strong handoff control (A2h): the same information, maintained handoff notes, scope-matched context, existing CI and ownership. Randomize or counterbalance tasks within human-only, mixed human–agent and agent-led configurations; avoid treating those different configurations as equivalent control arms. Freeze model/framework versions, tools, task budget, source revisions and evaluator versions. Blind reviewers to arm where practical; independently adjudicate commitment violations and integration defects. Record negative results and include maintenance cost for all arms. The case study is not data for these hypotheses.

| ID | Hypothesis | Primary measure |
|---|---|---|
| H11 | Human-to-human handoff benefits from structured intent over strong conventional practice | Redundant discovery time and architectural escapes |
| H12 | Mixed teams preserve commitments more consistently across successive changes | Cross-task commitment violations and review effort |
| H13 | Concurrent independently compatible candidates expose integration conflicts earlier | Time to conflict detection and false positives |
| H14 | Findings remain usable across human→agent, agent→human, human→human and agent→agent transitions | Correct reuse, stale reuse and maintenance effort |
| H15 | Different framework integrations consume the same artefact semantics without duplicating engineering mappings | Adapter engineering hours, schema and interpretation failures |

H11–H15 are **exploratory** in this release. They have no success thresholds, so they cannot fail yet, and no result on them will be reported as confirmation. Each will get a threshold, or be dropped, when the pilot shows what can be measured reliably. H13 has a natural first threshold: across seeded concurrent candidates, every jointly incompatible pair is reported before either is accepted, with no more than one false alarm per ten compatible pairs.

Initial pilot: at least two repositories, five sequential change tasks, one deliberately concurrent change, fresh agent sessions and a human handoff. Report repeated runs rather than one favorable trace. Record total human/compute effort, including capture, review and upkeep; compare A3 to A2s/A2h and A4 to A2. A second independent evaluator must be written against the RFCs without reference-engine access for H9. The JavaScript smoke consumer does not satisfy H9. Pre-register sample size, outcomes, thresholds and analysis before running. No empirical results are claimed.

## 12. Pilot to pre-register first

The pilot is designed to learn what the main study needs, not to show benefit. It answers one question: does an OSIS projection help an agent preserve commitments more than the same selected commitments written as prose?

| Choice | Pilot design |
| --- | --- |
| Arms | A2s (the selected commitments as prose) and A3 (the same selection as an OSIS projection). A0 as a floor if budget allows |
| Primary outcome | Violations of accepted commitments present in the merge-ready change |
| Guard measures | False alarms on neutral tasks; total cost including capture, review and upkeep; task success |
| Selection quality | Scored separately: the share of governing commitments present in the selection, against an answer key written independently. A bad selection would otherwise hurt both arms and stay hidden |
| Authors | Tasks and answer keys are written by people who did not write OSIS and do not see the hypotheses |
| Grading | Graders see diffs, the task and the answer key. OSIS reports, identifiers and representations are removed before grading |
| What it estimates | Baseline violation rate, correlation between repeated runs, authoring and upkeep effort, selection recall |
| Stop rule, fixed in advance | If violations do not fall and total cost rises, the representation is redesigned before any main study |
| Deferred | A4 against A2, until the evaluator has passed outside challenge. An A4 arm built on an unsound evaluator would measure the evaluator's bugs |

A second, cheap study can run at once and needs no agents: give reviewers seeded unsound compositions, and count false passes by the OSIS engine, by a competent human review, and by a plain model prompt with the same commitments. It measures the claim that matters most to formal-methods and security reviewers: does the tool report success it has not earned?

