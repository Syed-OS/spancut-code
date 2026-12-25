"""Is a certificate needed for the choice of mu?  Many data sets on a small grid: choice with a fixed tolerance and the residual norm of the
computed point, |G x - b| <= tau delta, against the certified choice.  usage: loose.py OUT.json name N data_sets noise tau"""
import json
import sys
import numpy as np
from ident import MUS, Test, certify, core, data, fem  # noqa: F401
import spancut as pkg  # noqa: F401

out, name, N, M, noise, tau = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
op = fem.make_op(name, N, N, 'lu')
lo, hi = op.cfg['box']
l, u = lo * op.sx, hi * op.sx
TOLS = (1e-1, 1e-2, 1e-3, 1e-4)
res = dict(name=name, N=N, M=M, noise=noise, tau=tau, exact=[], solves_exact=0, rel_needed=[], loose={'%g' % t: dict(choice=[], solves=0) for t in TOLS})
for i in range(M):
    b, delta, _ = data(op, i, noise, hi)
    for j, mu in enumerate(MUS):                                      # certified: every problem is solved until the test is decided
        op.reset()
        w = certify(op, b, mu, l, u, core.Memory(op), Test(tau * delta), .99, tight=1e-10)
        res['solves_exact'] += op.cnt
        res['rel_needed'].append(float(w['rel']))
        assert w['test'].dec
        if w['test'].dec == 'accept':
            break
    res['exact'].append(j)
    for t in TOLS:
        op.reset()
        for j, mu in enumerate(MUS):
            r = core.spancut(op, b, mu, l, u, tols=(t,))
            n = op.cnt
            rh = op.G(r.x) - b
            op.cnt = n
            if np.sqrt(rh @ op.M(rh)) <= tau * delta:
                break
        q = res['loose']['%g' % t]
        q['choice'].append(j)
        q['solves'] += op.cnt
e = np.array(res['exact'])
print('%s N=%d, %d data sets: certified choice needs %d solves; relative gap at the decision: median %.1e, smallest %.1e' % (name, N, M, res['solves_exact'], np.median(res['rel_needed']), min(res['rel_needed'])))
for t in TOLS:
    q = res['loose']['%g' % t]
    d = np.array(q['choice']) - e
    q['wrong'] = int(np.sum(d != 0))
    print('  relative gap %.0e: %d solves, wrong choice in %d of %d (too small a mu %d, too large %d)' % (t, q['solves'], q['wrong'], M, np.sum(d > 0), np.sum(d < 0)))
json.dump(res, open(out, 'w'))
