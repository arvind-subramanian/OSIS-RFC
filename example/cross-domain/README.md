# Cross-domain demonstration

One OSIS core, three Experimental evaluators (spatial, state machine, linear budget) and four engineering domains. Every snapshot here is extracted from a conformance fixture, which pins its expected verdict.

```bash
bash example/cross-domain/demo.sh                                              # all nine, with exit-code checks
python tools/osis.py compose example/cross-domain/snapshots/line-2-agent-speedup.yaml   # one at a time
python tools/osis.py impact  example/cross-domain/snapshots/line-1-baseline.yaml \
                             example/cross-domain/snapshots/line-2-agent-speedup.yaml
```

| Snapshot | Fixture | Domain | Expected |
| --- | --- | --- | --- |
| `flood-1-dtm-2019` | G01 | Geospatial | SATISFIED: spatial, scalar and simulation evidence |
| `flood-2-lidar-2026` | G02 | Geospatial | CONFLICT: datum; coverage and accuracy UNRESOLVED; evidence out of scope |
| `flood-3-mapped-vendor-accuracy` | G03 | Geospatial | ESTABLISHED through an explicit mapping, with its loss reported |
| `line-1-baseline` | M01 | Manufacturing | SATISFIED |
| `line-2-agent-speedup` | M02 | Manufacturing | CONFLICT: interlock counterexample; downstream assumption; line budget not established |
| `line-3-cloud-vision` | X01 | Cross-domain | CONFLICT: OT security forbids egress; budget depends on it |
| `line-4-edge-vision` | X02 | Cross-domain | CONFLICT: `budget_exceeded` on declared lower bounds |
| `payments-1-retry` | F01 | Payments (held out) | CONFLICT: double-capture path; conservation UNRESOLVED |
| `payments-2-idempotent` | F02 | Payments (held out) | OPEN: conservation has no evaluator; audit awaits review |

## Exercises

1. **Admit fewer evaluators.** In `flood-1-dtm-2019.yaml`, remove `osis.ext.spatial.v0` from `evaluation_policy.admitted_evaluators`. Coverage becomes UNRESOLVED (`evaluator_not_admitted`), and datum and accuracy are still ESTABLISHED. This is fixture G04.
2. **Fix the interlock.** In `line-2-agent-speedup.yaml`, add the transition `[controlled_decel, gate_open, safe_stop]` to the robot model. The interlock is still CONFLICT. Find out why from the counterexample: `gate_open` from `high_speed` still leads to `controlled_decel`. Then decide whether the safety policy, not the model, should change. That decision belongs to safety-eng.
3. **Find the budget that fits.** In `line-4-edge-vision.yaml`, lower the edge latency bounds until the line budget is ESTABLISHED. Note which bound has to move: the lower bound decides CONFLICT, and the upper bound decides ESTABLISHED.

All figures are illustrative. The evaluators reason over declared bounds and declared models, not over real systems.
