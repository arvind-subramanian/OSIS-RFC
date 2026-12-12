#!/usr/bin/env python3
"""osis: a minimal command-line interface to the OSIS reference engine (release 1.0.0-draft.1).

    osis validate <snapshot.yaml>
    osis compose  <snapshot.yaml> [--json]
    osis project  <snapshot.yaml> --task <task.yaml> [--json]
    osis impact   <base.yaml> <candidate.yaml> [--json]

A snapshot file uses the OSIS-0200 model. For readability it may include other files:
modules, the trust registry and recorded findings can be written as {file: relative/path.yaml}.

Exit codes: 0 evaluated, no conflict; 2 a conflict was found; 3 invalid input; 1 usage error.
These let CI fail a pull request on CONFLICT or INVALID_INPUT without parsing the report.
"""
from __future__ import annotations

import sys
if sys.version_info < (3, 12):
    sys.stderr.write("OSIS tools require Python 3.12 or newer\n")
    raise SystemExit(1)


import json
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "conformance"))
import osis_check as engine  # noqa: E402


def _include(value, base):
    if isinstance(value, dict) and set(value) == {"file"}:
        path = (base / value["file"]).resolve()
        return yaml.safe_load(path.read_text())
    return value


def load_snapshot(path):
    path = Path(path)
    snap = yaml.safe_load(path.read_text()) or {}
    if not isinstance(snap, dict):
        return snap  # the schema check reports it as INVALID_INPUT
    base = path.parent
    for key in ("modules", "findings_log"):
        if isinstance(snap.get(key), list):
            snap[key] = [_include(x, base) for x in snap[key]]
    if "trust_registry" in snap:
        snap["trust_registry"] = _include(snap["trust_registry"], base)
    return snap


def short(ref):
    return ref.replace("urn:ex:", "")


def print_compose(r):
    if r["status"] != "EVALUATED":
        print("INVALID_INPUT: no verdict is issued")
        for e in r["errors"]:
            print(f"  - {e}")
        return
    print(f"OSIS compose   snapshot {r['snapshot']}   mode {r['mode']}   at {r['evaluation_time']}")
    print(f"\nDoes it fit?    contract route    scoped {r['scoped_aggregate']}   system {r['system_aggregate']}")
    for ref, f in sorted(r["findings"].items()):
        tag = f.get("kind") or f.get("reason") or ""
        hyp = "  (hypothetical)" if f.get("hypothetical") else ""
        print(f"  {f['status']:<16} {short(ref):<52} {tag}{hyp}")
        if f["status"] != "ESTABLISHED" and f.get("evaluator"):
            print(f"  {'':<16} by {f['evaluator']['id']} {f['evaluator']['version']}: {f.get('detail', '')}")
        if f.get("counterexample"):
            steps = " -> ".join(f"{a} --{e}--> {b if b is not None else '(no transition)'}" for a, e, b in f["counterexample"])
            print(f"  {'':<16} counterexample: {steps}")
        if f.get("depends_on") and f["status"] != "ESTABLISHED":
            for d, st in f["depends_on"].items():
                print(f"  {'':<16} depends on {short(d)}: {st}")
    groups = {"evidence": "Does it work?   evidence route", "review": "Needs a decision  review route"}
    for route, title in groups.items():
        rows = [(ref, o) for ref, o in sorted(r["obligations"].items()) if o["route"] == route]
        if rows:
            print(f"\n{title}")
            for ref, o in rows:
                extra = o.get("reason") or (f"attested by {o['attested_by']}" if o.get("attested_by") else "")
                print(f"  {o['outcome']:<16} {short(ref):<52} {extra}")
    g = r["governance"]
    print("\nMay we ship?    governance")
    if not g:
        print("  pending: no decision recorded")
    for cs, result in sorted(g.get("changesets", {}).items()):
        print(f"  {cs:<16} {result}")
    for claim, d in sorted(g.get("dispositions", {}).items()):
        print(f"  {d['disposition']:<16} {short(claim)} by {d['by']}")
    for rec in g.get("rejected_acceptance_records", []):
        print(f"  acceptance by {rec['by']} on {short(rec['module'])} rejected: {rec['reason']}")
    print(f"\nEngineering status: {r['engineering_status']}")
    for ref in r["open_obligations"]:
        print(f"  open: {short(ref)}")
    for p in r["pending"]:
        print(f"  pending (not governing): {short(p)}")
    for lim in r["limitations"]:
        print(f"  limitation: {lim}")


def print_project(p):
    if p["status"] != "PROJECTED":
        print("INVALID_INPUT")
        for e in p["errors"]:
            print(f"  - {e}")
        return
    print(yaml.safe_dump(p, sort_keys=False, width=110, allow_unicode=True))


def print_impact(i):
    if i["status"] != "CLASSIFIED":
        print("INVALID_INPUT")
        for e in i["errors"]:
            print(f"  - {e}")
        return
    print(f"OSIS impact   {i['base_snapshot']} -> {i['candidate_snapshot']}")
    for mid, m in i["modules"].items():
        print(f"\n  {short(mid)}  {m.get('revision', m.get('change'))}")
        dims = m.get("dimensions", {})
        for name, val in dims.items():
            if isinstance(val, dict) and "result" in val:
                print(f"    interface: {val['result']}  {', '.join(f'{k}={v}' for k, v in val['guarantees'].items())}")
            else:
                print(f"    {name}: {val}")
        for c in m.get("consumers_affected", []):
            print(f"    consumer affected: {short(c)}")
    print("\n  Obligation changes:")
    for ref, ch in i["obligation_changes"].items():
        print(f"    {short(ref):<52} {ch['before']} -> {ch['after']}")
    print(f"\n  Engineering status: {i['engineering_status']['before']} -> {i['engineering_status']['after']}")
    print("\n  Review routing:")
    for line in i["review_routing"]:
        print(f"    - {short(line)}")
    print(f"\n  {i['note']}")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 1
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    cmd, rest = args[0], args[1:]
    if cmd == "validate" and len(rest) == 1:
        r = engine.evaluate(load_snapshot(rest[0]))
        if r["status"] == "INVALID_INPUT":
            print("INVALID_INPUT")
            for e in r["errors"]:
                print(f"  - {e}")
            return 3
        print(f"valid snapshot {r['snapshot']} ({len(r['obligations'])} obligations, {len(r['pending'])} pending)")
        return 0
    if cmd == "compose" and len(rest) == 1:
        r = engine.evaluate(load_snapshot(rest[0]))
        print(json.dumps(r, indent=2, default=str)) if as_json else print_compose(r)
        return 3 if r["status"] == "INVALID_INPUT" else 2 if r["engineering_status"] == "CONFLICT" else 0
    if cmd == "project" and len(rest) == 3 and rest[1] == "--task":
        p = engine.project(load_snapshot(rest[0]), yaml.safe_load(Path(rest[2]).read_text()))
        print(json.dumps(p, indent=2, default=str)) if as_json else print_project(p)
        return 3 if p["status"] != "PROJECTED" else 0
    if cmd == "impact" and len(rest) == 2:
        i = engine.impact(load_snapshot(rest[0]), load_snapshot(rest[1]))
        print(json.dumps(i, indent=2, default=str)) if as_json else print_impact(i)
        return 3 if i["status"] != "CLASSIFIED" else 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
