"""Sequence test: J targets, same operator.  SpanCut keeps its memory; Newton starts from the previous solution or from a coarse grid.
usage: sequence.py OUT.jsonl part name N nt mu tol [J]     part: S or N.   SpanCut: certified gap, Newton: true gap of the clipped control."""
import json
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem, newton as nw  # noqa: E402


def targets(op, J):
    """bumps whose centre moves along a circle, with a changing time profile; amplitude 0.25"""
    X = op.geo['X'] if op.io is None else op.geo['X'][op.io]
    out = []
    for j in range(J):
        a = 2 * np.pi * j / J
        r2 = (X[:, 0] - .5 - .2 * np.cos(a)) ** 2 + (X[:, 1] - .5 - .2 * np.sin(a)) ** 2
        q = .25 * np.exp(-r2 / .03)
        if op.nobs == 1:
            out.append(q)
        else:
            T = np.arange(1, op.nt + 1) * op.tau
            out.append(np.outer(1 + np.sin(4 * T + a), q).reshape(-1))
    return out


def main(out, part, name, N, nt, mu, tol, J=12):
    nl = 1
    while N >> nl >= 8 and nt >> nl >= 4 and nl < 4:
        nl += 1
    ops = [fem.make_op(name, N >> j, nt >> j, 'lu') for j in range(nl - 1, -1, -1)]
    op, ref = ops[-1], fem.make_op(name, N, nt, 'lu')
    B = [targets(o, J) for o in ops]
    lo, hi = op.cfg['box']
    l, u = lo * op.sx, hi * op.sx
    K = nw.KKT(ref)
    Fs = []
    for b in B[-1]:
        Fs.append(core.spancut(ref, b, mu, l, u, tols=(1e-2 * tol,)).L)
    row = dict(part=part, problem=name, N=N, nt=nt, mu=mu, tol=tol, J=J, n=op.n, m=op.m, load=os.getloadavg()[0], methods={})
    print('== [%s] sequence %s N=%d nt=%d mu=%.0e tol=%.0e J=%d load %.1f' % (part, name, N, nt, mu, tol, J, row['load']), flush=True)

    def report(lab, sec, solves, extra=''):
        row['methods'][lab] = dict(sec=sec, solves=[int(s) for s in solves], total=sum(sec), total_solves=int(sum(solves)))
        print('  %-32s total %.2f s, solves %4d | per target s %s solves %s %s' % (lab, sum(sec), sum(solves), ' '.join('%.2f' % t for t in sec), list(map(int, solves)), extra), flush=True)

    def gapx(x, j):
        r = ref.G(x) - B[-1][j]
        return (.5 * r @ ref.M(r) + .5 * mu * x @ x - Fs[j]) / Fs[j]
    if part == 'S':
        for lab, reuse, w, th in (('spancut fresh', 0, 0, 0), ('spancut fresh w10 t10', 0, 10, 10), ('spancut reuse full', 1, 0, 0), ('spancut reuse w20 t20', 1, 20, 20)):
            mem, sec, sol = None, [], []
            for b in B[-1]:
                op.reset()
                t = time.perf_counter()
                r = core.spancut(op, b, mu, l, u, tols=(tol,), mem=mem, window=w, thick=th)
                sec.append(time.perf_counter() - t)
                sol.append(op.cnt)
                mem = r.mem if reuse else None
            report(lab, sec, sol, 'dim S %d' % r.mem.k)
    else:
        full = op.io is None and op.obs == 'all'
        if full:
            nw.newton_schur(op, B[-1][0], mu, lo, hi, inner='dilu', ls='exact', maxit=1)
            gp = lambda p, j: gapx((K.control(p, mu, lo, hi)[1] * ref.sx1).ravel(), j)
            for eta in (.3, .1):
                p, sec, kr = None, [], []
                for j, b in enumerate(B[-1]):
                    st = lambda p: gp(p, j) <= tol
                    if j == 0:
                        p, rec, s = nw.nested_newton([(o, B[i][0], mu, lo, hi) for i, o in enumerate(ops)], inner='dilu', eta=eta, ctol=1e-3, cit=20, ls='exact', stop=st, maxit=40)
                    else:
                        p, rec, s = nw.newton_schur(op, b, mu, lo, hi, p, inner='dilu', eta=eta, ls='exact', stop=st, maxit=40)
                    sec.append(rec[-1]['t']); kr.append(2 * rec[-1]['krylov'])
                report('schur-pcg dilu1 eta%g warm' % eta, sec, kr, '(solves = approximate sweeps)')
                sec, kr = [], []
                for j, b in enumerate(B[-1]):
                    p, rec, s = nw.nested_newton([(o, B[i][j], mu, lo, hi) for i, o in enumerate(ops)], mus=[10 * mu], inner='dilu', eta=eta, ctol=1e-3, cit=20, ls='exact', stop=lambda p: gp(p, j) <= tol, maxit=40)
                    sec.append(rec[-1]['t']); kr.append(2 * s['fine_krylov'])
                report('schur-pcg dilu1 eta%g nested' % eta, sec, kr, '(solves = approximate sweeps)')
        else:
            pr = lambda j: [(o, B[i][j], mu, lo, hi) for i, o in enumerate(ops)]
            gp = lambda p, j: gapx((K.control(p, mu, lo, hi)[1] * ref.sx1).ravel(), j)
            nw.nested_newton(pr(0)[:2], inner='dilu', gam=.1, maxit=1, ls='exact')
            sec, kr = [], []
            for j, b in enumerate(B[-1]):
                p, rec, s = nw.nested_newton(pr(j), mus=[10 * mu], inner='dilu', nu=4, gam=.3, decay=.5, gmin=1e-2, eta=.1, tol=1e-12, maxit=20,
                                             ctol=1e-3, cit=30, ls='exact', stop=lambda p: gp(p, j) <= tol)
                sec.append(rec[-1]['t']); kr.append(8 * s['fine_krylov'])
            report('prox-schur-pcg dilu4 g0.3 nested', sec, kr, '(solves = approximate sweeps)')
        gq = lambda q, j: gapx(np.clip(-q / mu, l, u), j)
        for eta in (.3, .1):
            e, sec, kr = None, [], []
            for j, b in enumerate(B[-1]):
                e, rec, s = nw.pdas_reduced(op, b, mu, l, u, eta=eta, e=e, stop=lambda q: gq(q, j) <= tol)
                sec.append(rec[-1]['t']); kr.append(s['solves'])
            report('reduced-ssn-cg eta%g warm' % eta, sec, kr)
        sec, kr = [], []
        for j, b in enumerate(B[-1]):
            e, rec, s = nw.nested_reduced([(o, B[i][j], mu, lo * o.sx, hi * o.sx) for i, o in enumerate(ops)], mus=[10 * mu], eta=.3, stop=lambda q: gq(q, j) <= tol)
            sec.append(rec[-1]['t']); kr.append(s['solves'])
        report('reduced-ssn-cg eta0.3 nested', sec, kr)
    with open(out, 'a') as f:
        f.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], a[3], int(a[4]), int(a[5]), float(a[6]), float(a[7]), int(a[8]) if len(a) > 8 else 12)
