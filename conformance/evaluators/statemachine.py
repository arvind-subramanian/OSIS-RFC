"""osis.ext.statemachine.v1: permissible transitions of a declared discrete state machine.

Provider atom:  {property, op: implements, value: {states: [...], initial: s, transitions: [[from, event, to], ...]}}
Consumer atoms:
  {property, op: interlock, value: {on_event: e, allowed_targets: [...]}}
      every reachable state outside allowed_targets must have a transition on e, and all such
      transitions must lead into allowed_targets
  {property, op: never_reaches, value: {states: [...]}}
      none of the states is reachable from the initial state

Every state an obligation names must be declared by the provider's model. A misspelt or undeclared state
makes the result unknown, never vacuously entailed (EXT-11).

Reachability explores every event in every order, including repeated and out-of-order events.
This is conservative: it checks the declared model, not the implementation or the physical system.
"""
PROFILE = "osis.ext.statemachine.v1"
ID = "osis-ref-statemachine"
VERSION = "1.0.0-draft.1"
OPERATIONS = ["entails"]


def _model(v):
    if not isinstance(v, dict):
        return None
    states, initial, trans = v.get("states"), v.get("initial"), v.get("transitions")
    if not (isinstance(states, list) and states and all(isinstance(s, str) for s in states)
            and isinstance(initial, str) and initial in states and isinstance(trans, list)):
        return None
    for t in trans:
        if not (isinstance(t, list) and len(t) == 3 and all(isinstance(x, str) for x in t) and t[0] in states and t[2] in states):
            return None
    return states, initial, [tuple(t) for t in trans]


def _strs(v):
    return isinstance(v, list) and bool(v) and all(isinstance(x, str) for x in v)


def validate_atom(atom):
    """Structural check used before evaluation; a malformed value is INVALID_INPUT, never a verdict."""
    op, v = atom.get("op"), atom.get("value")
    if op == "implements":
        return None if _model(v) else "value must be {states: [strings], initial: a declared state, transitions: [[from, event, to]] over declared states}"
    if op == "interlock":
        ok = isinstance(v, dict) and isinstance(v.get("on_event"), str) and _strs(v.get("allowed_targets"))
        return None if ok else "value must be {on_event: string, allowed_targets: [strings]}"
    if op == "never_reaches":
        return None if isinstance(v, dict) and _strs(v.get("states")) else "value must be {states: [strings]}"
    return f"operator {op!r} is not defined by {PROFILE}"


def _reach(initial, trans):
    seen, parent, frontier = {initial}, {initial: None}, [initial]
    while frontier:
        s = frontier.pop(0)
        for f, e, t in trans:
            if f == s and t not in seen:
                seen.add(t)
                parent[t] = (f, e)
                frontier.append(t)
    return seen, parent


def _path(parent, s):
    out = []
    while parent.get(s):
        f, e = parent[s]
        out.append([f, e, s])
        s = f
    return list(reversed(out))


def entails(consumer, provider):
    by_prop = {a["property"]: a for a in provider if a.get("op") == "implements"}
    for q in consumer:
        h = by_prop.get(q["property"])
        if h is None:
            return {"result": "unknown", "reason": "semantic_mapping", "detail": f"provider declares no state machine for {q['property']}"}
        model = _model(h.get("value"))
        if model is None or not isinstance(q.get("value"), dict):
            return {"result": "unknown", "reason": "unsupported_construct", "detail": "malformed state machine or obligation"}
        states, initial, trans = model
        reachable, parent = _reach(initial, trans)
        v = q["value"]
        named = list(v.get("allowed_targets", [])) if q["op"] == "interlock" else list(v.get("states", []))
        undeclared = sorted(set(named) - set(states))
        if undeclared:
            return {"result": "unknown", "reason": "undeclared_state",
                    "detail": f"the obligation names states the model does not declare: {', '.join(undeclared)}"}
        if q["op"] == "interlock" and v.get("on_event") not in {e for _, e, _ in trans}:
            return {"result": "unknown", "reason": "undeclared_event",
                    "detail": f"event {v.get('on_event')!r} does not occur in the model"}
        if q["op"] == "interlock":
            event, allowed = v.get("on_event"), set(v.get("allowed_targets", []))
            for s in sorted(reachable - allowed):
                outs = [t for f, e, t in trans if f == s and e == event]
                bad = [t for t in outs if t not in allowed]
                if not outs or bad:
                    return {"result": "contradicts",
                            "detail": f"in reachable state {s!r}, event {event!r} " + (f"leads to {bad[0]!r}" if bad else "has no transition") +
                                      f"; allowed targets are {sorted(allowed)}",
                            "counterexample": _path(parent, s) + ([[s, event, bad[0]]] if bad else [[s, event, None]])}
        elif q["op"] == "never_reaches":
            for s in v.get("states", []):
                if s in reachable:
                    return {"result": "contradicts", "detail": f"forbidden state {s!r} is reachable", "counterexample": _path(parent, s)}
        else:
            return {"result": "unknown", "reason": "unsupported_construct", "detail": f"operator {q['op']!r} is not defined by {PROFILE}"}
    return {"result": "entailed"}
