# Walkthrough: let a live support agent issue larger refunds

**Informative companion to OSIS-0001 §10, OSIS-0002 §17 and OSIS-0003 §7. Release 1.0.0-draft.1.**

Everything in this walkthrough runs. The files are in `example/support-refunds/`, written in the OSIS-0200 model, and every report shown is what the reference engine produces. Teams, numbers and principals are hypothetical.

```bash
pip install -r conformance/requirements.txt
bash example/support-refunds/demo.sh
```

## 1. The engineering change

A company already runs an AI support agent that issues refunds up to $100 without a person. Support product wants two changes: let the agent refund up to $500 on its own, and move it to model Y, which reasons better about refund policy. An agent investigating the repository will find prompts, tool definitions, an ADR for autonomous refunds, an evaluation suite, a refund API client and a gateway configuration with a token quota.

The repository cannot tell the agent what the $100 and the quota mean. Either could be a default, a cost setting or a commitment another team has made. Here both are commitments: finance controls owns the refund limit, and platform owns the quota.

## 2. Capture: the commitments that persist

`intent/support-agent-2.0.0.yaml` (abridged):

```yaml
id: urn:ex:support-agent
revision: 2.0.0                     # proposes the $500 limit and model Y
owner: support-product              # a claim; authority comes from trust.yaml
statements:
  - id: autonomous-refunds
    type: requirement               # contract route: established by declared commitments
    scope: {channel: chat}
    predicate: [{property: refund.autonomous_limit_usd, op: gte, value: 500}]
    refs: [docs/adr/0012-autonomous-refunds.md]
  - id: response-time
    type: requirement
    scope: {channel: chat}
    predicate: [{property: reply.latency.p95, op: lte, value: 8, unit: s}]
  - id: refund-accuracy
    type: requirement
    route: evidence                 # decided by applicable evidence, not by a provider's promise
    scope: {eval: refund-eval-v2}
    predicate: [{property: refund.decision_accuracy, op: gte, value: 0.98}]
    verification: {method: refund-eval-v2, statistic: lower_95_confidence_bound, threshold: 0.98}
  - id: ai-disclosure
    type: constraint                # natural language: review route
    scope: module
    text: Customers are told when a refund decision was made by an AI agent, and how to reach a person.
  - id: no-account-changes
    type: non_goal
    scope: module
    text: The agent does not change payment methods, account ownership or order contents.
```

The module says nothing about the code. It records what must be preserved, each item with scope and route, and references the ADR rather than copying it. Authority to accept or change it is not in the file at all. It is in `trust.yaml`, which the organisation supplies independently (FND-23).

## 3. Compose: does it fit?

Three other modules are pinned in the snapshot. Finance's `payments-refunds@4.0.0` guarantees autonomous refunds up to exactly $100. Model Y's published interface guarantees a p95 reply latency of at most 6 s *when* the gateway grants at least 90,000 tokens per minute. Platform's `llm-gateway@3.0.0` commits exactly 60,000.

```text
$ osis compose snapshots/1-limit-500-model-y.yaml
Does it fit?    contract route    scoped INCOMPATIBLE   system INCOMPATIBLE
  CONFLICT         model-y-runtime@1.0.0#reasoning/token-quota    inconsistent_with_required_environment
  CONFLICT         support-agent@2.0.0#autonomous-refunds         inconsistent_commitments
  NOT_ESTABLISHED  support-agent@2.0.0#response-time              assumption_contradicted
Does it work?   evidence route
  NOT_ASSESSED     support-agent@2.0.0#refund-accuracy            evidence_out_of_scope
Needs a decision  review route
  AWAITING_REVIEW  support-agent@2.0.0#ai-disclosure
Engineering status: CONFLICT                                      (exit code 2)
```

Model Y's API might integrate perfectly. Its engineering contract does not fit, and neither does the refund limit, and both are visible before anyone writes code. The refund evaluation result (0.986, 95% CI 0.981–0.990) is real, but it was measured on model X, so it does not apply to this change.

## 4. Project: what agent A is given

```bash
osis project snapshots/1-limit-500-model-y.yaml --task tasks/agent-a.yaml
```

Agent A, in a fresh session, receives:

- the governing statements of `support-agent`, with their authority;
- the non-goal;
- the dependency on model Y, including the 90,000 tokens-per-minute assumption its latency guarantee rests on and who owns it;
- the dependency on finance's refund API and its $100 limit;
- the current evaluation, including both conflicts;
- `completeness: complete`;
- `permissions: none`.

It still inspects the code, as it should. It does not have to work out what is binding, or who owns the quota and the limit.

## 5. Agent A records what it learned

Agent A writes `findings/F-001.yaml`: a structured finding, not a transcript. It records the quota conflict, its source (a provider contract, labelled third-party), the obligations it relates to and three candidate resolutions. It drafts ChangeSet CS-17 to raise the support tenant's quota. In the example the finding is pre-written; in practice the agent writes it.

## 6. Govern: who may accept the change?

```text
$ osis compose snapshots/2-quota-change.yaml
May we ship?    governance
  CS-17            rejected: same_root_principal    # accepted by eng-s, for whom the drafting agent acts
  CS-18            rejected: no_authority           # support product: owns the consumer, not the gateway
  CS-19            reviewed_candidate               # platform-lead: authority over the gateway, independent of the author
```

## 7. Impact: what does the change affect?

```text
$ osis impact snapshots/1-limit-500-model-y.yaml snapshots/3-after-quota-and-limit.yaml
  llm-gateway  3.0.0 -> 3.1.0
    interface: breaking  support-tenant/token-quota=breaking
    consumer affected: model-y-runtime@1.0.0#reasoning/token-quota
  support-agent  2.0.0 -> 2.1.0
    obligations: {'amended': ['autonomous-refunds']}
  Engineering status: CONFLICT -> OPEN
  Review routing:
    - llm-gateway: interface breaking; review by platform, platform-lead and the owners of 1 consuming binding(s)
    - support-agent: obligation changed without a checked relation (autonomous-refunds); review by support-product
```

Raising an *exact* quota is a breaking interface change. Any consumer that relied on exactly 60,000, for capacity planning across tenants for example, is affected, so the change is routed to its owners as well.

The refund limit was resolved differently. Composition did not decide who should give way. Finance did not amend its $100 policy, so support product accepted revision 2.1.0, which keeps $100 and routes larger refunds to a person. A finance amendment would have been an equally valid resolution, owned by finance. The note at the end of every impact report matters: unchanged intent does not establish unchanged implementation conformance.

## 8. Compose again

```text
$ osis compose snapshots/3-after-quota-and-limit.yaml
Does it fit?    contract route    scoped COMPATIBLE   system COMPATIBLE
Does it work?   evidence route
  SUPPORTED        support-agent@2.1.0#refund-accuracy
Needs a decision  review route
  AWAITING_REVIEW  support-agent@2.1.0#ai-disclosure
Engineering status: OPEN
  open: support-agent@2.1.0#ai-disclosure
```

Each obligation is judged on its own route. Reply time, quota and refund limit fit by contract. Accuracy is supported by the evaluation re-run on model Y (lower bound 0.982 ≥ 0.98). One item remains: AI disclosure needs a qualified review. An agent's opinion would be recorded as advisory and change nothing (fixture T33). An attestation by an authority the evaluation policy admits would close it (fixture T40).

## 9. Project for agent B: the handoff

```bash
osis project snapshots/3-after-quota-and-limit.yaml --task tasks/agent-b.yaml
```

Agent B is a different agent in a new session, asked to prepare the model Y rollout. Its projection contains F-001 with its full history (now resolved), the commitments that still govern, and the current evaluation. It never sees agent A's transcript and does not need to re-derive the quota conflict.

## 10. What this shows, and what it does not

It shows the full loop on a small system:

- **Capture:** commitments written down with owner, scope and route.
- **Compose:** conflicts between independently owned commitments found before implementation, with evidence applied only where it fits.
- **Project:** a task-scoped view with explicit completeness and no permissions.
- **Reconcile:** a finding that outlives the session that produced it.
- **Evolve:** a change accepted by the right authority, and only by it.
- **Hand off:** a second agent that starts from what the first one learned.

It does not show that agents given this view make fewer mistakes, or that the representation costs less to maintain than the practices it complements. No language model is called. EVALUATION-PROTOCOL.md describes how to test those claims, including a longitudinal study across many tasks on one system.
