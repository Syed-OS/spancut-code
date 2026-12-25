"""One run of one method on one problem in three space dimensions (PROTOCOL.md).  One process, one thread.
usage: large3d.py OUT.jsonl VARIANT name N mu target [limit in seconds] [keep]
VARIANT  reference   optimal value, certified to a relative gap of 1e-8 (needed by all other variants of the same problem)
         span        SpanCut, new directions are residuals
         span-alt    SpanCut, two-level direction in every other step (the bounds on the number of iterations hold)
         span-two    SpanCut, two-level direction in every step (no such bound)
         newton      reduced semismooth Newton-CG, no preconditioner
         newton-two  the same with the two-level preconditioner; settings a, b: newton-two-a (forcing term .3), newton-two-b (.1)
         schur-a, schur-b, schur-path     Newton-PCG on the adjoint Schur complement, one DILU sweep; forcing term .3, .1, .3 with a path in mu
         schur-prox  the same with proximal terms for the state that is not observed (final observation only), four DILU sweeps
All methods start on coarse grids.  SpanCut keeps `keep` Ritz vectors (default 10) and is charged for its certified gap; Newton's methods
are charged for the true gap of the clipped control, computed off the clock."""
import json
import os
import resource
import sys
import time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, '..', 'application'))
sys.path.insert(0, os.path.join(H, '..', '..', 'src'))
from ident import Clock, Multilevel, Test, Transfer, certify, core, fem, ssn  # noqa: E402
from spancut import newton as nw  # noqa: E402

TOLS = (1e-2, 1e-4, 1e-6)


class Stamp(Test):
    """time and number of products after every step; gives up after `limit` seconds"""

    def __init__(s, op, t0, limit):
        super().__init__()
        s.op, s.t0, s.limit, s.rec = op, t0, limit, []

    def ball(s, m, rad2):
        s.rec.append((time.perf_counter() - s.t0, s.op.cnt))
        if s.rec[-1][0] > s.limit:
            s.dec = 'reject'


def main(out, variant, name, N, mu, tk, limit=1800., keep=10):
    nl = 1
    while N >> nl >= 6 and (N >> nl) << nl == N and nl < 5:
        nl += 1
    sv = 'dilu' if fem.PROBLEMS[name].get('coef_t') else 'icc'
    probs = [fem.make_problem(name, N >> j, N >> j, mu, tk, solver=sv, tol=1e-8) for j in range(nl - 1, -1, -1)]
    ops = [p[0] for p in probs]
    op, b, mu, l, u = probs[-1]
    tr = [Transfer(a, c) for a, c in zip(ops, ops[1:])]
    pre = [fem.make_op(name, N >> j, N >> j, sv, tol=1e-4) for j in range(nl - 1, 0, -1)] + [op]      # products in the preconditioner may be rougher
    ref = fem.make_op(name, N, N, sv, tol=1e-12)
    mus = [m for m in 10. ** np.arange(0, -12, -1) if m > mu * 1.01]
    key = ' '.join(map(str, (name, N, N, mu, tk, 'lumped')))
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), 'reference_values.json')
    refs = json.load(open(cache)) if os.path.exists(cache) else {}
    wall = time.perf_counter()

    def primal(x):
        r = ref.G(x) - b
        return .5 * r @ ref.M(r) + .5 * mu * x @ x

    def reduced(ml, eta, stop, P=probs, ctol=1e-1):
        """nested start with continuation in mu on the coarsest grid, exact line search; twolevel.py"""
        st, clk, e = dict(cg=0, newton=0), Clock(), None
        for L, (o, bb, m, ll, uu) in enumerate(P):
            last = L == len(P) - 1
            e = -bb if e is None else e
            for mm in (mus if L == 0 else []) + [mu]:
                fin = last and mm == mu
                e, q = ssn(o, bb, mm, ll, uu, e, eta=eta, clk=clk, st=st if last else dict(cg=0, newton=0), ml=ml if last else None, L=L,
                           **(dict(stop=lambda e_, q_: stop(clk.t, e_, q_), maxit=60) if fin else dict(ctol=ctol, maxit=10 if mm == mu else 3)))
            if not last:
                e = tr[L].up(e)
        return st

    if variant == 'reference':
        if key in refs:
            return print('reference known:', key, refs[key])
        best = [-np.inf, np.inf]

        def stop(t, e, q):
            q1 = ref.Gt(e)                                            # accurate product: valid lower bound
            x1 = np.clip(-q1 / mu, l, u)
            best[0] = max(best[0], -.5 * e @ ref.M(e) - e @ ref.M(b) + .5 * mu * x1 @ x1 + q1 @ x1)
            best[1] = min(best[1], primal(x1))
            print('  %.0f s, relative gap %.1e' % (t, 1 - best[0] / best[1]), flush=True)
            return 1 - best[0] / best[1] <= 1e-8 or t > limit
        op.S.tol = 1e-9
        if op.obs == 'all':                                            # Schur complement: p gives e = y - b with script A' p = W e
            K, c = nw.KKT(ref), op.cfg['box']
            nw.nested_newton([(o, bb, m, *c) for o, bb, m, _, _ in probs], mus=mus, inner='dilu', eta=.1, path=(30., 10., 3.), tol=1e-14, maxit=60, ctol=1e-3, cit=20,
                             ls='exact', keep=False, stop=lambda p: stop(time.perf_counter() - wall, K.Winv(K.At(p)), None))
        else:
            reduced(Multilevel(pre, tr, .2) if nl > 1 else None, .1, stop)
        refs = json.load(open(cache)) if os.path.exists(cache) else {}
        refs[key] = dict(L=best[0], cert=1 - best[0] / best[1])
        tmp = cache + '.%d' % os.getpid()
        json.dump(refs, open(tmp, 'w'), indent=1)
        os.replace(tmp, cache)
        ok = refs[key]['cert'] <= 1e-7
        print('reference', key, refs[key], 'peak memory %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20))
        sys.exit(0 if ok else 3)
    Fs = refs[key]['L']
    row = dict(variant=variant, problem=name, N=N, mu=mu, target=tk, n=op.n, m=op.m, levels=nl, keep=keep, limit=limit, Fstar=Fs, cert=refs[key]['cert'],
               load=os.getloadavg()[0], host=os.uname().nodename, cpu=next((q.split(':')[1].strip() for q in open('/proc/cpuinfo') if q.startswith('model name')), '?'))
    rec = []                                                          # seconds, relative gap, products with G and G* on the finest grid
    if variant.startswith('span'):
        ml = Multilevel(pre, tr, .5) if variant != 'span' else None

        def nested(P):
            t0, y = time.perf_counter(), None
            for L, (o, bb, m, ll, uu) in enumerate(P):
                last = L == len(P) - 1
                start = extra = None
                if y is not None:                                      # nested start as in headtohead.py
                    yf = tr[L - 1].up(y)
                    x0 = np.clip(-o.Gt(yf) / m, ll, uu)
                    start, extra = (x0, o.G(x0) - bb), [yf]
                te = Stamp(o, t0, limit)
                r = certify(o, bb, m, ll, uu, core.Memory(o, 8), te, TOLS[-1] if last else 1e-2, start=start, extra=extra, early=True, kmax=2 * keep, keep=keep,
                            ml=ml if L else None, L_=L, alt=variant == 'span-alt')
                y = r['c'] @ r['mem'].V[:len(r['c'])]
            return te, r
        nested(probs[:2])                                              # loads the compiled functions, off the clock
        for o in ops:
            o.reset()
        te, r = nested(probs)
        rec = [(t, h[0], c) for (t, c), h in zip(te.rec, r['hist'])]
        row.update(steps=r['steps'], pde_sec=op.t, cycles=op.cycles, truegap=float(primal(r['x']) / Fs - 1), model_newton=r['newton'])
    elif variant.startswith('newton'):
        def stop(t, e, q):
            rec.append((t, primal(np.clip(-q / mu, l, u)) / Fs - 1, op.cnt))
            return rec[-1][1] <= TOLS[-1] or t > limit
        ml, eta = Multilevel(pre, tr, .2) if 'two' in variant and nl > 1 else None, .1 if variant.endswith('-b') else .3
        reduced(ml, eta, lambda t, e, q: t > 1, probs[:2])              # loads the compiled functions, off the clock
        for o in ops:
            o.reset()
        st = reduced(ml, eta, stop)
        row.update(st, pde_sec=op.t, cycles=op.cycles)
    else:
        c = op.cfg['box']
        K = nw.KKT(ref)
        gaps = []

        def stop(p):
            gaps.append(primal((K.control(p, mu, *c)[1] * ref.sx1).ravel()) / Fs - 1)
            return gaps[-1] <= TOLS[-1] or time.perf_counter() - wall > 1.5 * limit
        kw = dict(inner='dilu', nu=1, eta=.1 if variant == 'schur-b' else .3, path=(30., 10., 3.) if variant == 'schur-path' else (), tol=1e-12, maxit=40, ctol=1e-3, cit=20)
        if variant == 'schur-prox':
            kw = dict(inner='dilu', nu=4, gam=.3, decay=.5, gmin=1e-2, eta=.1, path=(), ptol=.1, tol=1e-12, maxit=60, ctol=1e-3, cit=30)
        pr = [(o, bb, m, *c) for o, bb, m, _, _ in probs]
        nw.nested_newton(pr[:1], inner='dilu', maxit=1, gam=kw.get('gam', 0.))      # compile
        _, rc, st = nw.nested_newton(pr, mus=mus, ls='exact', stop=stop, keep=False, **kw)
        F = [q for q in rc if q['level'] == 99]
        rec = [(q['t'], g, q['krylov']) for q, g in zip(F, gaps)]
        row.update(fine_newton=len(F), fine_krylov=int(sum(q['cg'] for q in F)))
    first = {str(t): next((q for q in rec if q[1] <= t), None) for t in TOLS}
    row.update(sec={t: q[0] for t, q in first.items() if q}, products={t: q[2] for t, q in first.items() if q}, first_sec=rec[0][0], last=rec[-1],
               hist=[(round(a, 4), float('%.3g' % g), c) for a, g, c in rec], peak_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20)
    print('%-10s %-16s %3d %.0e %s | sec %s | products %s | last gap %.1e | %.1f GB' % (variant, name, N, mu, tk, ' '.join('%.2f' % row['sec'][str(t)] if str(t) in row['sec'] else '-' for t in TOLS),
          list(row['products'].values()), rec[-1][1], row['peak_gb']), flush=True)
    with open(out, 'a') as f:
        f.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], a[3], int(a[4]), float(a[5]), a[6], float(a[7]) if len(a) > 7 else 1800., int(a[8]) if len(a) > 8 else 10)
