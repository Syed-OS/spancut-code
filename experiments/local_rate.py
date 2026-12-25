"""Factors by which the dual error D*-L_t falls in steps with the residual and in steps with the two-level direction (Proposition `local`).
usage: python local_rate.py OUT.jsonl problem N mu target [number of runs, 1: only the alternating variant]
Cold start on the finest grid, full memory, the two kinds of steps in turn, and residuals only.  D* is the last lower bound at a relative gap of 1e-10.
Reported: geometric means over the steps with 1e-7 <= (D*-L_t)/D* <= 1e-3, and all errors."""
import json
import os
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, 'application'))
from ident import Model, Multilevel, Test, Transfer, certify, core, fem  # noqa: E402

out, name, N, mu, tk = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
nl = 1
while N >> nl >= 8 and nl < 5:
    nl += 1
probs = [fem.make_problem(name, N >> j, N >> j, mu, tk, solver='lu', mass='lumped') for j in range(nl - 1, -1, -1)]
ops = [p[0] for p in probs]
tr = [Transfer(a, b) for a, b in zip(ops, ops[1:])]
op, b, mu, l, u = probs[-1]
last, solve = [None], Model.solve


def recorded(self, *a, **k):
    r = solve(self, *a, **k)
    last[0] = r[0]
    return r


Model.solve = recorded
row = dict(problem=name, N=N, mu=mu, target=tk, n=op.n, levels=nl, runs={})
for lab, tol, kw in (('alternating', .5, dict(alt=True)), ('alternating, coarse 1e-2', 1e-2, dict(alt=True)), ('residuals', None, {}))[:int(sys.argv[6]) if len(sys.argv) > 6 else 3]:
    L, G = [], op.G

    def G1(x):
        L.append(last[0])
        return G(x)
    op.G = G1
    r = certify(op, b, mu, l, u, core.Memory(op), Test(), 1e-10, inner=1e-3, maxsteps=130, early=False, ml=Multilevel(ops, tr, tol, 60) if tol else None, L_=nl - 1, **kw)
    op.G = G
    if lab == 'alternating':
        Ds = r['L']
    e = (Ds - np.array(L)) / Ds
    row['runs'][lab] = dict(rel=float(r['rel']), steps=r['steps'], err=[float('%.3g' % v) for v in e], to6=next((i + 1 for i, h in enumerate(r['hist']) if h[0] <= 1e-6), None))
    q = {0: [], 1: []}
    for t in range(1, len(e)):                                       # e[t-1] belongs to L_t; step t adds the residual if t is odd
        if 1e-7 <= e[t - 1] <= 1e-3 and e[t] > 1e-9:
            q[t % 2 if kw else 1].append(e[t] / e[t - 1])
    gm = {('two-level', 'residual')[k]: (float(np.exp(np.mean(np.log(v)))), max(v), len(v)) for k, v in q.items() if v}
    row['runs'][lab]['factors'] = gm
    print('%-12s N=%d mu=%g %-6s %-26s steps to gap 1e-6 %s, last gap %.0e;' % (name, N, mu, tk, lab, row['runs'][lab]['to6'], r['rel']),
          ', '.join('%s %.3f (largest %.3f, %d steps)' % (k, *v) for k, v in gm.items()), flush=True)
open(out, 'a').write(json.dumps(row) + '\n')
