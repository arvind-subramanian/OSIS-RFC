#!/usr/bin/env python3
"""OSIS reference engine and fixture runner, release 1.0.0-draft.1.

Implements, for the core scalar profile (osis.core.scalar.v0):

* compose  - evaluation of a snapshot on three axes (OSIS-0001, OSIS-0002)
* project  - task-scoped Intent Projection with completeness metadata (OSIS-0003)
* impact   - change classification between two snapshots (OSIS-0002 §14)

It is informative and written for clarity. Where it disagrees with the RFC text,
the RFC is normative and the disagreement is a bug.

    python osis_check.py                    # run all fixtures
    python osis_check.py fixtures/W2.yaml -v
"""
from __future__ import annotations

import sys
if sys.version_info < (3, 12):
    sys.stderr.write("OSIS tools require Python 3.12 or newer\n")
    raise SystemExit(1)


import hashlib
import json
import random
import re
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import jsonschema
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluators import REGISTRY as DEFAULT_EVALUATORS  # noqa: E402

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "osis-core-v0.schema.json"
_VALIDATOR = jsonschema.Draft202012Validator(json.loads(SCHEMA_PATH.read_text()))

VERSION = "1.0.0-draft.1"
SCALAR = "osis.core.scalar.v0"
OBLIGATION_TYPES = {"requirement", "constraint", "invariant"}
ROUTES = {"contract", "evidence", "review"}
OPS = {"eq", "neq", "lt", "lte", "gt", "gte", "in"}
UNITS = {
    None: ("dimensionless", Fraction(1)), "1": ("dimensionless", Fraction(1)), "%": ("dimensionless", Fraction(1, 100)),
    "ns": ("time", Fraction(1, 10**9)), "us": ("time", Fraction(1, 10**6)), "ms": ("time", Fraction(1, 1000)), "s": ("time", Fraction(1)),
    "mm": ("length", Fraction(1, 1000)), "m": ("length", Fraction(1)), "km": ("length", Fraction(1000)),
    "B": ("data", Fraction(1)), "KB": ("data", Fraction(10**3)), "MB": ("data", Fraction(10**6)), "GB": ("data", Fraction(10**9)),
    "KiB": ("data", Fraction(2**10)), "MiB": ("data", Fraction(2**20)), "GiB": ("data", Fraction(2**30)),
}


class MappingError(Exception):
    """A semantic mapping the profile cannot make (unit, dimension, operator)."""


class InvalidInput(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = sorted(set(errors))


# =========================================================================== scalar profile

def _quantity(atom):
    value = atom["value"]
    if isinstance(value, str) or (isinstance(value, list) and value and all(isinstance(v, str) for v in value)):
        return "enum", value
    if isinstance(value, (list, bool)) or value is None:
        raise MappingError(f"value {value!r} is not a scalar quantity or enumeration")
    unit = atom.get("unit")
    if unit not in UNITS:
        raise MappingError(f"unit {unit!r} is not defined by {SCALAR}")
    dim, factor = UNITS[unit]
    return dim, Fraction(str(value)) * factor


def context_quantity(v):
    """A context fact as a value and unit: {value, unit}, a number, '4GiB' or '120 ms', or an enumeration value."""
    if isinstance(v, dict):
        return {"value": v.get("value"), "unit": v.get("unit")}
    if isinstance(v, str):
        m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*([A-Za-z%]+)\s*", v)
        if m and m.group(2) in UNITS:
            return {"value": float(m.group(1)) if "." in m.group(1) else int(m.group(1)), "unit": m.group(2)}
    return {"value": v, "unit": None}


def normalize(predicate):
    atoms = []
    for atom in predicate or []:
        op = atom["op"]
        kind, value = _quantity(atom)
        if op == "in" and kind != "enum":
            raise MappingError("'in' is defined only for enumerations")
        atoms.append((atom["property"], op, kind, value))
    return atoms


class Domain:
    def __init__(self, kind):
        self.kind, self.lo, self.hi, self.lo_inc, self.hi_inc = kind, None, None, True, True
        self.excluded, self.allowed = set(), None

    def add(self, op, value):
        if self.kind == "enum":
            vals = set(value) if isinstance(value, list) else {value}
            if op in ("eq", "in"):
                self.allowed = vals if self.allowed is None else self.allowed & vals
            elif op in ("neq", "nin"):
                self.excluded |= vals
            else:
                raise MappingError(f"operator {op!r} is not defined for enumerations")
            return
        if op in ("eq", "gte", "gt"):
            inc = op != "gt"
            if self.lo is None or value > self.lo or (value == self.lo and not inc):
                self.lo, self.lo_inc = value, inc
        if op in ("eq", "lte", "lt"):
            inc = op != "lt"
            if self.hi is None or value < self.hi or (value == self.hi and not inc):
                self.hi, self.hi_inc = value, inc
        if op == "neq":
            self.excluded.add(value)

    def satisfiable(self):
        if self.kind == "enum":
            return self.allowed is None or bool(self.allowed - self.excluded)
        if self.lo is not None and self.hi is not None:
            if self.lo > self.hi:
                return False
            if self.lo == self.hi:
                return self.lo_inc and self.hi_inc and self.lo not in self.excluded
        return True


def conjunction(atoms):
    domains = {}
    for prop, op, kind, value in atoms:
        d = domains.setdefault(prop, Domain(kind))
        if d.kind != kind:
            raise MappingError(f"property {prop!r} is used with incompatible dimensions ({d.kind}, {kind})")
        d.add(op, value)
    return domains


def sat(atoms):
    return all(d.satisfiable() for d in conjunction(atoms).values())


def negate(atom):
    prop, op, kind, value = atom
    if op == "eq":
        return [(prop, "neq", kind, value)] if kind == "enum" else [(prop, "lt", kind, value), (prop, "gt", kind, value)]
    if op == "in":
        return [(prop, "nin", kind, value)]
    return [(prop, {"lte": "gt", "lt": "gte", "gte": "lt", "gt": "lte", "neq": "eq"}[op], kind, value)]


def entails(h, q):
    return all(not sat(h + [alt]) for atom in q for alt in negate(atom))


# =========================================================================== references and time

def is_alias(revision):
    r = str(revision)
    return r.lower() == "latest" or any(c in r for c in "^~*><") or r.endswith(".x")


def parse_ref(ref):
    head, _, path = str(ref).partition("#")
    module, _, revision = head.rpartition("@")
    if not module or not revision or not path:
        raise ValueError(f"reference {ref!r} is not of the form module@revision#path")
    return module, revision, path


def parse_time(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


# Only named, structurally known collections are unordered. Arbitrary profile values,
# context, principal chains, and extension arrays retain order.
_SET_PATHS = {('modules',), ('bindings',), ('acceptance',), ('evidence',),
              ('modules','*','statements'), ('modules','*','interfaces'),
              ('modules','*','interfaces','*','assumes'), ('modules','*','interfaces','*','guarantees')}

def _canonical(obj, path=()):
    if isinstance(obj, dict):
        return {k: _canonical(v, path + (k,)) for k, v in obj.items()}
    if isinstance(obj, list):
        values = [_canonical(x, path + ('*',)) for x in obj]
        return sorted(values, key=lambda x: json.dumps(x, sort_keys=True, default=str)) if path in _SET_PATHS else values
    return obj


def digest(obj):
    return "sha256:" + hashlib.sha256(json.dumps(_canonical(obj), sort_keys=True, default=str, ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()


def module_digest(module):
    return digest({"modules": [module]})


_DESCRIPTIVE = {"rationale", "refs", "knowledge_source", "viewpoint", "description", "summary", "provenance"}


def commitment_content(module):
    """Digest of what a module commits to, ignoring descriptive material and its revision label.

    Rationale and references never carry commitments. Text is descriptive only beside a predicate:
    the text of a natural-language statement is its meaning, so changing it changes the commitment.
    """
    def strip(obj):
        if isinstance(obj, dict):
            drop = set(_DESCRIPTIVE) | ({"text"} if "predicate" in obj else set())
            return {k: strip(v) for k, v in obj.items() if k not in drop and not str(k).startswith("x-")}
        if isinstance(obj, list):
            return [strip(x) for x in obj]
        return obj
    body = {k: v for k, v in module.items() if k != "revision"}
    return digest({"modules": [strip(body)]})


def semantic(status, **extra):
    f = {"status": status, "claim_type": "semantic", "basis": "deterministic_profile"}
    f.update({k: v for k, v in extra.items() if v is not None and v is not False})
    return f


# =========================================================================== structural validation

def _check_predicate(where, pred, errors, profile=None):
    if not isinstance(pred, list) or not pred:
        errors.append(f"{where}: a predicate must be a non-empty list of atoms; omit it for natural-language statements")
        return
    for i, atom in enumerate(pred):
        if not isinstance(atom, dict):
            errors.append(f"{where}: atom {i} is not an object")
            continue
        for key in ("property", "op", "value"):
            if key not in atom:
                errors.append(f"{where}: atom {i} has no {key!r}")
        if not all(k in atom for k in ("property", "op", "value")):
            continue
        prof = profile or SCALAR
        if prof in (SCALAR, "osis.ext.linear.v1"):
            if atom["op"] not in OPS:
                errors.append(f"{where}: atom {i} uses undefined operator {atom['op']!r}")
                continue
            v, scalar = atom["value"], (lambda x: isinstance(x, (str, int, float)) and not isinstance(x, bool) or isinstance(x, bool))
            if atom["op"] == "in":
                if not (isinstance(v, list) and v and all(scalar(x) for x in v)):
                    errors.append(f"{where}: atom {i}: operator 'in' needs a non-empty list of scalar values")
            elif not scalar(v):
                errors.append(f"{where}: atom {i}: a scalar-profile value must be a string, number or boolean")
            elif atom.get("unit") is not None or isinstance(v, (int, float)):
                try:
                    Fraction(str(v))
                except (ValueError, ZeroDivisionError):
                    if atom.get("unit") is not None:
                        errors.append(f"{where}: atom {i}: value {v!r} with a unit is not a number")
        elif prof in DEFAULT_EVALUATORS and hasattr(DEFAULT_EVALUATORS[prof], "validate_atom"):
            msg = DEFAULT_EVALUATORS[prof].validate_atom(atom)
            if msg:
                errors.append(f"{where}: atom {i}: {msg} ({prof})")


def schema_errors(inp):
    """OSIS-0200: every snapshot must conform to the core interchange schema before anything else is checked."""
    doc = json.loads(json.dumps(inp, default=str))
    return [f"schema: /{'/'.join(map(str, e.path))}: {e.message}"
            for e in sorted(_VALIDATOR.iter_errors(doc), key=lambda e: [str(p) for p in e.path])]


def validate_structure(inp):
    """Errors that make an input unevaluable (INVALID_INPUT). No semantic verdict is issued."""
    errors = schema_errors(inp)
    if errors:
        raise InvalidInput(errors)
    seen = set()
    for m in inp.get("modules", []):
        mid, rev = m.get("id"), str(m.get("revision"))
        if not mid or m.get("revision") is None:
            errors.append("a module lacks id or revision")
            continue
        if is_alias(rev):
            errors.append(f"module {mid}: revision {rev!r} is not an exact revision (FND-01)")
        if (mid, rev) in seen:
            errors.append(f"module {mid}@{rev} is declared twice")
        seen.add((mid, rev))
        ids = set()
        for s in m.get("statements", []):
            sid = s.get("id")
            if sid in ids:
                errors.append(f"{mid}@{rev}: statement id {sid!r} is duplicated (FND-02)")
            ids.add(sid)
            if "predicate" in s:
                _check_predicate(f"{mid}@{rev}#{sid}", s["predicate"], errors, s.get("profile"))
            if s.get("aggregate") and "predicate" not in s:
                errors.append(f"{mid}@{rev}#{sid}: an aggregate obligation needs a predicate")
            if s.get("route") is not None and s["route"] not in ROUTES:
                errors.append(f"{mid}@{rev}#{sid}: route must be one of {sorted(ROUTES)}")
            if s.get("route") == "contract" and "predicate" not in s:
                errors.append(f"{mid}@{rev}#{sid}: a contract-route statement needs a predicate")
            direction = (s.get("verification") or {}).get("direction")
            if direction and Evaluation.verification_direction(s) is None and len(s.get("predicate") or []) == 1 \
                    and s["predicate"][0].get("op") in ("lt", "lte", "gt", "gte"):
                errors.append(f"{mid}@{rev}#{sid}: verification direction {direction!r} contradicts the predicate's bound (COMP-44)")
        for iface in m.get("interfaces", []):
            for kind in ("assumes", "guarantees"):
                for e in iface.get(kind, []):
                    where = f"{mid}@{rev}#{iface.get('id')}/{e.get('id')}"
                    if "predicate" in e:
                        _check_predicate(where, e["predicate"], errors, e.get("profile") or iface.get("profile"))
                    for w in e.get("when", []) if kind == "guarantees" else []:
                        if w not in {a.get("id") for a in iface.get("assumes", [])}:
                            errors.append(f"{where}: 'when' names unknown assumption {w!r}")
    consumers = set()
    for b in inp.get("bindings", []):
        c = b.get("consumer")
        if c in consumers:
            errors.append(f"binding consumer {c!r} is bound more than once; multi-provider bindings are not supported in this profile")
        consumers.add(c)
        if b.get("mode") not in ("must_entail", "informational"):
            errors.append(f"binding {c}: mode must be must_entail or informational (COMP-31)")
    return errors


# =========================================================================== the evaluation

class Evaluation:
    def __init__(self, inp, evaluators=None):
        errors = validate_structure(inp)
        self.evaluators = DEFAULT_EVALUATORS if evaluators is None else evaluators
        self.vocabularies = {v["id"]: {p["id"] for p in v.get("properties", [])} for v in inp.get("vocabularies", [])}
        self.inp = inp
        self.mode = inp.get("mode", "baseline")
        if self.mode not in ("baseline", "candidate"):
            errors.append("mode must be baseline or candidate")
        self.time = parse_time(inp.get("evaluation_time"))
        self.modules = {(m["id"], str(m["revision"])): m for m in inp.get("modules", []) if m.get("id")}
        registry = inp.get("trust_registry") or {}
        self.authority = {k: set(v) for k, v in (registry.get("authority") or {}).items()}
        self.domains = {k: set(v) for k, v in (registry.get("domains") or {}).items()}
        policy = inp.get("evaluation_policy") or {}
        self.attesting = set(policy.get("attesting_authorities", []))
        self.allow_self_acceptance = bool(policy.get("allow_self_acceptance", False))
        self.admitted = set(policy.get("admitted_evaluators", []))
        self.trusted_context = set(policy.get("trusted_context", []))
        self.limitations = set()
        self.bindings = {}
        for i, b in enumerate(inp.get("bindings", [])):
            c, p = self._resolve(b.get("consumer")), self._resolve(b.get("provider"))
            if c is not None and "predicate" not in c[3]:
                errors.append(f"binding consumer {b.get('consumer')!r} has no predicate; a natural-language obligation cannot be bound in {SCALAR}")
            if c is None:
                errors.append(f"binding consumer {b.get('consumer')!r} does not resolve to an exact declared element")
            elif c[0] not in ("statement", "assumes") or (c[0] == "statement" and c[3].get("type") not in OBLIGATION_TYPES):
                errors.append(f"binding consumer {b.get('consumer')!r} must be an obligation statement or an interface assumption")
            if p is None:
                errors.append(f"binding provider {b.get('provider')!r} does not resolve to an exact declared element")
            elif p[0] != "guarantees":
                errors.append(f"binding provider {b.get('provider')!r} is {'an assumption' if p[0] == 'assumes' else 'a statement'}, not a guarantee; it promises nothing")
            self.bindings[b.get("consumer")] = dict(b, _id=i)
        self.accepted, self.rejected_acceptance, self.unbound_acceptance = set(), [], set()
        for rec in inp.get("acceptance", []):
            try:
                mid, rev, _ = parse_ref(str(rec.get("module")) + "#_")
            except ValueError as e:
                errors.append(str(e))
                continue
            if (mid, rev) not in self.modules:
                errors.append(f"acceptance record names unknown module {rec.get('module')}")
            elif rec.get("by") not in self.authority.get(mid, set()):
                self.rejected_acceptance.append({"module": rec["module"], "by": rec.get("by"), "reason": "no_authority"})
            elif rec.get("reviewed_digest") and rec["reviewed_digest"] != module_digest(self.modules[(mid, rev)]):
                # Accepted content is immutable: changed content under the same revision is not what was accepted (FND-08, FND-30).
                self.rejected_acceptance.append({"module": rec["module"], "by": rec.get("by"), "reason": "content_digest_mismatch"})
                self.limitations.add(f"{rec['module']}: content differs from the content accepted by {rec.get('by')}; acceptance not applied (FND-30)")
            else:
                if not rec.get("reviewed_digest"):
                    self.unbound_acceptance.add(rec["module"])
                for sid in rec.get("statements", ["*"]):
                    self.accepted.add((mid, rev, sid))
        for m in self.modules.values():
            claimed = ({m.get("owner")} | set(m.get("approvers", []))) - {None}
            unresolved = sorted(claimed - self.authority.get(m["id"], set()))
            if unresolved:
                self.limitations.add(f"{m['id']}: authority claimed in content but not established by the trust registry: {', '.join(unresolved)} (FND-23)")
        for m in self.modules.values():
            for s in m.get("statements", []):
                for gref in (s.get("aggregate") or {}).get("of", []):
                    res = self._resolve(gref)
                    if res is None or res[0] != "guarantees":
                        errors.append(f"{m['id']}@{m['revision']}#{s['id']}: aggregate input {gref!r} must resolve to a guarantee")
        for r in inp.get("evaluation_scope") or []:
            res = self._resolve(r)
            if res is None:
                errors.append(f"evaluation scope reference {r!r} does not resolve (COMP-14)")
            elif res[0] == "guarantees" or (res[0] == "statement" and res[3].get("type") not in OBLIGATION_TYPES):
                errors.append(f"evaluation scope reference {r!r} is not an obligation (COMP-14)")
        if errors:
            raise InvalidInput(errors)

    # ---- lookups
    def _resolve(self, ref):
        try:
            mid, rev, path = parse_ref(ref)
        except (ValueError, TypeError):
            return None
        m = self.modules.get((mid, rev))
        if m is None or is_alias(rev):
            return None
        if "/" not in path:
            for s in m.get("statements", []):
                if s.get("id") == path:
                    return ("statement", m, None, s)
            return None
        iface_id, _, elem = path.partition("/")
        for iface in m.get("interfaces", []):
            if iface.get("id") == iface_id:
                for kind in ("assumes", "guarantees"):
                    for e in iface.get(kind, []):
                        if e.get("id") == elem:
                            return (kind, m, iface, e)
        return None

    def accepted_elem(self, m, elem_id):
        key = (m["id"], str(m["revision"]))
        return (*key, "*") in self.accepted or (*key, elem_id) in self.accepted

    @staticmethod
    def mref(m):
        return f"{m['id']}@{m['revision']}"

    def route(self, s):
        return s.get("route") or ("contract" if "predicate" in s else "review")

    # ---- contract relation
    # ---- profiles, evaluators and property semantics (OSIS-0006)
    @staticmethod
    def profile_of(elem, iface=None):
        return elem.get("profile") or (iface or {}).get("profile") or SCALAR

    def evaluator_for(self, profile):
        """Return (evaluator, None) or (None, finding). The core knows only the scalar profile."""
        if profile == SCALAR:
            return "scalar", None
        ev = self.evaluators.get(profile)
        if ev is None:
            return None, semantic("UNRESOLVED", reason="unsupported_profile", detail=f"no evaluator for {profile} is available (FND-11)")
        if profile not in self.admitted:
            self.limitations.add(f"evaluator {ev.ID} {ev.VERSION} for {profile} is available but not admitted by the evaluation policy (EXT-06)")
            return None, semantic("UNRESOLVED", reason="evaluator_not_admitted", detail=f"{ev.ID} {ev.VERSION}")
        return ev, None

    def qualify(self, m, pred):
        """Properties are identified within the module's declared vocabulary (OSIS-0006 §3)."""
        voc = m.get("vocabulary")
        return [dict(a, property=f"{voc}:{a['property']}") if voc and ":" not in a["property"] else dict(a) for a in pred or []]

    def undefined_properties(self, atoms):
        missing = []
        for a in atoms:
            voc, _, name = a["property"].partition(":")
            if name and voc in self.vocabularies and name not in self.vocabularies[voc]:
                missing.append(a["property"])
        return missing

    def apply_mappings(self, h, wanted, consumer_module=None):
        out = []
        for a in h:
            if a["property"] not in wanted:
                matches = [mp for mp in self.inp.get("mappings", []) if mp.get("from") == a["property"] and mp.get("to") in wanted]
                if len(matches) > 1:
                    raise MappingError("ambiguous mappings")
                if matches:
                    mp = matches[0]
                    if consumer_module is not None and mp.get("accepted_by") not in self.authority.get(consumer_module, set()):
                        # Equating two properties is a decision for whoever relies on it (COMP-06, COMP-53).
                        raise MappingError(f"mapping {mp['from']} -> {mp['to']} is not accepted by an authority of {consumer_module}")
                    scope = mp.get("applies_when", {})
                    if (mp.get("conditions") or mp.get("loss")) and not scope:
                        raise MappingError("conditional or lossy mapping has no machine-checkable applicability")
                    if not all(k in (self.inp.get("context") or {}) and self.inp["context"][k] == v for k,v in scope.items()):
                        raise MappingError("mapping applicability not established in evaluation context")
                    note = f"mapping {mp['from']} -> {mp['to']} applied"
                    if mp.get("conditions"):
                        note += f"; conditions: {mp['conditions']}"
                    if mp.get("loss"):
                        note += f"; information loss: {mp['loss']}"
                    self.limitations.add(note + " (OSIS-0006 §4)")
                    a = dict(a, property=mp["to"])
            out.append(a)
        return out

    # ---- contract relation
    def relation(self, ev, q, h):
        """Compare consumer atoms q with provider atoms h. Returns a dict with 'result'."""
        if ev != "scalar":
            r = ev.entails(q, h)
            return dict(r, evaluator={"id": ev.ID, "version": ev.VERSION, "profile": ev.PROFILE})
        stats = {}
        for side, atoms in (("q", q), ("h", h)):
            for a in atoms:
                stats.setdefault(a["property"], {"q": set(), "h": set()})[side].add(a.get("statistic"))
        for prop, st in sorted(stats.items()):
            if st["q"] and st["h"] and st["q"] != st["h"]:
                # A p50 bound says nothing about p99, and neither is a hard bound (COMP-47).
                return {"result": "unknown", "reason": "statistic_mismatch",
                        "detail": f"{prop}: consumer bounds {sorted(map(str, st['q']))}, provider bounds {sorted(map(str, st['h']))}"}
        try:
            nq, nh = normalize(q), normalize(h)
            if not sat(nh):
                return {"result": "invalid_provider"}
            missing = sorted({a[0] for a in nq} - {a[0] for a in nh})
            if missing:
                return {"result": "unknown", "reason": "semantic_mapping", "detail": f"provider makes no commitment on {', '.join(missing)}"}
            if entails(nh, nq):
                return {"result": "entailed"}
            return {"result": "not_entailed" if sat(nh + nq) else "contradicts"}
        except MappingError as e:
            return {"result": "unknown", "reason": "semantic_mapping", "detail": str(e)}

    def eval_binding(self, b, stack):
        if b["_id"] in stack:
            return semantic("UNRESOLVED", reason="circular_assumptions")
        stack = stack + [b["_id"]]
        ckind, cm, ciface, celem = self._resolve(b["consumer"])
        _, pm, iface, g = self._resolve(b["provider"])
        hypothetical = False
        if not self.accepted_elem(pm, iface["id"]):
            if self.mode == "baseline":
                return semantic("UNRESOLVED", reason="provider_not_accepted",
                                detail="baseline evaluation uses accepted commitments only; use candidate mode to explore")
            hypothetical = True
        if iface.get("disclosed", True) is False or g.get("disclosed", True) is False:
            self.limitations.add(f"{b['provider']}: commitment withheld by disclosure policy (COMP-03)")
            return semantic("UNRESOLVED", reason="withheld_by_disclosure")
        cprof, pprof = self.profile_of(celem, ciface), self.profile_of(g, iface)
        ev, err = self.evaluator_for(pprof)
        if err:
            return err
        if cprof != pprof:
            return semantic("UNRESOLVED", reason="profile_mismatch", detail=f"consumer uses {cprof}, provider uses {pprof}; a cross-profile binding needs an explicit mapping (OSIS-0006 §6)")
        if "predicate" not in g:
            return semantic("UNRESOLVED", reason="no_supported_semantics", detail="provider guarantee is natural language")
        if g.get("scope"):
            # A guarantee offered under stated conditions discharges only obligations stated for the same conditions (COMP-48).
            cscope = celem.get("scope") if isinstance(celem.get("scope"), dict) else {}
            differ = sorted(k for k in g["scope"] if k in cscope and cscope[k] != g["scope"][k])
            missing = sorted(k for k in g["scope"] if k not in cscope)
            if differ or missing:
                detail = "; ".join(x for x in (
                    f"guarantee holds for {', '.join(f'{k}={g['scope'][k]}' for k in differ)}; obligation is stated for {', '.join(f'{k}={cscope[k]}' for k in differ)}" if differ else "",
                    f"obligation does not state {', '.join(missing)}" if missing else "") if x)
                return semantic("UNRESOLVED", reason="scope_mismatch" if differ else "scope_not_established", detail=detail)
        q = self.qualify(cm, celem["predicate"])
        try:
            h = self.apply_mappings(self.qualify(pm, g["predicate"]), {a["property"] for a in q}, cm["id"])
        except MappingError as e:
            return semantic("UNRESOLVED", reason="semantic_mapping", detail=str(e))
        undefined = self.undefined_properties(q + h)
        if undefined:
            return semantic("UNRESOLVED", reason="undefined_property", detail=f"not defined by the declared vocabulary: {', '.join(sorted(set(undefined)))}")
        r = self.relation(ev, q, h)
        extra = {"evaluator": r.get("evaluator"), "counterexample": r.get("counterexample"), "hypothetical": hypothetical}
        if r["result"] == "invalid_provider":
            return semantic("CONFLICT", kind="inconsistent_commitments", detail="provider guarantee is unsatisfiable; no vacuous entailment")
        if r["result"] == "unknown":
            return semantic("UNRESOLVED", reason=r.get("reason", "semantic_mapping"), detail=r.get("detail"), **extra)
        if r["result"] == "contradicts":
            if ckind == "assumes":
                return semantic("CONFLICT", kind="inconsistent_with_required_environment", detail=r.get("detail"), **extra)
            if b["mode"] == "must_entail":
                return semantic("CONFLICT", kind="inconsistent_commitments", detail=r.get("detail"), **extra)
            return semantic("NOT_ESTABLISHED", reason="provider_contradicts_obligation", detail=r.get("detail"), **extra)
        if r["result"] == "not_entailed":
            if b["mode"] == "must_entail":
                return semantic("CONFLICT", kind="failed_entailment", detail=r.get("detail") or "provider guarantee is consistent with, but does not entail, the obligation", **extra)
            return semantic("NOT_ESTABLISHED", reason="not_entailed", detail=r.get("detail"), **extra)
        f = self.discharge(pm, iface, g, stack, hypothetical)
        if r.get("evaluator"):
            f["evaluator"] = r["evaluator"]
        return f

    def context_fact(self, m, assumption):
        """Compare an assumption with the evaluation context (OSIS-0002 §8.2, COMP-49).

        Returns 'contradicted' if any context fact makes the assumption false, 'established' if every property
        it constrains is given by a context key the evaluation policy trusts and the facts entail it, else None.
        A fact may only weaken reliance unless trusted; it never needs trust to contradict.
        """
        context = self.inp.get("context") or {}
        pred = assumption.get("predicate")
        if not pred or self.profile_of(assumption) != SCALAR or not context:
            return None
        facts, keys = [], set()
        for a in pred:
            for key in (a["property"], self.qualify(m, [a])[0]["property"]):
                if key in context:
                    facts.append(dict(context_quantity(context[key]), property=a["property"], op="eq"))
                    keys.add(key)
                    break
        if not facts:
            return None
        try:
            nf, na = normalize(facts), normalize(pred)
            if not sat(nf + na):
                return "contradicted"
            covered = {f["property"] for f in facts} >= {a["property"] for a in pred}
            if covered and keys <= self.trusted_context and entails(nf, na):
                return "established"
        except MappingError as e:
            self.limitations.add(f"context could not be compared with assumption {assumption.get('id')}: {e}")
        return None

    def discharge(self, pm, iface, g, stack, hypothetical=False):
        """Standing of a guarantee given its 'when' assumptions: ESTABLISHED, CONDITIONAL, NOT_ESTABLISHED or UNRESOLVED."""
        conditions, contradicted, undischarged, circular, by_context = [], [], [], False, []
        for aid in g.get("when", []):
            aref = f"{self.mref(pm)}#{iface['id']}/{aid}"
            assumption = self._resolve(aref)[3]
            if not iface.get("disclosed", True) or not assumption.get("disclosed", True):
                return semantic("UNRESOLVED", reason="withheld_by_disclosure")
            fact = self.context_fact(pm, assumption)
            if fact == "contradicted":
                contradicted.append(aref)
                by_context.append(aref)
                continue
            ab = self.bindings.get(aref)
            if ab is None and fact == "established":
                continue
            if ab is not None:
                r = self.eval_binding(ab, stack)
                hypothetical = hypothetical or r.get("hypothetical", False)
                if r["status"] == "ESTABLISHED":
                    continue
                if r["status"] == "CONDITIONAL":
                    conditions += r["conditions"]
                elif r["status"] == "CONFLICT":
                    contradicted.append(aref)
                else:
                    undischarged.append(aref)
                    circular = circular or r.get("reason") == "circular_assumptions"
            elif assumption.get("external"):
                conditions.append(aref)
            else:
                undischarged.append(aref)
        if contradicted:
            return semantic("NOT_ESTABLISHED", reason="assumption_contradicted", assumptions=sorted(contradicted),
                            contradicted_by_context=sorted(by_context), hypothetical=hypothetical)
        if undischarged:
            return semantic("UNRESOLVED", reason="circular_assumptions" if circular else "assumption_undischarged",
                            assumptions=sorted(undischarged), hypothetical=hypothetical)
        if conditions:
            return semantic("CONDITIONAL", conditions=sorted(set(conditions)), hypothetical=hypothetical)
        return semantic("ESTABLISHED", hypothetical=hypothetical)

    def eval_aggregate(self, m, s):
        """An obligation over several guarantees, evaluated by an extension's aggregation rule (COMP-24)."""
        ev, err = self.evaluator_for(s.get("profile", SCALAR))
        if err:
            return err
        if ev == "scalar" or not hasattr(ev, "aggregate"):
            return semantic("UNRESOLVED", reason="aggregation_not_defined", detail="the scalar profile defines no aggregation rule (COMP-24)")
        inputs, conditions, depends, hypothetical = [], [], {}, False
        for gref in s["aggregate"]["of"]:
            _, pm, iface, g = self._resolve(gref)
            if not iface.get("disclosed", True) or not g.get("disclosed", True):
                self.limitations.add(f"{gref}: commitment withheld by disclosure policy (COMP-30)")
                depends[gref] = "UNRESOLVED: withheld_by_disclosure"
                continue
            if not self.accepted_elem(pm, iface["id"]):
                if self.mode == "baseline":
                    depends[gref] = "UNRESOLVED: provider_not_accepted"
                    continue
                hypothetical = True
            st = self.discharge(pm, iface, g, [], hypothetical)
            depends[gref] = st["status"] if st["status"] in ("ESTABLISHED", "CONDITIONAL") else f"{st['status']}: {st.get('reason')}"
            hypothetical = hypothetical or st.get("hypothetical", False)
            conditions += st.get("conditions", [])
            inputs.append((gref, self.qualify(pm, g.get("predicate", []))))
        info = {"evaluator": {"id": ev.ID, "version": ev.VERSION, "profile": ev.PROFILE}, "depends_on": depends, "hypothetical": hypothetical}
        if any(v not in ("ESTABLISHED", "CONDITIONAL") for v in depends.values()):
            return semantic("NOT_ESTABLISHED", reason="dependent_result_not_established",
                            detail="an aggregated guarantee is not established in this snapshot", **info)
        try:
            r = ev.aggregate(s["aggregate"]["rule"], self.qualify(m, s["predicate"]), inputs, _quantity, s["aggregate"].get("property"))
        except MappingError as e:
            return semantic("UNRESOLVED", reason="semantic_mapping", detail=str(e), **info)
        if r.get("notes"):
            info["profile_assumptions"] = r["notes"]
        if r["result"] == "entailed":
            return semantic("CONDITIONAL", conditions=sorted(set(conditions)), detail=r.get("detail"), **info) if conditions \
                else semantic("ESTABLISHED", detail=r.get("detail"), **info)
        if r["result"] == "contradicts":
            return semantic("CONFLICT", kind="budget_exceeded", detail=r.get("detail"), **info)
        if r["result"] == "not_entailed":
            return semantic("NOT_ESTABLISHED", reason="not_entailed", detail=r.get("detail"), **info)
        return semantic("UNRESOLVED", reason=r.get("reason", "aggregation_not_defined"), detail=r.get("detail"), **info)

    # ---- obligations
    def collect(self):
        obligations, pending, requests = [], [], []
        for (mid, rev), m in self.modules.items():
            domain = self.domains.get(mid, {mid})
            for s in m.get("statements", []):
                if s.get("force", "mandatory") != "mandatory" or s.get("type") not in OBLIGATION_TYPES:
                    continue
                ref = f"{mid}@{rev}#{s['id']}"
                if s.get("subject", mid) not in domain:
                    requests.append(ref)
                elif self.accepted_elem(m, s["id"]):
                    obligations.append(("statement", ref, m, s, False))
                else:
                    pending.append(ref)
                    if self.mode == "candidate":
                        obligations.append(("statement", ref, m, s, True))
        for cref in self.bindings:
            kind, m, iface, a = self._resolve(cref)
            if kind == "assumes":
                if self.accepted_elem(m, iface["id"]):
                    obligations.append(("assumption", cref, m, a, False))
                else:
                    pending.append(cref)
                    if self.mode == "candidate":
                        obligations.append(("assumption", cref, m, a, True))
        return obligations, sorted(set(pending)), sorted(set(requests))

    def applicability(self, s):
        variant = self.inp.get("variant") or {}
        for k, v in (s.get("applies_when") or {}).items():
            if k not in variant:
                return "unknown"
            if variant[k] != v:
                return False
        return True

    def waiver(self, ref, m):
        """A Waiver applies only if complete, authorized, unexpired and in scope (FND-22)."""
        context = self.inp.get("context") or {}
        for w in self.inp.get("waivers", []):
            if w.get("obligation") != ref:
                continue
            if w.get("approved_by") not in self.authority.get(m["id"], set()):
                self.limitations.add(f"waiver for {ref} ignored: approver lacks resolved authority (FND-22)")
                continue
            if not w.get("rationale"):
                self.limitations.add(f"waiver for {ref} ignored: no rationale (FND-22)")
                continue
            scope = w.get("scope")
            if not w.get("universal"):
                if not scope:
                    self.limitations.add(f"waiver for {ref} ignored: no scope and not declared universal (FND-22)")
                    continue
                if not all(k in context and context[k] == v for k, v in scope.items()):
                    self.limitations.add(f"waiver for {ref} not applied: its scope {json.dumps(scope, sort_keys=True)} does not match the evaluation context (FND-22)")
                    continue
            expires = parse_time(w.get("expires"))
            if expires is None:
                self.limitations.add(f"waiver for {ref} ignored: no expiry (FND-22)")
            elif self.time is not None and self.time < expires:
                return w
        return None

    def eval_contract(self, kind, ref, s):
        if kind == "statement":
            if s.get("aggregate"):
                return self.eval_aggregate(self._resolve(ref)[1], s)
            ev, err = self.evaluator_for(s.get("profile", SCALAR))
            if err:
                return err
            if ev == "scalar":
                try:
                    if not sat(normalize(s["predicate"])):
                        return semantic("CONFLICT", kind="inconsistent_commitments", detail="the obligation is internally inconsistent")
                except MappingError as e:
                    return semantic("UNRESOLVED", reason="semantic_mapping", detail=str(e))
        b = self.bindings.get(ref)
        if b is None:
            return semantic("UNRESOLVED", reason="missing_binding")
        return self.eval_binding(b, [])

    @staticmethod
    def scopes_overlap(a, b):
        """Two statement scopes can hold at once unless both are condition maps that disagree on a shared key."""
        if not isinstance(a, dict) or not isinstance(b, dict):
            return True
        return all(a[k] == b[k] for k in set(a) & set(b))

    def policy_contradictions(self, obligations, findings):
        """Mandatory obligations on one subject that cannot hold together are in CONFLICT (OSIS-0002 §11.2, COMP-46).

        Pairwise-compatible bindings do not make jointly contradictory obligations compatible. Statements are
        grouped by subject; two statements are compared when their scopes can hold at the same time.
        """
        groups = {}
        for kind, ref, m, s, _ in obligations:
            if kind == "statement" and s.get("type") in OBLIGATION_TYPES and ref in findings and "predicate" in s \
                    and s.get("profile", SCALAR) == SCALAR and not s.get("aggregate"):
                groups.setdefault(s.get("subject", m["id"]), []).append((ref, m, s))
        for group in groups.values():
            if len(group) < 2:
                continue
            for ref, m, s in group:
                peers = [(r, pm, ps) for r, pm, ps in group if self.scopes_overlap(s.get("scope"), ps.get("scope"))]
                if len(peers) < 2:
                    continue
                try:
                    atoms = [(r, a) for r, _, ps in peers for a in normalize(ps["predicate"])]
                    domains = conjunction([a for _, a in atoms])
                except MappingError:
                    continue
                for prop, dom in domains.items():
                    if dom.satisfiable():
                        continue
                    involved = sorted({r for r, a in atoms if a[0] == prop})
                    if len(involved) < 2 or ref not in involved:
                        continue
                    others = [r for r in involved if r != ref]
                    modules = {parse_ref(r)[0] for r in involved}
                    owners = sorted({p for r, pm, _ in peers if r in involved for p in self.authority.get(pm["id"], set())})
                    if len(modules) == 1:
                        findings[ref] = semantic("CONFLICT", kind="inconsistent_commitments", conflicts_with=others, authorities=owners,
                                                 detail=f"jointly unsatisfiable on {prop}")
                    else:
                        findings[ref] = semantic("CONFLICT", kind="policy_contradiction", conflicts_with=others, authorities=owners)
                    break

    def shared_reliance(self):
        """Guarantees that discharge several obligations. The scalar profile does not model shared capacity (COMP-50)."""
        users = {}
        for cref, b in self.bindings.items():
            users.setdefault(b["provider"], []).append(cref)
        return {p: sorted(c) for p, c in sorted(users.items()) if len(c) > 1}

    def aggregate(self, refs, findings, pending):
        if any(r in pending for r in refs) and self.mode == "baseline":
            self.limitations.add("evaluation scope includes pending statements; they do not govern a baseline evaluation")
            return "UNKNOWN", []
        fs = [findings[r] for r in refs if r in findings]
        if not fs:
            return "NO_APPLICABLE_OBLIGATIONS", []
        statuses = {f["status"] for f in fs}
        if "CONFLICT" in statuses:
            return "INCOMPATIBLE", []
        if statuses & {"NOT_ESTABLISHED", "UNRESOLVED"}:
            return "UNKNOWN", []
        conditions = sorted({c for f in fs if f["status"] == "CONDITIONAL" for c in f["conditions"]})
        if conditions:
            atoms = []
            for c in conditions:
                elem = self._resolve(c)[3]
                pred = elem.get("predicate") if self.profile_of(elem) == SCALAR else None
                if pred is None:
                    self.limitations.add(f"retained condition {c} has no supported predicate; joint satisfiability not checked")
                else:
                    atoms += normalize(pred)
            try:
                if not sat(atoms):
                    return "INCOMPATIBLE", ["unsatisfiable_conditions"]
            except MappingError:
                return "UNKNOWN", []
            return "CONDITIONAL", []
        return "COMPATIBLE", []

    # ---- assurance: evidence applicability (claim, method, scope, conflicts, staleness)
    @staticmethod
    def numeric_verdict(e, criterion):
        """Compare an evidence interval with the verification threshold in the obligation's direction (COMP-44).

        'gte'/'gt': higher is better. 'lte'/'lt': lower is better. Without a direction no verdict is drawn.
        """
        if "threshold" not in criterion or not ("lower" in e or "upper" in e):
            return None
        op = criterion.get("_op")
        if op is None:
            return "undetermined"
        t = Fraction(str(criterion["threshold"]))
        lo = Fraction(str(e["lower"])) if "lower" in e else None
        hi = Fraction(str(e["upper"])) if "upper" in e else None
        if lo is not None and hi is not None and lo > hi:
            return "malformed"
        if op in ("gte", "gt"):
            supports = lo is not None and (lo >= t if op == "gte" else lo > t)
            contradicts = hi is not None and (hi < t if op == "gte" else hi <= t)
        else:
            supports = hi is not None and (hi <= t if op == "lte" else hi < t)
            contradicts = lo is not None and (lo > t if op == "lte" else lo >= t)
        return "supports" if supports else "contradicts" if contradicts else "inconclusive"

    def assess(self, claim, criterion):
        context = self.inp.get("context") or {}
        items = [e for e in self.inp.get("evidence", []) if e.get("claim") == claim]
        if not items:
            return {"status": "NOT_ASSESSED", "reason": "no_evidence", "claim_type": "assurance"}
        reasons, applicable = [], []
        for e in items:
            if criterion.get("method") and e.get("method") != criterion["method"]:
                reasons.append("method_mismatch")
            elif not e.get("universal") and not e.get("scope"):
                # An absent or empty scope is not a universal scope (COMP-41, A27).
                reasons.append("scope_missing")
            elif not e.get("universal") and not all(k in context and context[k] == v for k, v in e["scope"].items()):
                reasons.append("evidence_out_of_scope")
            else:
                applicable.append(e)
        if not applicable:
            order = ["method_mismatch", "scope_missing", "evidence_out_of_scope"]
            return {"status": "NOT_ASSESSED", "reason": min(reasons, key=order.index), "claim_type": "assurance"}
        if any(e.get("stale") for e in applicable):
            return {"status": "STALE", "claim_type": "assurance"}
        verdicts, notes = set(), set()
        for e in applicable:
            numeric = self.numeric_verdict(e, criterion)
            declared = e.get("result") if e.get("result") in ("supports", "contradicts") else None
            if numeric == "undetermined":
                notes.add("direction_undetermined")
                numeric = None
            if numeric == "malformed":
                notes.add("interval_malformed")
                verdicts.add("inconclusive")
                continue
            if declared and numeric in ("supports", "contradicts") and declared != numeric:
                # A record whose stated result disagrees with its own figures cannot support anything (COMP-45).
                notes.add("evidence_internally_inconsistent")
                verdicts |= {"supports", "contradicts"}
            elif declared:
                verdicts.add(declared)
            elif numeric:
                verdicts.add(numeric)
            else:
                verdicts.add("inconclusive")
        if {"supports", "contradicts"} <= verdicts:
            status = "CONFLICTING"
        elif "contradicts" in verdicts:
            status = "CONTRADICTED"
        elif verdicts == {"supports"}:
            status = "SUPPORTED"
        else:
            status = "INCONCLUSIVE"
        out = {"status": status, "claim_type": "assurance", "evidence_used": len(applicable)}
        if notes:
            out["notes"] = sorted(notes)
        untargeted = sum(1 for e in applicable if not e.get("target"))
        if untargeted:
            out["targets_unidentified"] = untargeted  # FND-09: the implementation or model tested
        return out

    @staticmethod
    def verification_direction(s):
        """The comparison an evidence threshold is judged by: declared, or taken from a single-bound predicate."""
        v = s.get("verification") or {}
        declared = {"at_least": "gte", "at_most": "lte"}.get(v.get("direction"))
        bounds = [a.get("op") for a in s.get("predicate") or [] if a.get("op") in ("lt", "lte", "gt", "gte")]
        from_predicate = bounds[0] if len(bounds) == 1 and len(s.get("predicate") or []) == 1 else None
        if declared and from_predicate:
            same_side = (declared == "gte") == (from_predicate in ("gte", "gt"))
            return from_predicate if same_side else None
        return declared or from_predicate

    def assurance(self):
        claims = {}
        for m in self.modules.values():
            for s in m.get("statements", []):
                if "verification" in s or s.get("route") == "evidence":
                    crit = dict(s.get("verification") or {})
                    crit["_op"] = self.verification_direction(s)
                    claims[f"{self.mref(m)}#{s['id']}"] = crit
        for e in self.inp.get("evidence", []):
            claims.setdefault(e.get("claim"), {})
        return {c: self.assess(c, crit) for c, crit in sorted(claims.items())}

    def review_outcome(self, ref):
        """A review-route obligation takes its outcome from admitted attestations, which can accept or reject (FND-31)."""
        admitted = [a for a in self.inp.get("attestations", [])
                    if a.get("claim") == ref and a.get("claim_type") == "semantic" and a.get("by") in self.attesting]
        rejections = [a for a in admitted if a.get("verdict") == "rejects"]
        if rejections:
            return {"outcome": "REJECTED", "basis": rejections[0].get("basis", "human_attested"),
                    "rejected_by": sorted({a["by"] for a in rejections}), "policy_admitted": True}
        for a in admitted:
            if a.get("verdict") == "accepts":
                return {"outcome": "ESTABLISHED", "basis": a.get("basis", "human_attested"), "attested_by": a["by"], "policy_admitted": True}
        return {"outcome": "AWAITING_REVIEW"}

    def governance(self):
        out = {}
        dispositions = {d["claim"]: {"disposition": d["disposition"], "by": d.get("by"), "claim_type": "governance"}
                        for d in self.inp.get("governance", [])}
        if dispositions:
            out["dispositions"] = dispositions
        results = {}
        delegations = (self.inp.get("trust_registry") or {}).get("delegations", {})
        for cs in self.inp.get("changesets", []):
            authors = list(cs.get("authored_by") or [])
            acceptors = list(cs.get("accepted_by") or [])
            author = authors[-1] if authors else None
            acceptor = acceptors[-1] if acceptors else None
            delegated = cs.get("delegated_authority")
            mid, rev, _ = parse_ref(cs["target"] + "#_")
            grant = delegations.get(mid, {}).get(delegated) if delegated else None
            if isinstance(grant, list):
                grant = {"principals": grant, "permits": ["descriptive_only"]}
            by_delegation = bool(grant) and acceptor in grant.get("principals", []) and acceptor not in self.authority.get(mid, set())
            if acceptor is None:
                results[cs["id"]] = "pending"
            elif author == acceptor and not self.allow_self_acceptance:
                results[cs["id"]] = "rejected: same_root_principal"
            elif set(acceptors) & set(authors) and not self.allow_self_acceptance:
                # Anyone in the authoring chain is an author: an agent cannot accept what it helped write (FND-29).
                results[cs["id"]] = "rejected: author_in_accepting_chain"
            elif acceptor not in self.authority.get(mid, set()) and not by_delegation:
                results[cs["id"]] = "rejected: no_authority"
            else:
                candidate = cs.get("candidate_module")
                base = self.modules.get((mid, rev))
                if not candidate or not cs.get("reviewed_digest"):
                    results[cs["id"]] = "authorized_unbound"
                elif candidate.get("id") != mid or str(candidate.get("revision")) == rev:
                    results[cs["id"]] = "rejected: invalid_candidate_identity"
                elif cs["reviewed_digest"] != module_digest(candidate):
                    results[cs["id"]] = "rejected: reviewed_digest_mismatch"
                elif by_delegation and "commitments" not in grant.get("permits", []) and \
                        (base is None or commitment_content(base) != commitment_content(candidate)):
                    # A delegation names what it permits; a change to commitments needs a grant that says so (FND-29).
                    results[cs["id"]] = "rejected: exceeds_delegated_authority"
                else:
                    results[cs["id"]] = "reviewed_candidate"
        if results:
            out["changesets"] = results
        if self.rejected_acceptance:
            out["rejected_acceptance_records"] = self.rejected_acceptance
        if self.unbound_acceptance:
            out["acceptance_not_bound_to_content"] = sorted(self.unbound_acceptance)
        return out

    def run(self):
        obligations, pending, requests = self.collect()
        findings, routed, excluded, waived = {}, {}, {}, []
        assurance = self.assurance()
        for kind, ref, m, s, is_pending in obligations:
            if kind == "statement":
                app = self.applicability(s)
                if app is False:
                    excluded[ref] = "NOT_APPLICABLE"
                    continue
            if self.waiver(ref, m) is not None:
                excluded[ref] = "WAIVED"
                waived.append(ref)
                continue
            route = self.route(s) if kind == "statement" else "contract"
            if kind == "statement" and "scope" not in s:
                result = semantic("UNRESOLVED", reason="unscoped")  # FND-24
                if route == "contract":
                    findings[ref] = result
                routed[ref] = {"route": route, "outcome": "UNRESOLVED", "reason": "unscoped"}
                continue
            if kind == "statement" and app == "unknown":
                findings[ref] = semantic("UNRESOLVED", reason="applicability_unknown")
                routed[ref] = {"route": route, "outcome": "UNRESOLVED", "reason": "applicability_unknown"}
                continue
            if route == "contract":
                f = self.eval_contract(kind, ref, s)
                if is_pending:
                    f["hypothetical"] = True
                findings[ref] = f
                routed[ref] = {"route": "contract", "outcome": f["status"]}
            elif route == "evidence":
                a = assurance.get(ref) or {"status": "NOT_ASSESSED", "reason": "no_evidence"}
                routed[ref] = {"route": "evidence", "outcome": a["status"], **({"reason": a["reason"]} if "reason" in a else {})}
            else:
                routed[ref] = {"route": "review", **self.review_outcome(ref)}
        self.policy_contradictions(obligations, findings)
        for ref, f in findings.items():
            routed[ref]["outcome"] = f["status"]
        contract_refs = sorted(findings)
        scope = self.inp.get("evaluation_scope") or contract_refs
        scoped, conflicts = self.aggregate(scope, findings, pending)
        system, _ = self.aggregate(contract_refs, findings, pending if self.inp.get("evaluation_scope") is None else [])
        satisfied = {"ESTABLISHED", "SUPPORTED"}
        open_items = sorted(r for r, o in routed.items() if o["outcome"] not in satisfied | {"CONDITIONAL"})
        if system == "INCOMPATIBLE" or any(o["outcome"] in ("CONFLICT", "CONTRADICTED", "REJECTED") for o in routed.values()):
            engineering = "CONFLICT"
        elif open_items:
            engineering = "OPEN"
        elif any(o["outcome"] == "CONDITIONAL" for o in routed.values()):
            engineering = "CONDITIONAL"
        else:
            engineering = "SATISFIED" if routed else "NO_APPLICABLE_OBLIGATIONS"
        reliance_assurance = {}
        for cref, binding in sorted(self.bindings.items()):
            provider = binding['provider']
            if provider in assurance and assurance[provider]['status'] in ('CONTRADICTED','CONFLICTING','STALE'):
                reliance_assurance[cref] = {"provider": provider, "status": assurance[provider]['status']}
        if engineering == "SATISFIED" and reliance_assurance:
            engineering = "OPEN"
        evaluator_environment = {p: {"id": e.ID, "version": e.VERSION} for p,e in sorted(self.evaluators.items()) if p in self.admitted}
        snapshot_id = digest({k: v for k, v in self.inp.items() if k not in ("task", "findings_log")})
        reproducible = self.admitted <= set(self.evaluators)
        for m in self.modules.values():
            if m.get("pinnable") is False:
                reproducible = False
                self.limitations.add(f"{self.mref(m)}: provider identity cannot be pinned; no reproducibility claim (COMP-05)")
        return {
            "status": "EVALUATED", "operation": "compose", "engine": VERSION, "profile": SCALAR,
            "mode": self.mode, "determinism_class": "deterministic",
            "snapshot": snapshot_id,
            "evaluation_identity": digest({"snapshot": snapshot_id, "engine": VERSION, "evaluators": evaluator_environment}),
            "evaluator_environment": evaluator_environment,
            "reliance_assurance": reliance_assurance,
            "intent_maturity": {"blocking_questions": sorted(f"{self.mref(m)}#{q['id']}" for m in self.modules.values() for q in m.get('statements',[]) if q.get('type') == 'question' and q.get('blocking') and q.get('elaboration') != 'committed')},
            "evaluation_time": self.time.isoformat() if self.time else None,
            "scope": sorted(scope),
            "scoped_aggregate": scoped, "system_aggregate": system, "aggregate_conflicts": conflicts,
            "engineering_status": engineering, "open_obligations": open_items,
            "findings": findings, "obligations": routed, "excluded": excluded,
            "pending": pending, "requests": requests, "waivers_applied": sorted(waived),
            "advisory": sorted(self.inp.get("advisory", []), key=lambda a: json.dumps(a, sort_keys=True)),
            "assurance": assurance, "governance": self.governance(),
            "shared_reliance": {"guarantees": self.shared_reliance(),
                                "note": "each obligation is checked against the guarantee independently; shared capacity is not modelled (OSIS-0002 §10.2)"}
            if self.shared_reliance() else {},
            "limitations": sorted(self.limitations), "reproducible": reproducible,
        }


def evaluate(inp, evaluators=None):
    try:
        return Evaluation(inp, evaluators).run()
    except InvalidInput as e:
        return {"status": "INVALID_INPUT", "operation": "compose", "engine": VERSION, "errors": e.errors}


# =========================================================================== projection (OSIS-0003)

def project(inp, task=None, evaluators=None):
    task = task or inp.get("task") or {}
    try:
        ev = Evaluation(inp, evaluators)
    except InvalidInput as e:
        return {"status": "INVALID_INPUT", "operation": "project", "engine": VERSION, "errors": e.errors}
    report = ev.run()
    subjects = set(task.get("subjects", []))
    unknown = sorted(s for s in subjects if s not in {m for m, _ in ev.modules})
    if not subjects or unknown:
        return {"status": "INVALID_INPUT", "operation": "project", "engine": VERSION,
                "errors": [f"task subject {s!r} is not a module in the snapshot" for s in unknown] or ["task names no subjects"]}

    def entry(ref, kind, m, elem, extra=None):
        e = {"ref": ref, "type": elem.get("type", kind), "force": elem.get("force", "mandatory" if kind != "statement" or elem.get("type") in OBLIGATION_TYPES else "informational")}
        for k in ("scope", "predicate", "text", "route", "enforcement", "subject", "profile", "elaboration", "addressed_by",
                  "concern", "blocking", "viewpoint", "origin", "knowledge_source"):
            if k in elem:
                e[k] = elem[k]
        e["authority"] = sorted(ev.authority.get(m["id"], set()))
        if extra:
            e.update(extra)
        return e

    governing, pending, non_goals, relied_on, depends_on, policies = [], [], [], [], [], []
    concerns, questions, knowledge = [], [], []
    for (mid, rev), m in sorted(ev.modules.items()):
        mref = ev.mref(m)
        for s in m.get("statements", []):
            ref = f"{mref}#{s['id']}"
            if mid in subjects:
                if s.get("type") == "non_goal":
                    non_goals.append(entry(ref, "statement", m, s))
                elif s.get("type") == "concern":
                    concerns.append(entry(ref, "statement", m, s, {"force": "informational"}))
                elif s.get("type") == "question":
                    questions.append(entry(ref, "statement", m, s, {"force": "informational"}))
                elif ref in report["requests"]:
                    continue
                elif s.get("origin") == "domain_knowledge" and s.get("force", "mandatory") != "mandatory":
                    # Domain knowledge informs; it does not govern until accepted as a commitment (FND-25).
                    knowledge.append(entry(ref, "statement", m, s, {"governing": False}))
                elif ev.accepted_elem(m, s["id"]):
                    governing.append(entry(ref, "statement", m, s))
                else:
                    pending.append(entry(ref, "statement", m, s, {"standing": "pending", "governing": False}))
            elif s.get("subject") in subjects and s.get("type") in OBLIGATION_TYPES and ref in report["obligations"]:
                policies.append(entry(ref, "statement", m, s, {"applies_to": s["subject"]}))
            elif s.get("subject") in subjects and s.get("type") in OBLIGATION_TYPES and report["excluded"].get(ref) == "WAIVED":
                # A waived policy is still part of the picture: the recipient must see what is relaxed, by whom and until when (PRJ-17).
                policies.append(entry(ref, "statement", m, s, {"applies_to": s["subject"], "standing": "waived"}))
    for cref, b in sorted(ev.bindings.items()):
        cmod = parse_ref(cref)[0]
        pmod = parse_ref(b["provider"])[0]
        _, pm, iface, g = ev._resolve(b["provider"])
        if cmod in subjects:
            assumptions = [f"{ev.mref(pm)}#{iface['id']}/{a}" for a in g.get("when", [])]
            visible = iface.get("disclosed", True) and g.get("disclosed", True)
            depends_on.append({"consumer": cref, "provider": b["provider"], "mode": b["mode"],
                               "guarantee": g.get("predicate", g.get("text")) if visible else None, "provider_assumptions": assumptions if visible else [],
                               "provider_authority": sorted(ev.authority.get(pmod, set()))})
        if pmod in subjects:
            relied_on.append({"provider": b["provider"], "relied_on_by": cref,
                              "note": "changing this guarantee affects this consumer"})
    for (mid, rev), m in sorted(ev.modules.items()):
        for s in m.get("statements", []):
            for gref in (s.get("aggregate") or {}).get("of", []):
                if parse_ref(gref)[0] in subjects:
                    relied_on.append({"provider": gref, "relied_on_by": f"{ev.mref(m)}#{s['id']}",
                                      "note": f"aggregated by {s['aggregate']['rule']}; changing this guarantee changes the aggregate"})
    waived_refs = set(report["waivers_applied"])
    waivers_applying = []
    for w in inp.get("waivers", []):
        if w.get("obligation") in waived_refs and (parse_ref(w["obligation"])[0] in subjects or
                                                   any(p["ref"] == w["obligation"] for p in policies)):
            waivers_applying.append({k: w[k] for k in ("obligation", "approved_by", "expires", "scope", "universal", "rationale",
                                                       "compensating_controls") if k in w})
    for g in governing:
        if g["ref"] in waived_refs:
            g["standing"] = "waived"
    mandatory = [g for g in governing if g["force"] == "mandatory"]
    budget = (task.get("budget") or {}).get("max_statements")
    omitted = []
    if budget is not None and len(governing) > budget:
        keep = sorted(mandatory, key=lambda e: e["ref"])[:budget]
        keep += sorted([g for g in governing if g not in mandatory], key=lambda e: e["ref"])[:max(0, budget - len(keep))]
        omitted = sorted(g["ref"] for g in mandatory if g not in keep)
        governing = [g for g in governing if g in keep]
    projected_refs = {g["ref"] for g in governing + policies} | {d["consumer"] for d in depends_on} | \
                     {d["provider"] for d in depends_on} | {a for d in depends_on for a in d["provider_assumptions"]}
    # Traverse explicit dependency edges in both directions for local interfaces and
    # their counterpart commitments. This is declared-graph closure, not inferred relevance.
    closure = set(projected_refs)
    for (mid, rev), m in ev.modules.items():
        if mid in subjects:
            closure.update(f"{ev.mref(m)}#{i['id']}/{e['id']}" for i in m.get('interfaces',[]) for k in ('assumes','guarantees') for e in i.get(k,[]))
    closure.update(x['relied_on_by'] for x in relied_on)
    closure.update(x['provider'] for x in relied_on)
    while True:
        before = set(closure)
        for c,b in ev.bindings.items():
            if c in closure or b['provider'] in closure:
                closure.update((c,b['provider']))
        for r in list(closure):
            resolved = ev._resolve(r)
            if resolved:
                kind,m,i,e = resolved
                if kind == 'guarantees':
                    closure.update(f"{ev.mref(m)}#{i['id']}/{a}" for a in e.get('when',[]))
                closure.update((e.get('aggregate') or {}).get('of',[]))
        if before == closure: break
    closure_entries, withheld = [], []
    for r in sorted(closure):
        resolved = ev._resolve(r)
        if not resolved: continue
        kind,m,i,e = resolved
        if (i and not i.get('disclosed',True)) or not e.get('disclosed',True):
            withheld.append(r); continue
        # Never smuggle budget-omitted local mandatory statements back in via closure.
        if r in omitted: continue
        accepted = ev.accepted_elem(m, i['id'] if i else e['id'])
        closure_entries.append(entry(r,kind,m,e,{"standing":"accepted" if accepted else "pending", "governing": bool(accepted and r in report['obligations'] and m['id'] in subjects and r not in report['requests'])}))
    carried = []
    for f in inp.get("findings_log", []):
        related = set(f.get("related", []))
        if related & projected_refs or set(f.get("subjects", [])) & subjects:
            carried.append({k: f[k] for k in ("id", "status", "divergence", "summary", "related", "observation",
                                              "candidate_resolutions", "resolution", "recorded_by", "source_snapshot") if k in f})
    current = {r: o for r, o in report["obligations"].items() if r in projected_refs}
    # Shared engineering properties: commitments elsewhere that constrain a property the subjects also use.
    # They are context for impact, not governing commitments of the subjects (PRJ-12).
    subject_props = set()
    for (mid, rev), m in ev.modules.items():
        if mid in subjects:
            elems = list(m.get("statements", [])) + [e for i in m.get("interfaces", []) for k in ("assumes", "guarantees") for e in i.get(k, [])]
            subject_props |= {a["property"] for e in elems for a in ev.qualify(m, e.get("predicate") if isinstance(e.get("predicate"), list) else [])}
    shared = []
    for (mid, rev), m in sorted(ev.modules.items()):
        if mid in subjects:
            continue
        mref = ev.mref(m)
        cands = [(f"{mref}#{s['id']}", s) for s in m.get("statements", [])] + \
                [(f"{mref}#{i['id']}/{e['id']}", e) for i in m.get("interfaces", []) for k in ("assumes", "guarantees") for e in i.get(k, [])]
        for ref, e in cands:
            props = sorted({a["property"] for a in ev.qualify(m, e.get("predicate") or [])} & subject_props)
            resolved = ev._resolve(ref)
            if resolved and ((resolved[2] and not resolved[2].get('disclosed',True)) or not e.get('disclosed',True)):
                continue
            if props and ref not in projected_refs:
                shared.append({"ref": ref, "properties": props, "authority": sorted(ev.authority.get(mid, set())), "governing_for_task": False})
    return {
        "status": "PROJECTED", "operation": "project", "engine": VERSION, "mode": report["mode"],
        "snapshot": report["snapshot"], "evaluation_time": report["evaluation_time"],
        "task": {k: task[k] for k in ("id", "description", "subjects", "viewpoint", "participant_kind") if k in task},
        "evaluation_identity": report["evaluation_identity"],
        "findings_identity": digest(inp.get("findings_log", [])),
        "declared_dependency_context": closure_entries,
        "coverage": {"declared_graph": "partial" if omitted or withheld else "selected_closure", "task_relevance": "not_assessed", "withheld": sorted(withheld), "source_scope": sorted(subjects)},
        "governing": governing, "pending": pending, "non_goals": non_goals,
        "policies_applying": policies, "waivers_applying": waivers_applying, "depends_on": depends_on, "relied_on_by": relied_on,
        "concerns": concerns, "open_questions": [q for q in questions if q.get("elaboration") != "committed"],
        "shared_properties": shared, "domain_knowledge": knowledge,
        "findings": carried, "current_evaluation": current,
        "engineering_status": report["engineering_status"],
        "completeness": "incomplete" if omitted or withheld else "complete", "omitted_mandatory": omitted,
        "permissions": "none: a projection conveys context and grants no tool, resource or approval rights (FND-10)",
        "limitations": report["limitations"],
    }


# =========================================================================== impact (OSIS-0002 §14)

def _refines(old_a, old_g, new_a, new_g):
    try:
        oa, og, na, ng = map(normalize, (old_a, old_g, new_a, new_g))
        if not sat(na + ng):
            return "breaking"
        return "refinement" if entails(oa, na) and entails(oa + ng, og) else "breaking"
    except MappingError:
        return "unknown"


def _obligation_change(old, new):
    """Classify a change to one statement (COMP-51): weakened, strengthened, restated, amended, descriptive."""
    def mandatory(st):
        return st is not None and st.get("type") in OBLIGATION_TYPES and st.get("force", "mandatory") == "mandatory"
    if old is None:
        return "added" if mandatory(new) else None
    if new is None:
        return "removed" if mandatory(old) else None
    if not (mandatory(old) or mandatory(new)):
        return None
    if mandatory(old) != mandatory(new):
        return "weakened" if mandatory(old) else "strengthened"
    for key in ("type", "route", "scope", "applies_when", "subject", "profile", "aggregate", "verification"):
        if old.get(key) != new.get(key):
            return "amended"
    po, pn = old.get("predicate"), new.get("predicate")
    if po is None or pn is None:
        # The text of a natural-language obligation is its meaning; any change to it is unchecked.
        return "amended" if po != pn or old.get("text") != new.get("text") else "descriptive"
    if po == pn:
        return "descriptive"
    if (old.get("profile") or SCALAR) != SCALAR:
        return "amended"
    try:
        o, n = normalize(po), normalize(pn)
        fwd, back = entails(o, n), entails(n, o)
    except MappingError:
        return "amended"
    return "restated" if fwd and back else "weakened" if fwd else "strengthened" if back else "amended"


def _assumption_change(old, new):
    """An assumption is a demand on the environment: requiring less refines, requiring more breaks."""
    if old is None:
        return "breaking" if new.get("predicate") else "unknown"
    if new is None:
        return "refinement"
    if old == new:
        return "unchanged"
    if "predicate" not in old or "predicate" not in new or (old.get("profile") or SCALAR) != SCALAR or (new.get("profile") or SCALAR) != SCALAR:
        return "unknown"
    try:
        return "refinement" if entails(normalize(old["predicate"]), normalize(new["predicate"])) else "breaking"
    except MappingError:
        return "unknown"


def _snapshot_changes(base, candidate):
    """Changes outside module content that change what is required or relied on (COMP-51)."""
    def unrev(ref):
        try:
            mid, _, path = parse_ref(ref)
            return f"{mid}#{path}"
        except (ValueError, TypeError):
            return str(ref)
    out = {}
    bb = {unrev(b["consumer"]): b for b in base.get("bindings", [])}
    cb = {unrev(b["consumer"]): b for b in candidate.get("bindings", [])}
    removed = sorted(k for k in bb if k not in cb)
    added = sorted(k for k in cb if k not in bb)
    changed = sorted(k for k in bb if k in cb and (unrev(bb[k]["provider"]) != unrev(cb[k]["provider"]) or bb[k]["mode"] != cb[k]["mode"]))
    if removed or added or changed:
        out["bindings"] = {k: v for k, v in (("removed", removed), ("added", added), ("changed", changed)) if v}
    key = lambda w: json.dumps({k: v for k, v in w.items()}, sort_keys=True, default=str)
    bw, cw = {key(w): w for w in base.get("waivers", [])}, {key(w): w for w in candidate.get("waivers", [])}
    wadd = sorted(unrev(cw[k]["obligation"]) for k in cw if k not in bw)
    wrem = sorted(unrev(bw[k]["obligation"]) for k in bw if k not in cw)
    if wadd or wrem:
        out["waivers"] = {k: v for k, v in (("added_or_changed", wadd), ("removed", wrem)) if v}
    for section in ("trust_registry", "evaluation_policy", "mappings", "context", "variant"):
        if (base.get(section) or {}) != (candidate.get(section) or {}):
            out[section] = "changed"
    return out


def impact(base, candidate):
    rb, rc = evaluate(base), evaluate(candidate)
    if rb["status"] != "EVALUATED" or rc["status"] != "EVALUATED":
        return {"status": "INVALID_INPUT", "operation": "impact", "engine": VERSION,
                "errors": rb.get("errors", []) + rc.get("errors", [])}
    def by_id(inp):
        return {m["id"]: m for m in inp.get("modules", [])}
    bm, cm = by_id(base), by_id(candidate)
    authority_c = (candidate.get("trust_registry") or {}).get("authority", {})
    authority_b = (base.get("trust_registry") or {}).get("authority", {})
    who = lambda mid: ", ".join(sorted(set(authority_c.get(mid, [])) | set(authority_b.get(mid, [])))) or "unresolved authority"
    rank = {"unchanged": 0, "refinement": 1, "unknown": 2, "breaking": 3}
    modules = {}
    for mid in sorted(set(bm) | set(cm)):
        old, new = bm.get(mid), cm.get(mid)
        if old is None or new is None:
            modules[mid] = {"change": "added" if old is None else "removed"}
            continue
        if old == new:
            continue
        dims = {}
        stmts_old = {s["id"]: s for s in old.get("statements", [])}
        stmts_new = {s["id"]: s for s in new.get("statements", [])}
        changed = sorted(k for k in set(stmts_old) | set(stmts_new) if stmts_old.get(k) != stmts_new.get(k))
        dims["statements"] = {"changed": changed} if changed else "unchanged"
        obligations = {}
        for sid in changed:
            c = _obligation_change(stmts_old.get(sid), stmts_new.get(sid))
            if c and c != "descriptive":
                obligations.setdefault(c, []).append(sid)
        if obligations:
            dims["obligations"] = obligations
        dims["policy"] = "obligation amended" if obligations else "unchanged"
        iface_result, per_guarantee, per_assumption = "unchanged", {}, {}
        io = {i["id"]: i for i in old.get("interfaces", [])}
        inew = {i["id"]: i for i in new.get("interfaces", [])}
        for iid in sorted(set(io) | set(inew)):
            gi_old = {g["id"]: g for g in (io.get(iid) or {}).get("guarantees", [])}
            gi_new = {g["id"]: g for g in (inew.get(iid) or {}).get("guarantees", [])}
            a_old = {a["id"]: a for a in (io.get(iid) or {}).get("assumes", [])}
            a_new = {a["id"]: a for a in (inew.get(iid) or {}).get("assumes", [])}
            for gid in sorted(set(gi_old) | set(gi_new)):
                go, gn = gi_old.get(gid), gi_new.get(gid)
                key = f"{iid}/{gid}"
                if go is None:
                    res = "refinement"
                elif gn is None:
                    res = "breaking"
                elif go == gn and all(a_old.get(w) == a_new.get(w) for w in go.get("when", [])):
                    res = "unchanged"
                elif "predicate" not in go or "predicate" not in gn:
                    res = "unknown"
                elif go.get("scope") != gn.get("scope"):
                    res = "unknown"
                elif any((e.get("profile") or (io.get(iid) or inew.get(iid) or {}).get("profile") or SCALAR) != SCALAR
                         for e in [go, gn] + [x for amap, g in ((a_old, go), (a_new, gn)) for w in g.get("when", []) for x in [amap.get(w) or {}]]):
                    # Refinement is defined here for the scalar profile only; an extension guarantee changed (OSIS-0006 §9).
                    res = "unknown"
                elif any("predicate" not in (amap.get(w) or {}) for amap, g in ((a_old, go), (a_new, gn)) for w in g.get("when", [])) and \
                        sorted((w, (a_old.get(w) or {}).get("text")) for w in go.get("when", []) if "predicate" not in (a_old.get(w) or {})) != \
                        sorted((w, (a_new.get(w) or {}).get("text")) for w in gn.get("when", []) if "predicate" not in (a_new.get(w) or {})):
                    # A precondition in natural language cannot be checked; adding or changing one is not a refinement (COMP-52).
                    res = "unknown"
                else:
                    pa = lambda amap, g: [atom for w in g.get("when", []) for atom in (amap.get(w) or {}).get("predicate", [])]
                    res = _refines(pa(a_old, go), go["predicate"], pa(a_new, gn), gn["predicate"])
                per_guarantee[key] = res
                if rank[res] > rank[iface_result]:
                    iface_result = res
            for aid in sorted(set(a_old) | set(a_new)):
                res = _assumption_change(a_old.get(aid), a_new.get(aid))
                if res != "unchanged":
                    per_assumption[f"{iid}/{aid}"] = res
                    if rank[res] > rank[iface_result]:
                        iface_result = res
        dims["interface"] = {"result": iface_result, "guarantees": per_guarantee}
        if per_assumption:
            dims["interface"]["assumptions"] = per_assumption
        auth_b = set(authority_b.get(mid, []))
        auth_c = set(authority_c.get(mid, []))
        dims["authority"] = "unchanged" if auth_b == auth_c else "changed"
        consumers = sorted(b["consumer"] for b in candidate.get("bindings", []) if parse_ref(b["provider"])[0] == mid)
        modules[mid] = {"revision": f"{old['revision']} -> {new['revision']}", "dimensions": dims, "consumers_affected": consumers}
    changed_status = {}
    for ref in sorted(set(rb["obligations"]) | set(rc["obligations"])):
        a = rb["obligations"].get(ref, {}).get("outcome")
        b = rc["obligations"].get(ref, {}).get("outcome")
        if a != b:
            changed_status[ref] = {"before": a, "after": b}
    snapshot = _snapshot_changes(base, candidate)
    routes = []
    for mid, m in modules.items():
        if "dimensions" not in m:
            routes.append(f"{mid}: module {m['change']}; full review by its authority")
            continue
        d = m["dimensions"]
        ob = d.get("obligations", {})
        weaker = sorted(ob.get("weakened", []) + ob.get("removed", []))
        stronger = sorted(ob.get("strengthened", []) + ob.get("added", []))
        if weaker:
            routes.append(f"{mid}: obligation weakened or removed ({', '.join(weaker)}); review by {who(mid)} and anyone relying on it; not eligible for lightweight review")
        if stronger:
            routes.append(f"{mid}: obligation strengthened or added ({', '.join(stronger)}); review by {who(mid)} and the providers bound to it")
        if ob.get("amended"):
            routes.append(f"{mid}: obligation changed without a checked relation ({', '.join(ob['amended'])}); review by {who(mid)}")
        if ob.get("restated"):
            routes.append(f"{mid}: obligation restated with equivalent meaning ({', '.join(ob['restated'])}); review by {who(mid)}")
        r = d["interface"]["result"]
        if r in ("breaking", "unknown"):
            routes.append(f"{mid}: interface {r}; review by {who(mid)} and the owners of {len(m['consumers_affected'])} consuming binding(s)")
        elif r == "refinement":
            routes.append(f"{mid}: checked interface refinement; review by {who(mid)}")
        elif not ob:
            routes.append(f"{mid}: interface unchanged (checked); review by {who(mid)}; implementation checks still required")
        if d["authority"] == "changed":
            routes.append(f"{mid}: authority changed; review by the previous authority ({', '.join(sorted(authority_b.get(mid, []))) or 'none'})")
    for k in snapshot.get("bindings", {}).get("removed", []) + snapshot.get("bindings", {}).get("changed", []):
        cmid = k.split("#")[0]
        routes.append(f"binding for {k} removed or changed; review by {who(cmid)} (consumer) and the provider's authority")
    for k in snapshot.get("bindings", {}).get("added", []):
        routes.append(f"binding for {k} added; review by {who(k.split('#')[0])}")
    for k in snapshot.get("waivers", {}).get("added_or_changed", []):
        routes.append(f"waiver added or changed for {k}; review by {who(k.split('#')[0])}; record rationale, scope and expiry")
    for k in snapshot.get("waivers", {}).get("removed", []):
        routes.append(f"waiver removed for {k}; the obligation applies again")
    for section in ("trust_registry", "evaluation_policy", "mappings"):
        if snapshot.get(section) == "changed":
            routes.append(f"{section.replace('_', ' ')} changed; review by whoever governs it, outside these modules")
    return {"status": "CLASSIFIED", "operation": "impact", "engine": VERSION,
            "base_snapshot": rb["snapshot"], "candidate_snapshot": rc["snapshot"],
            "modules": modules, "snapshot_changes": snapshot, "obligation_changes": changed_status,
            "engineering_status": {"before": rb["engineering_status"], "after": rc["engineering_status"]},
            "review_routing": routes,
            "note": "Impact on declared intent only. Unchanged intent does not establish unchanged implementation conformance."}


# =========================================================================== fixture runner

def match(expected, actual, path=""):
    errors = []
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return [f"{path or '/'}: expected an object, got {actual!r}"]
        for k, v in expected.items():
            if k not in actual:
                errors.append(f"{path}/{k}: missing")
            else:
                errors += match(v, actual[k], f"{path}/{k}")
    elif isinstance(expected, list):
        canon = lambda xs: sorted(json.dumps(x, sort_keys=True, default=str) for x in xs)
        if not isinstance(actual, list) or canon(expected) != canon(actual):
            errors.append(f"{path}: expected {expected!r}, got {actual!r}")
    elif expected != actual:
        errors.append(f"{path}: expected {expected!r}, got {actual!r}")
    return errors


def permuted(inp, seed):
    rng = random.Random(seed)
    out = json.loads(json.dumps(inp, default=str))
    for key in ("modules", "bindings", "acceptance", "evidence"):
        rng.shuffle(out.get(key, []))
    for m in out.get("modules", []):
        rng.shuffle(m.get("statements", []))
        for i in m.get("interfaces", []):
            rng.shuffle(i.get("assumes", []))
            rng.shuffle(i.get("guarantees", []))
    return out


def run_operation(fx):
    """A fixture may restrict the evaluators installed in the runtime, to test unavailable extensions."""
    evs = None if "runtime_evaluators" not in fx else {p: DEFAULT_EVALUATORS[p] for p in fx["runtime_evaluators"]}
    op = fx.get("operation", "compose")
    if op == "project":
        return project(fx["input"], fx.get("task"), evs)
    if op == "impact":
        return impact(fx["base"], fx["candidate"])
    return evaluate(fx["input"], evs)


def run_fixture(path):
    fx = yaml.safe_load(Path(path).read_text())
    report = run_operation(fx)
    expect = dict(fx.get("expect", {}))
    absent = expect.pop("absent_text", [])
    needle = expect.pop("error_contains", None)
    errors = match(expect, report)
    if needle and not any(needle in e for e in report.get("errors", [])):
        errors.append(f"expected an error containing {needle!r}, got {report.get('errors')}")
    dump = json.dumps(report, default=str)
    errors += [f"output must not contain {t!r} (disclosure)" for t in absent if t in dump]
    if fx.get("order_independence"):
        canonical = json.dumps(report, sort_keys=True, default=str)
        for seed in range(5):
            if json.dumps(evaluate(permuted(fx["input"], seed)), sort_keys=True, default=str) != canonical:
                errors.append(f"result depends on input order (seed {seed}); violates T18")
                break
    return fx, report, errors


def main(argv):
    verbose = "-v" in argv
    targets = [a for a in argv if not a.startswith("-")] or [str(Path(__file__).parent / "fixtures")]
    files = []
    for t in targets:
        p = Path(t)
        files += sorted(p.glob("*.yaml")) if p.is_dir() else [p]
    failures = 0
    for f in files:
        fx, report, errors = run_fixture(f)
        failures += bool(errors)
        print(f"{'PASS' if not errors else 'FAIL'}  {fx['id']:<5} {fx.get('title', '')}")
        for e in errors:
            print(f"        - {e}")
        if verbose:
            print(json.dumps(report, indent=2, default=str))
    print(f"\n{len(files) - failures}/{len(files)} fixtures pass ({SCALAR}, engine {VERSION})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
