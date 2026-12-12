"""osis.ext.linear.v1: linear aggregation of declared bounds.

Obligation: {property, op: lte | lt, value, unit} with aggregate {rule: series_sum, of: [guarantee refs], property?}.
Each referenced guarantee contributes its bounds on one stage property: the one named by aggregate.property,
or, if none is named, the only property of the obligation's dimension that the guarantee bounds. A guarantee
that bounds several such properties without a name is ambiguous, and the result is unknown (COMP-47).
Every contributing bound must be a hard bound. A bound declared with a statistic other than 'bound'
(a percentile or a mean) is not summed. Undeclared statistics are summed as hard bounds, and the result says so.
  upper sum <= bound           -> entailed
  lower sum >  bound           -> contradicts (the stages cannot fit, whatever their actual behaviour)
  otherwise                    -> not_entailed (the declared bounds are insufficient; not a proof of violation)
The rule is defined for additive quantities in series (time along a path, consumption of a shared resource).
"""
from fractions import Fraction

PROFILE = "osis.ext.linear.v1"
ID = "osis-ref-linear"
VERSION = "1.0.0-draft.1"
OPERATIONS = ["aggregate"]
RULES = {"series_sum"}


def aggregate(rule, obligation, inputs, quantity, stage_property=None):
    if rule not in RULES:
        return {"result": "unknown", "reason": "aggregation_not_defined", "detail": f"rule {rule!r} is not defined by {PROFILE}"}
    if len(obligation) != 1 or obligation[0].get("op") not in ("lte", "lt"):
        return {"result": "unknown", "reason": "unsupported_construct", "detail": "obligation must be a single upper bound"}
    if obligation[0].get("statistic") not in (None, "bound"):
        return {"result": "unknown", "reason": "statistic_not_summable",
                "detail": f"series_sum establishes hard bounds only; the obligation bounds {obligation[0]['statistic']}"}
    dim, bound = quantity(obligation[0])
    lo_total, hi_total, used, undeclared = Fraction(0), Fraction(0), [], False
    for ref, atoms in inputs:
        lo = hi = None
        candidates = []
        for a in atoms:
            try:
                d, v = quantity(a)
            except Exception:
                continue
            if d == dim:
                candidates.append((a, v))
        names = sorted({a["property"] for a, _ in candidates})
        if stage_property is not None:
            candidates = [(a, v) for a, v in candidates if a["property"] == stage_property or a["property"].endswith(":" + stage_property)]
        elif len(names) > 1:
            return {"result": "unknown", "reason": "ambiguous_stage_property",
                    "detail": f"{ref} bounds several {dim} properties ({', '.join(names)}); name aggregate.property"}
        for a, v in candidates:
            if a.get("statistic") not in (None, "bound"):
                return {"result": "unknown", "reason": "statistic_not_summable",
                        "detail": f"{ref} bounds {a['property']} as {a['statistic']}; percentiles and means do not add"}
            undeclared = undeclared or a.get("statistic") is None
            if a["op"] in ("eq", "lte", "lt"):
                hi = v if hi is None else min(hi, v)
            if a["op"] in ("eq", "gte", "gt"):
                lo = v if lo is None else max(lo, v)
        if hi is None:
            what = f"on {stage_property}" if stage_property else f"in dimension {dim}"
            return {"result": "unknown", "reason": "semantic_mapping", "detail": f"{ref} declares no upper bound {what}"}
        lo_total += lo or 0
        hi_total += hi
        used.append(ref)
    strict = obligation[0]["op"] == "lt"
    fits = hi_total < bound if strict else hi_total <= bound
    impossible = lo_total >= bound if strict else lo_total > bound
    detail = f"series sum of declared bounds: lower {float(lo_total):g}, upper {float(hi_total):g} (base units) against {float(bound):g}"
    notes = ["bounds without a declared statistic were summed as hard bounds"] if undeclared else []
    result = "entailed" if fits else "contradicts" if impossible else "not_entailed"
    return {"result": result, "detail": detail, **({"notes": notes} if notes else {})}
