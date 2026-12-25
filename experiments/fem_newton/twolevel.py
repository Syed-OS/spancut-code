"""The reduced Newton method with a two-level preconditioner, and SpanCut with the two-level direction, on the problems of the table (protocol of headtohead.py).
usage: twolevel.py OUT.jsonl name N nt mu target [reps]
Newton: semismooth Newton-CG for (I + G chi G*/mu) in the observation space, nested start with continuation in mu on the coarsest grid, exact line search; true gap of the
clipped control, evaluated off the clock.  SpanCut: certified gap; the bounds hold for every subspace; alt: the residual enters S in every
other step, so that the theorems hold with the number of these steps."""
import json
import os
import resource
import sys
import time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, '..', 'application'))
from ident import Clock, Multilevel, Test, Transfer, certify, core, fem, ssn  # noqa: E402

TOLS = (1e-2, 1e-4, 1e-6)
LIMIT = float(os.environ.get('LIMIT', 10))                           # seconds after which a run of Newton's method is given up
NEWTON = [(.3, .2, 1e-1), (.1, .2, 1e-1), (.3, .5, 1e-1), (.3, .2, 1e-2)]          # forcing term, accuracy of the coarse solve in the preconditioner, coarse tolerance


class Stamp(Test):
    """records time and number of products of every step"""

    def __init__(s, op, t0):
        super().__init__()
        s.op, s.t0, s.rec = op, t0, []

    def ball(s, m, rad2):
        s.rec.append((time.perf_counter() - s.t0, s.op.cnt))


def main(out, name, N, nt, mu, tk, reps=2):
    par, dim = fem.PROBLEMS[name]['par'], fem.PROBLEMS[name]['dim']
    nl = 1
    while N >> nl >= (8 if dim == 2 else 6) and (N >> nl) << nl == N and (not par or nt >> nl >= 4) and nl < 5:
        nl += 1
    probs = [fem.make_problem(name, N >> j, max(nt >> j, 1), mu, tk, solver='lu', mass='lumped') for j in range(nl - 1, -1, -1)]
    ops = [p[0] for p in probs]
    tr = [Transfer(a, b) for a, b in zip(ops, ops[1:])]
    op, b, mu, l, u = probs[-1]
    ref = fem.make_op(name, N, nt, 'lu', mass='lumped')
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), 'reference_values.json')          # written by headtohead.py
    if not os.path.exists(cache):
        cache = os.path.join(H, '..', '..', 'results', 'fem_newton', 'reference_values.json')
    Fs = json.load(open(cache))[' '.join(map(str, (name, N, op.nt, mu, tk, 'lumped')))]['L']
    mus = [m for m in 10. ** np.arange(0, -12, -1) if m > mu * 1.01]

    def gapx(x):
        r = ref.G(x) - b
        return (.5 * r @ ref.M(r) + .5 * mu * x @ x - Fs) / Fs

    row = dict(part='P', problem=name, N=N, nt=op.nt, mu=mu, target=tk, n=op.n, m=op.m, Fstar=Fs, load=os.getloadavg()[0], levels=nl, reps=reps, methods={})
    print('== [P] %s N=%d nt=%d mu=%.0e %s, load %.1f' % (name, N, op.nt, mu, tk, row['load']), flush=True)

    def newton(eta, T, ctol):
        for o in ops:
            o.reset()
        rec, st, clk, e = [], dict(cg=0, newton=0), Clock(), None
        for L, (o, bb, m, ll, uu) in enumerate(probs):
            last = L == nl - 1
            if e is None:
                e = -bb
            for mm in (mus if L == 0 else []) + [mu]:
                fin = last and mm == mu

                def stop(e_, q):
                    rec.append((clk.t, gapx(np.clip(-q / mu, l, u)), op.cnt))
                    return rec[-1][1] <= TOLS[-1] or clk.t > LIMIT
                e, q = ssn(o, bb, mm, ll, uu, e, eta=eta, clk=clk, st=st if last else dict(cg=0, newton=0), ml=Multilevel(ops, tr, T) if last and nl > 1 else None, L=L,
                           **(dict(stop=stop, maxit=25) if fin else dict(ctol=ctol, maxit=10 if mm == mu else 3)))
            if not last:
                e = tr[L].up(e)
        return rec, st

    def spancut(T, alt):
        for o in ops:
            o.reset()
        t0, y, ml = time.perf_counter(), None, Multilevel(ops, tr, T)
        for L, (o, bb, m, ll, uu) in enumerate(probs):
            mem, start, extra = core.Memory(o), None, None
            if y is not None:                                          # nested start as in headtohead.py
                yf = tr[L - 1].up(y)
                x0 = np.clip(-o.Gt(yf) / m, ll, uu)
                start, extra = (x0, o.G(x0) - bb), [yf]
            te = Stamp(o, t0)
            r = certify(o, bb, m, ll, uu, mem, te, TOLS[-1] if L == nl - 1 else 1e-2, start=start, extra=extra, early=False, ml=ml if L else None, L_=L, alt=alt)
            y = r['c'] @ r['mem'].V[:len(r['c'])]
        return [(t, h[0], c) for (t, c), h in zip(te.rec, r['hist'])], dict(steps=r['steps'], truegap=float(gapx(r['x'])))

    todo = [('newton twolevel eta%g ml%g ctol%g' % v, newton, v) for v in NEWTON] + [('spancut twolevel ml.5 nested' + ' alt' * a, spancut, (.5, a)) for a in (True, False)]
    for lab, f, v in todo:
        best = f(*v)
        for _ in range(reps - 1 if best[0][-1][0] < 5 else 0):
            best = min(best, f(*v), key=lambda r: r[0][-1][0])
        rec, st = best
        first = {str(t): next((q for q in rec if q[1] <= t), None) for t in TOLS}
        d = dict(sec={t: q[0] for t, q in first.items() if q}, solves={t: q[2] for t, q in first.items() if q}, coarse_sec=rec[0][0], last=float(rec[-1][1]), **st)
        row['methods'][lab] = d
        print('  %-36s' % lab, ' '.join('%.3f' % d['sec'][str(t)] if str(t) in d['sec'] else '-' for t in TOLS), 'products', list(d['solves'].values()), 'first %.3f' % rec[0][0], 'last gap %.0e' % rec[-1][1], st, flush=True)
    row['peak_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    with open(out, 'a') as g:
        g.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], int(a[3]), int(a[4]), float(a[5]), a[6], int(a[7]) if len(a) > 7 else 2)
