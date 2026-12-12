# Bringing a New Engineering Domain to OSIS

**Release 1.0.0-draft.1. Informative.**

This guide is for engineers in a discipline OSIS has no profile for yet: hydrology, process control, rail signalling, clinical systems, payments. You can start useful work in an afternoon without writing any code, and you add formality only where it pays for itself.

## Three adoption modes

| Mode | What you write | What you get | Typical first week |
| --- | --- | --- | --- |
| **1. Record** | Modules, owners and statements in natural language, using existing types (requirement, assumption, constraint, non-goal, concern, question) | Persistent, governed intent. Projection gives every agent the same commitments, concerns and open questions. NL obligations go to review rather than vanishing. | One module per owning team; ten to thirty statements |
| **2. Structure** | Add a domain vocabulary; turn the statements that matter into scalar predicates; scope evidence to the conditions under which it was produced | Deterministic checks of bounds and units, evidence that becomes inapplicable when conditions change, and property identity across teams | A vocabulary of the twenty properties people argue about |
| **3. Compute** | Use or write a profile evaluator for reasoning scalar bounds cannot express: spatial, state-machine, conservation | Counterexamples and conflicts found before implementation | One evaluator for the one concern that has caused incidents |

Each mode is useful without the next. Most of the value for teams working with agents comes from mode 1, because projection and governance do not depend on formality.

## Steps

### 1. Describe the system with the core model

List the things with different owners, rates of change or trust boundaries: equipment, datasets, models, organisations, environments and software. Each becomes a module with a `kind` and an owner in the trust registry. Do not model everything. A module boundary belongs where ownership differs (OSIS-0002 §8).

### 2. Capture initial intent in natural language

```yaml
- id: no-flooding-of-substation
  type: requirement
  scope: {scenario: R100}
  text: The substation site must remain dry in the 1-in-100-year rainfall event.
```

This is valid OSIS. It will be AWAITING_REVIEW until someone can evaluate it, which is honest.

### 3. Record concerns and questions as you go

```yaml
- {id: c-uplift, type: concern, viewpoint: environmental assumptions, elaboration: unresolved,
   text: Rainfall scenarios reflect the climate allowance for the planning horizon}
- {id: q-uplift, type: question, concern: c-uplift, blocking: true,
   text: Which uplift allowance applies for 2050?}
```

An unresolved concern is information an agent needs: it says the design is not finished there.

### 4. Keep domain knowledge separate from commitments

When an agent or a handbook recommends practice, record it with `origin: domain_knowledge` and `force: informational`. It will be shown to agents but never enforced. If the team adopts it, write it as a requirement and accept it. That is a decision, and it has an owner.

### 5. Reference your existing artefacts

Point to the SysML model, the GIS layer, the PLC project, the ISO 20022 message definitions and the safety case. Do not copy them. OSIS holds the commitments that cross team boundaries and where they came from (OSIS-0001 §6.6).

### 6. Reuse available profiles

| You need to check | Profile | Example |
| --- | --- | --- |
| Bounds with units | `osis.core.scalar.v0` | Vertical accuracy ≤ 0.15 m |
| A budget along a path | `osis.ext.linear.v1` | Line flow time, settlement deadline, firewall latency |
| Permitted state transitions | `osis.ext.statemachine.v1` | Gate interlock, no double capture |
| Spatial coverage or containment | `osis.ext.spatial.v0` | Terrain covers the study area |

### 7. Identify missing semantics and define your properties

Write a vocabulary file for the properties your teams depend on. For each property give its meaning, unit, statistic and measurement boundary. Write a mapping wherever a supplier's property stands for yours, and state what it loses. Until a mapping exists, OSIS will refuse to compare the two properties, which is the point (EXT-03).

### 8. Add an evaluator only where computation pays

An evaluator is a Python module, or any process that implements the request/response contract in OSIS-0006 §6. It needs these parts:

- `PROFILE`, `ID` and `VERSION`;
- `validate_atom(atom)`, which returns an error message or None;
- `entails(consumer_atoms, provider_atoms)` returning `{result, reason, detail, counterexample?}`, or `aggregate(...)` for aggregation rules;
- a manifest and fixtures showing at least one `entailed`, one `contradicts` and one `unknown` case.

The three reference evaluators are 50 to 100 lines each. Admit the new one in the snapshot's `evaluation_policy.admitted_evaluators`. That change is reviewed like any other.

### 9. Establish concerns and projection needs for your discipline

Decide which viewpoints a task must see. A data-quality task, for example, needs the data-quality concerns and the evidence scoped to the dataset. Check that projection for a typical task includes them (PRJ-12).

### 10. Exchange the intent

Run `python tools/osis.py validate` on your snapshot. The schema is the exchange format (OSIS-0200). Another OSIS implementation should give the same results for every profile both support, and report UNRESOLVED for the rest.

## Signs you are overdoing it

- You are recreating your MBSE model in OSIS. Reference it instead.
- You are writing an evaluator for something that happens once. Use the review route.
- Your vocabulary has more than about fifty properties before anyone has been blocked by a mismatch.
- You want OSIS to certify something. It cannot. It records commitments and what has been shown about them.


## Existing software repositories

See [ADOPTION-GUIDE](ADOPTION-GUIDE.md) for the Record → Connect → Evaluate path. Start with a few commitments whose meaning cannot be recovered from code alone. Refer to the existing source of truth at an immutable revision; record the owner and scope; preserve the distinction between observed values and accepted limits. The collaborative example requires no custom vocabulary or platform.
