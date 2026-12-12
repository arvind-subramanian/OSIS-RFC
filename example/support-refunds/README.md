# Ten-minute OSIS workflow: evolving a live support agent

A company already runs an AI support agent that issues refunds up to $100 without a person. Support product now wants the agent to issue refunds up to $500, and to switch it to model Y, which reasons better about refund policy. Three other teams own commitments that this change depends on, and nothing in the support agent's code says so:

| Team | Owns | Commitment |
| --- | --- | --- |
| Finance controls | `payments-refunds` | The refund API executes refunds without a human approval token only up to $100 |
| Platform | `llm-gateway` | The support tenant gets exactly 60,000 tokens per minute |
| AI platform | `model-y-runtime` | Model Y's 6 s p95 reply latency holds only with at least 90,000 tokens per minute |

This directory is a small engineering repository's `intent/` area, plus the snapshots, tasks and findings an OSIS workflow produces. Every file uses the OSIS-0200 model; nothing here is illustrative-only. The teams, numbers and principals are hypothetical.

```bash
pip install -r conformance/requirements.txt       # from the repository root
bash example/support-refunds/demo.sh               # runs the whole loop, about 2 seconds
```

## What the demo does

| Step | Command | What you should see |
| --- | --- | --- |
| 0 | `osis validate` each snapshot | All three conform to the schema |
| 1 | `osis compose snapshots/1-limit-500-model-y.yaml` | **Two CONFLICTs before any code.** The $500 requirement contradicts finance's $100 limit. Model Y needs 90,000 tokens per minute against an accepted 60,000, so the 8 s reply-time requirement is not established. Refund-accuracy evidence exists but was measured on model X, so it is *out of scope*. Exit code 2, so CI would fail |
| 2 | `osis project … --task tasks/agent-a.yaml` | Agent A's task-scoped view: governing commitments, the dependency on model Y with its quota assumption, the dependency on finance's refund API, the non-goal, the current evaluation, `completeness: complete`, and no permissions |
| 3 | (agent A works) | Agent A writes `findings/F-001.yaml` and drafts ChangeSet CS-17 to raise the quota. Here the file is pre-written |
| 4 | `osis compose snapshots/2-quota-change.yaml` | CS-17 rejected (the engineer the agent acts for is the author's root principal), CS-18 rejected (support product has no authority over the gateway), CS-19 `reviewed_candidate` (platform-lead) |
| 5 | `osis impact snapshots/1… snapshots/3…` | The gateway change is *breaking* for its consumer, even upward, and is routed to platform and the consuming binding's owner. Support product's own amendment of the refund limit is routed to support product |
| 6 | `osis compose snapshots/3-after-quota-and-limit.yaml` | Contracts **COMPATIBLE**. Accuracy **SUPPORTED** by the eval re-run on model Y. AI disclosure **awaiting review**. Engineering status **OPEN**, with one named item |
| 7 | `osis project … --task tasks/agent-b.yaml` | A different agent, in a new session, receives F-001 with its history and the current evaluation, without agent A's transcript |

Composition did not decide who should give way on the refund limit. Finance did not amend its policy, so support product accepted revision 2.1.0, which keeps $100 and routes larger refunds to a person. A finance amendment would have been an equally valid resolution, owned by finance.

## Try it yourself

1. In `intent/support-agent-2.1.0.yaml`, change the reply-time requirement from `8` to `5` s and rerun step 6. Model Y guarantees only 6 s, so the binding becomes `CONFLICT: failed_entailment`.
2. In `snapshots/3-after-quota-and-limit.yaml`, change the evidence scope to `model: Z`. Accuracy becomes `NOT_ASSESSED: evidence_out_of_scope`.
3. In `trust.yaml`, remove `platform-lead` from `urn:ex:llm-gateway`. CS-19 is then rejected: authority comes from the registry, not from anyone's claim.
4. Add `mode: candidate` to snapshot 1 and remove the model module's acceptance. The evaluation still runs, but every finding that relies on the unaccepted guarantee is marked `hypothetical`.

## Where the ADR fits

`docs/adr/0012-autonomous-refunds.md` records *why* support product wants autonomous refunds. The governing statement `autonomous-refunds` references it in `refs`. OSIS does not import the ADR; it records what must hold, who owns it and what it depends on, and points to the ADR for the reasoning.

## What is real here and what is not

The engine, schema, snapshots and outputs are real. The two agents are represented by their inputs (task files and projections) and agent A's output (the finding). No language model is called. That is deliberate: the demo shows what OSIS hands to an agent and what it keeps afterwards, independently of which agent is used. Connecting a real agent means giving it the projection file and asking it to write findings in the same format.
