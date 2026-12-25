"""Head-to-head: SpanCut (certified gap) against tuned semismooth Newton solvers (true gap of the clipped control).
usage: headtohead.py OUT.jsonl part name N nt mu target [mass] [reps] [only]      part: S (SpanCut), X (SpanCut with proximal steps) or N (Newton)
only: label of a single variant, or "reference" (compute the reference value and stop); used by run_refinement.sh
One process, one BLAS thread.  Times are minima over `reps` runs.  True gaps are computed off the clock with sparse Cholesky."""
import json
import os
import resource
import sys
import time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem, newton as nw  # noqa: E402

TOLS = (1e-2, 1e-4, 1e-6)


def main(out, part, name, N, nt, mu, tk, mass='lumped', reps=2, only=None):
    par, dim = fem.PROBLEMS[name]['par'], fem.PROBLEMS[name]['dim']
    nmin = 8 if dim == 2 else 6
    nl = 1
    while N >> nl >= nmin and (N >> nl) << nl == N and (not par or nt >> nl >= 4) and nl < 5:
        nl += 1
    probs = [fem.make_problem(name, N >> j, max(nt >> j, 1), mu, tk, solver='lu', mass=mass) for j in range(nl - 1, -1, -1)]
    op, b, mu, l, u = probs[-1]
    ref = fem.make_op(name, N, nt, 'lu', mass=mass)                  # separate operator for off-the-clock evaluations
    c = op.cfg['box']
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), 'reference_values.json')     # certified optimal values
    refs = json.load(open(cache)) if os.path.exists(cache) else {}
    key = ' '.join(map(str, (name, N, op.nt, mu, tk, mass)))
    if key not in refs:
        R = core.spancut(ref, b, mu, l, u, tols=(1e-8,))
        xs = np.clip(-ref.Gt(R.y) / mu, l, u)
        refs[key] = dict(L=R.L, cert=R.gap / R.U, act=(float(np.mean(xs <= l)), float(np.mean(xs >= u))))
        json.dump(refs, open(cache, 'w'), indent=1)
    Fs, act = refs[key]['L'], refs[key]['act']
    if only == 'reference':
        print('reference %s: certified relative gap %.1e, peak memory %.1f GB' % (key, refs[key]['cert'], resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20), flush=True)
        return
    row = dict(part=part, problem=name, N=N, nt=op.nt, mu=mu, target=tk, mass=mass, n=op.n, m=op.m, pde_unknowns=op.N * op.nt, Fstar=Fs, cert=refs[key]['cert'],
               at_lower=act[0], at_upper=act[1], load=os.getloadavg()[0], levels=nl,
               setup_lu=op.t_setup, setup_lu_all_levels=sum(q[0].t_setup for q in probs), methods={})
    print('== [%s] %s N=%d nt=%d mu=%.0e %s %s n=%d m=%d active low %.2f up %.2f, load %.1f' % (part, name, N, op.nt, mu, tk, mass, op.n, op.m, *act, row['load']), flush=True)
    K = nw.KKT(ref)

    def gapx(x):
        r = ref.G(x) - b
        return (.5 * r @ ref.M(r) + .5 * mu * x @ x - Fs) / Fs

    def gapp(p):
        return gapx((K.control(p, mu, *c)[1] * ref.sx1).ravel())

    def report(lab, d, extra=''):
        row['methods'][lab] = d
        print('  %-32s' % lab, ' '.join('%s' % ('-' if str(t) not in d['sec'] else '%.3f' % d['sec'][str(t)]) for t in TOLS), extra, flush=True)

    def spancuts(prox=False):
        todo = [('lu', 0, 0), ('lu', 10, 10), ('lu', 10, 0), ('amg', 0, 0)]
        if par and dim == 3:                                         # well conditioned time-step matrices: CG with IC(0) is the cheapest
            todo = [('icc', 0, 0), ('icc', 10, 10), ('lu', 0, 0), ('amg', 0, 0)]
        if prox:                                                     # the first one without proximal steps, as a control
            todo = [todo[0], todo[0] + (' prox',), (todo[0][0], 5, 10, ' prox')]
        for sv, win, thick, *px in todo:
            if only and only != 'spancut %s w%d t%d' % (sv, win, thick):
                continue
            o = op if sv == 'lu' else fem.make_op(name, N, nt, sv, tol=1e-8, mass=mass)
            best = None
            for _ in range(1 if sv == 'amg' else reps):
                o.reset()
                r = core.spancut(o, b, mu, l, u, tols=TOLS, window=win, thick=thick, maxsteps=200, prox=bool(px))
                if best is None or r.hist[-1][1] < best[0].hist[-1][1]:
                    best = (r, o.t, o.cycles)
            r, tp, cy = best
            report('spancut %s w%d t%d%s' % (sv, win, thick, ''.join(px)),
                   dict(sec={str(a): t for a, s, t in r.marks}, solves={str(a): s for a, s, t in r.marks}, pde_sec=tp, cycles=cy, steps=r.steps, truegap=gapx(r.x), setup_sec=o.t_setup),
                   'solves %s pde %.3f s cycles %d true gap %.1e' % ([s for a, s, t in r.marks], tp, cy, gapx(r.x)))

    def nested_spancut(prox=False):
        """nested iteration for SpanCut: the dual vector of the coarser grid is interpolated, enters S (one adjoint solve) and gives x0"""
        best = None
        for _ in range(reps):
            t0 = time.perf_counter()
            y = None
            for L, (o, bb, m, ll, uu) in enumerate(probs):
                o.reset()
                mem = x0 = None
                if y is not None:
                    mem = core.Memory(o)
                    yf = nw.prolong_obs(probs[L - 1][0], o)(y)
                    x0 = np.clip(-mem.add(yf) * mem.P[0] / m, ll, uu)
                last = L == len(probs) - 1
                ta, sa = time.perf_counter() - t0, o.cnt
                r = core.spancut(o, bb, m, ll, uu, tols=TOLS if last else (1e-4,), mem=mem, x0=x0, maxsteps=200, prox=prox)
                y = r.y
            if best is None or ta + r.hist[-1][1] < best[1] + best[0].hist[-1][1]:
                best = (r, ta, sa, o.t)
        r, ta, sa, tp = best
        report('spancut lu nested' + ' prox' * prox, dict(sec={str(a): t + ta for a, s, t in r.marks}, solves={str(a): s + sa for a, s, t in r.marks}, pde_sec=tp, coarse_sec=ta, steps=r.steps, truegap=gapx(r.x)),
               'fine solves %s coarse %.3f s true gap %.1e' % ([s + sa for a, s, t in r.marks], ta, gapx(r.x)))

    pr = [(o, bb, m, *c) for o, bb, m, _, _ in probs]
    mus = [m for m in 10. ** np.arange(0, -12, -1) if m > mu * 1.01]

    def run(lab, f, gap, reps=reps):
        if only and lab != only:
            return
        best = None
        for _ in range(reps):
            g = []
            _, rec, st = f(lambda p: (g.append(gap(p)), g[-1] <= 1e-6)[1])
            F = [r for r in rec if r['level'] == 99]
            if best is None or F[-1]['t'] < best[0][-1]['t']:
                best = (F, g, st, rec)
        F, g, st, rec = best
        d = dict(sec={}, newton={}, krylov={}, cycles={}, solves={}, cg=[r['cg'] for r in F], step=[round(float(r['step']), 3) for r in F], gaps=[float(x) for x in g],
                 fine_newton=len(F), coarse_sec=rec[len(rec) - len(F) - 1]['t'] if len(rec) > len(F) else 0.0, setups=st['setups'], t=[r['t'] for r in F])
        for t in TOLS:
            for r, x in zip(F, g):
                if x <= t:
                    for k, v in (('sec', r['t']), ('newton', r['newton']), ('krylov', r['krylov']), ('cycles', r['cycles']), ('solves', r.get('solves', 0))):
                        d[k][str(t)] = v
                    break
        # fine-grid Krylov iterations up to each tolerance: one costs two approximate sweeps, i.e. two "cheap solves"
        cum = np.cumsum(d['cg'])
        d['fine_krylov'] = {str(t): int(next((cum[i] for i, x in enumerate(g) if x <= t), -1)) for t in TOLS}
        report(lab, d, 'coarse %.3f fine krylov %s fine PDE solves %s last gap %.0e' % (d['coarse_sec'], list(d['fine_krylov'].values()), list(d['solves'].values()), g[-1]))

    def newtons():
        full = ref.io is None and ref.obs == 'all'

        def q2x(q):
            return gapx(np.clip(-q / mu, l, u))
        if full:
            nw.nested_newton(pr[:2], inner='dilu', maxit=1)
            P3 = (30., 10., 3.)
            todo = [('dilu', 1, .3, (), reps), ('dilu', 1, .3, P3, reps), ('dilu', 1, .1, (), reps), ('hypre', 1, .3, () if mu > 2e-6 else P3, 1)]
            if par and dim == 2 and not (name == 'par_cyl' and mu == 1e-5):
                todo = todo[:3]                                      # one V-cycle per block was slower than one DILU sweep in every test
            if par and dim == 2 and op.kap * op.tau * N ** 2 > 2:     # stiffer time steps: stronger block solvers
                todo = [('dilu', 1, .3, (), reps), ('dilu', 4, .3, (), reps), ('chol', 1, .3, (), 1), ('chol', 1, .1, (), 1), ('hypre', 1, .3, (), 1)]
            if only:
                todo = [('dilu', 1, .3, (), reps), ('dilu', 1, .1, (), reps)]
            if not par:
                todo = [('hypre', 1, .3, (), reps), ('hypre', 1, .3, P3, reps), ('hypre', 1, .1, (), reps)]
            for inner, nu, eta, path, rp in todo:
                run('schur-pcg %s%d eta%g%s' % (inner, nu, eta, ' path' if path else ''),
                    lambda stop: nw.nested_newton(pr, mus=mus, inner=inner, nu=nu, eta=eta, path=path, tol=1e-9, maxit=40, ctol=1e-3, cit=20, ls='exact', stop=stop), gapp, rp)
        else:
            nw.nested_newton(pr[:2], inner='dilu', gam=.1, maxit=1, ls='exact')
            for inner, nu, gam, dec, eta, path in (('dilu', 4, .3, .5, .1, ()), ('chol', 1, .3, .5, .1, ()), ('chol', 1, .1, .5, .1, ())):   # mu paths on every grid were slower here
                run('prox-schur-pcg %s%d g%g%s' % (inner, nu, gam, ' path' if path else ''),
                    lambda stop: nw.nested_newton(pr, mus=mus, path=path, ptol=.1, inner=inner, nu=nu, gam=gam, decay=dec, gmin=1e-2, eta=eta, tol=1e-12, maxit=20,
                                                  ctol=1e-3, cit=30, ls='exact', stop=stop), gapp, reps if N <= 32 or only else 1)
            if N <= 32:
                run('minres dilu2 gam.1 eta.01', lambda stop: nw.newton_minres(op, b, mu, *c, inner='dilu' if par else 'hypre', nu=2, gam=.1, eta=.01, maxit=15,
                    maxkry=100, level=99, stop=stop), gapp, 1)
        if N <= 32:                                                  # the cold start is dominated by the nested version
            run('reduced-ssn-cg lu eta0.3', lambda stop: nw.pdas_reduced(op, b, mu, l, u, eta=.3, stop=stop, maxit=40), q2x, 1)
        run('reduced-ssn-cg lu eta0.3 nested', lambda stop: nw.nested_reduced(probs, mus=mus, eta=.3, stop=stop, maxit=25, maxcg=80), q2x, reps if mu > 2e-5 or only else 1)
        if not par and full and dim == 2:
            if mass == 'lumped':
                run('direct schur nested', lambda stop: nw.nested_direct(pr, mus=mus, stop=stop), gapp)
                run('direct schur', lambda stop: nw.pdas_direct(op, b, mu, *c, form='schur', mus=mus[-2:], stop=stop), gapp)
            run('direct kkt', lambda stop: nw.pdas_direct(op, b, mu, *c, form='kkt', mus=mus[-2:], stop=stop), gapp, 1)
    if part == 'S':
        spancuts()
        if nl > 1 and only in (None, 'spancut lu nested'):
            nested_spancut()
    elif part == 'X':
        spancuts(prox=True)
        if nl > 1:
            nested_spancut(prox=True)
    else:
        newtons()
    row.update(reps=reps, peak_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20)
    assert row['methods'], 'unknown variant'
    with open(out, 'a') as f:
        f.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], a[3], int(a[4]), int(a[5]), float(a[6]), a[7], a[8] if len(a) > 8 else 'lumped', int(a[9]) if len(a) > 9 else 2, a[10] if len(a) > 10 else None)
