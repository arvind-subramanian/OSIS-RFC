"""osis.ext.spatial.v0: planar spatial relations between declared geometries.

Supported provider atom: {property, op: eq, value: {bbox: [minx, miny, maxx, maxy], crs: 'EPSG:nnnn'}}
Supported consumer atoms: op covers | within | intersects, value as above.
No reprojection: geometries in different coordinate reference systems are not compared.
Axis-aligned bounding boxes only; a production evaluator would use real geometries.
"""
PROFILE = "osis.ext.spatial.v0"
ID = "osis-ref-spatial"
VERSION = "1.0.0-draft.1"
OPERATIONS = ["entails"]


def _geom(v):
    if not isinstance(v, dict) or not isinstance(v.get("crs"), str):
        return None
    b = v.get("bbox")
    if not (isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) for x in b) and b[0] <= b[2] and b[1] <= b[3]):
        return None
    return v["crs"], b


def validate_atom(atom):
    """Structural check used before evaluation; a malformed value is INVALID_INPUT, never a verdict."""
    if atom.get("op") not in ("eq", "covers", "within", "intersects"):
        return f"operator {atom.get('op')!r} is not defined by {PROFILE}"
    if _geom(atom.get("value")) is None:
        return "value must be {bbox: [minx, miny, maxx, maxy] with min <= max, crs: string}"
    return None


def _contains(outer, inner):
    return outer[0] <= inner[0] and outer[1] <= inner[1] and outer[2] >= inner[2] and outer[3] >= inner[3]


def _intersects(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def entails(consumer, provider):
    by_prop = {a["property"]: a for a in provider if a.get("op") == "eq"}
    for q in consumer:
        h = by_prop.get(q["property"])
        if h is None:
            return {"result": "unknown", "reason": "semantic_mapping",
                    "detail": f"provider declares no geometry for {q['property']}"}
        gq, gh = _geom(q.get("value")), _geom(h.get("value"))
        if gq is None or gh is None or q.get("op") not in ("covers", "within", "intersects"):
            return {"result": "unknown", "reason": "unsupported_construct",
                    "detail": f"{PROFILE} supports bbox geometries with covers, within, intersects"}
        if gq[0] != gh[0]:
            return {"result": "unknown", "reason": "semantic_mapping",
                    "detail": f"coordinate reference systems differ ({gh[0]} vs {gq[0]}); this evaluator does not reproject"}
        ok = {"covers": _contains(gh[1], gq[1]), "within": _contains(gq[1], gh[1]), "intersects": _intersects(gh[1], gq[1])}[q["op"]]
        if not ok:
            return {"result": "contradicts", "detail": f"{q['property']}: provider geometry {gh[1]} does not satisfy {q['op']} {gq[1]} in {gq[0]}",
                    "counterexample": {"required": gq[1], "declared": gh[1], "crs": gq[0]}}
    return {"result": "entailed"}
