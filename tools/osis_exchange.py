"""Informative transport-neutral adapter for the OSIS exchange subset (osis.exchange.v0).
Trusted local operator only. No authentication, execution or acceptance endpoint.
"""
from __future__ import annotations

import sys
if sys.version_info < (3, 12):
    sys.stderr.write("OSIS tools require Python 3.12 or newer\n")
    raise SystemExit(1)

import hashlib
import json
from pathlib import Path
import jsonschema
import yaml
from osis import engine, load_snapshot

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / 'schema/osis-exchange-v0.schema.json').read_text())
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA)


def envelope(kind, payload):
    doc = {'binding': 'osis.exchange.v0', 'kind': kind, 'payload': payload}
    VALIDATOR.validate(doc)
    return doc


def projection(snapshot, task):
    result = engine.project(snapshot, task)
    if result['status'] != 'PROJECTED':
        raise ValueError(result['errors'])
    return envelope('projection', result)


def freshness(previous, snapshot, task):
    VALIDATOR.validate(previous)
    if previous['kind'] != 'projection':
        raise ValueError('expected projection')
    current = projection(snapshot, task)
    old, new = previous['payload'], current['payload']
    if old['task'] != new['task']:
        status = 'UNKNOWN'
    elif old == new:
        status = 'CURRENT'
    else:
        # Conservative: no claim that a changed baseline is irrelevant.
        status = 'REASSESS'
    return envelope('freshness', {'status': status, 'previous_snapshot': old['snapshot'],
        'current_snapshot': new['snapshot'], 'previous_evaluation': old['evaluation_identity'],
        'current_evaluation': new['evaluation_identity']})


def reconcile_file(snapshot, root, spec):
    """Narrow D1/D4 detector: local JSON pointer compared to a declared scalar contract.
    The caller establishes the repository root, source-to-property mapping and identity.
    Reading actual configuration is not evidence of actual runtime behavior.
    """
    ev = engine.Evaluation(snapshot)
    report = ev.run()
    ref = spec['commitment']
    resolved = ev._resolve(ref)
    if not resolved:
        raise ValueError('unknown commitment')
    kind, module, iface, elem = resolved
    if (iface and not iface.get('disclosed', True)) or not elem.get('disclosed', True):
        raise ValueError('commitment withheld')
    if not ev.accepted_elem(module, iface['id'] if iface else elem['id']):
        raise ValueError('not accepted')
    atoms = elem.get('predicate', [])
    if len(atoms) != 1 or ev.profile_of(elem, iface) != engine.SCALAR:
        raise ValueError('one scalar atom required')
    atom = atoms[0]
    if spec['property'] != atom['property'] or spec.get('unit') != atom.get('unit'):
        raise ValueError('property or unit mismatch')
    root = Path(root).resolve()
    path = (root / spec['file']).resolve()
    if not path.is_relative_to(root):
        raise ValueError('outside trusted root')
    pointer = spec['pointer']
    if not pointer.startswith('/'):
        raise ValueError('absolute JSON pointer required')
    try:
        raw = path.read_bytes()
        value = json.loads(raw)
        for key in pointer[1:].split('/'):
            if not isinstance(value, dict):
                raise ValueError('only object-member pointers supported')
            value = value[key.replace('~1', '/').replace('~0', '~')]
    except (FileNotFoundError, KeyError):
        divergence, outcome, observation = 'D4', 'UNRESOLVED', {'origin':'file-inspection','trust':'local-unverified','source':spec['file'], 'pointer':pointer, 'result':'missing'}
    else:
        observed = dict(atom, op='eq', value=value)
        try:
            result = engine.entails(engine.normalize([observed]), engine.normalize([atom]))
        except (ValueError, TypeError, engine.MappingError) as e:
            raise ValueError('unsupported observation') from e
        # entails returns bool in scalar profile
        outcome = 'MATCH' if result else 'DIVERGENCE'
        divergence = 'D1'
        observation = {'origin':'file-inspection','trust':'local-unverified','source':spec['file'], 'pointer':pointer,
                       'digest':'sha256:'+hashlib.sha256(raw).hexdigest(), 'value':value, 'property':spec['property'], 'unit':spec.get('unit')}
    findings = []
    if outcome != 'MATCH':
        # Finding identity is tied to subject, detector and source location, not the current snapshot.
        fid = engine.digest({'detector':'local-json-scalar-v0','module':module['id'],'element':ref.split('#',1)[1], 'source':spec['file'], 'pointer':pointer, 'divergence':divergence})
        findings.append({'id':fid,'status':'open','divergence':divergence,'summary':f'{spec["file"]}{pointer}: {outcome} against {ref}',
                         'related':[ref], 'subjects':[module['id']], 'observation':observation,'recorded_by':spec['recorded_by'],
                         'source_snapshot':report['snapshot']})
    return envelope('reconciliation', {'snapshot':report['snapshot'],'detector':'local-json-scalar-v0','coverage':{'inspected':[spec['file']+pointer], 'uninspected':'all other sources and runtime behavior'}, 'outcome':outcome,'findings':findings})


def main(argv):
    cmd,*args = argv
    load = lambda p: yaml.safe_load(Path(p).read_text())
    if cmd == 'project':
        result = projection(load_snapshot(args[0]),load(args[1]))
    elif cmd == 'freshness':
        result = freshness(load(args[0]),load_snapshot(args[1]),load(args[2]))
    elif cmd == 'reconcile-file':
        result = reconcile_file(load_snapshot(args[0]),args[1],load(args[2]))
    elif cmd == 'compose':
        r = engine.evaluate(load_snapshot(args[0])); result = envelope('composition_report',r)
    elif cmd == 'impact':
        result = envelope('impact_report',engine.impact(load_snapshot(args[0]),load_snapshot(args[1])))
    elif cmd == 'validate':
        VALIDATOR.validate(load(args[0])); print('valid exchange artifact'); return
    else: raise ValueError('unknown operation')
    print(json.dumps(result,indent=2,ensure_ascii=True,default=str))

if __name__ == '__main__':
    try: main(sys.argv[1:])
    except (ValueError, OSError, KeyError, IndexError, jsonschema.ValidationError, engine.InvalidInput) as e:
        print(f'INVALID_INPUT: {e}',file=sys.stderr); sys.exit(3)
