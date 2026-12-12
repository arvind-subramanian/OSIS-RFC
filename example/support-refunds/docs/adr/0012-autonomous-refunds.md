# ADR 0012: Let the support agent issue refunds without a person

*Illustrative ADR for the OSIS example. Status: accepted by support product.*

## Context
Refund requests that wait for a person take a median of two days. Most are under $500.

## Decision
The support agent may issue refunds up to $500 without human approval, through the payments refund API.

## Consequences
The agent's refund decisions must meet the refund-eval-v2 accuracy bar. Customers must be told when an AI agent made the decision.

The governing commitment is `urn:ex:support-agent#autonomous-refunds`, which references this ADR. The ADR records why; the OSIS statement records what must hold, who owns it, and what it depends on.
