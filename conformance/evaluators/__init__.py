"""Reference extension evaluators (OSIS-0006).

Each module is an independently developed extension: it declares its own identity and version,
the profile it implements, and the operations it supports. The core engine knows nothing about
geometry, state machines or budgets. It only routes obligations to an evaluator the evaluation
policy admits, and records who determined what.

Evaluators are made available by the runtime operator (this registry), never by imported intent.
Intent can name a profile; it cannot install code or admit an evaluator (FND-10, OSIS-0006 EXT-05).
"""
from . import linear, spatial, statemachine

REGISTRY = {m.PROFILE: m for m in (spatial, statemachine, linear)}
