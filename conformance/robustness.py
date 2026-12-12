"""Robustness checks for the reference engine (informative; see conformance/README.md).

1. Expectation sensitivity: corrupt every string value in every fixture's `expect` and confirm the runner reports a mismatch.
2. Structural fuzzing: delete a random member or substitute a random type in a fixture's input, and confirm the engine returns
   INVALID_INPUT or a defined result rather than raising an exception.

Usage, from the repository root:  python conformance/robustness.py [cases=4000] [seed=1]
"""
import sys, copy, random
from pathlib import Path
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root/'conformance'))
import yaml, osis_check as e
fx_paths = sorted((root/'conformance/fixtures').glob('*.yaml'))
fxs = [(p.name, yaml.safe_load(p.read_text())) for p in fx_paths]
# 1. expectation sensitivity
def leaves(o, path=()):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('absent_text', 'error_contains'): continue
            yield from leaves(v, path+(k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, path+(i,))
    elif isinstance(o, str):
        yield path
def setp(o, path, v):
    for k in path[:-1]: o = o[k]
    o[path[-1]] = v
tot = det = 0; missed = []
for name, fx in fxs:
    rep = e.run_operation(fx)
    exp = {k: v for k, v in fx.get('expect', {}).items() if k not in ('absent_text', 'error_contains')}
    for path in leaves(exp):
        x = copy.deepcopy(exp); setp(x, path, 'CORRUPTED_VALUE'); tot += 1
        if e.match(x, rep): det += 1
        else: missed.append((name, path))
print(f'expectation sensitivity: {det} of {tot} corrupted expected values detected')
for m in missed[:10]: print('  missed', m)
# 2. structural fuzz
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
def paths(o, path=()):
    yield path
    if isinstance(o, dict):
        for k, v in o.items(): yield from paths(v, path+(k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from paths(v, path+(i,))
crash = 0; outcomes = {}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
for i in range(N):
    name, fx = rng.choice(fxs)
    f = copy.deepcopy(fx)
    key = rng.choice([k for k in ('input', 'base', 'candidate') if k in f])
    ps = [p for p in paths(f[key]) if p]
    p = rng.choice(ps)
    parent = f[key]
    for k in p[:-1]: parent = parent[k]
    if rng.random() < 0.5:
        del parent[p[-1]]
    else:
        parent[p[-1]] = rng.choice([None, 0, -1, 1.5, '', 'x', [], {}, [None], {'x': 1}, True])
    try:
        r = e.run_operation(f)
        s = r.get('status', '?') if isinstance(r, dict) else type(r).__name__
        outcomes[s] = outcomes.get(s, 0) + 1
    except Exception as ex:
        crash += 1
        if crash <= 5: print('  crash', name, p, type(ex).__name__, ex)
print(f'structural fuzzing: {N} cases, {crash} exceptions; outcomes {outcomes}')
sys.exit(1 if crash or missed else 0)
