"""One method on the whole task: for every data set go down the sequence mu_0 > mu_1 > ... until the discrepancy principle accepts.
usage: run_path.py OUTDIR name N method mode data noise tau [reps]
  method  reference
          spancut,...,mlT[,alt]                      two-level directions; alt: the residual in every other step
          spancut[,nested|,nest1][,reuse][,keepK]    nested: start from coarser grids for every mu, nest1: only for the first mu of a data set,
                                                     reuse: S is passed on, keepK: at 2K vectors S is reduced to K Ritz vectors, y and r
          newton,warm|nested|delta[,etaX][,recycleJ][,mlT] warm: start from the last mu, nested: from coarser grids, delta: last mu plus the change on
                                                     the coarser grid; recycleJ: preconditioner from J stored CG directions of earlier problems;
                                                     mlT: multilevel preconditioner, coarse problems solved to the relative accuracy T
          schur,dilu1|dilu4|chol1|hypre1[,etaX]      Newton-PCG on the adjoint Schur complement (observation in the whole domain only), start as delta;
                                                     "solves" counts its PCG iterations (two approximate sweeps each)
  mode    early: a rejected mu is left as soon as the rejection is certain, the accepted one is solved to a relative gap of 1e-4
          fixed: every problem is solved to a relative gap of 1e-4 (conventional)
  data    0-3 : data sets 0,1,2,3
SpanCut uses its certified gap.  Newton gets the best of two rules, both evaluated off the clock: its true gap (from a reference
solution) and its own certificate."""
import json
import os
import resource
import sys
import time
import numpy as np
from ident import MUS, Multilevel, Test, certify, core, data, fem, hierarchy, restrict, ssn, Clock  # noqa: E402,F401  (sets the path)
from spancut import newton as nw  # noqa: E402

TOL, CTOL = 1e-4, 1e-3


def spancut_path(ops, tr, B, D, tau, spec, mode, out, tol=TOL, alldown=False):
    op = ops[-1]
    lo, hi = op.cfg['box']
    lu = [(lo * o.sx, hi * o.sx) for o in ops]
    nest1 = 'nest1' in spec
    nested, reuse = 'nested' in spec or nest1, 'reuse' in spec
    keep = next((int(w[4:]) for w in spec if w.startswith('keep')), 0)
    kmax = 2 * keep
    opt = lambda name, v: next((float(w[len(name):]) for w in spec if w.startswith(name)), v)
    mem = [None] * len(ops)
    ml = Multilevel(ops, tr, opt('ml', 0)) if opt('ml', 0) else None
    for i, b, delta in zip(D[0], B, D[1]):
        prev = [None] * len(ops)
        bs = restrict(tr, b) if nested else [b]
        for j, mu in enumerate(MUS):
            op.reset()
            t0 = time.perf_counter()
            up = None
            for L in range(0 if nested and (j == 0 or not nest1) else len(ops) - 1, len(ops)):
                o, last = ops[L], L == len(ops) - 1
                bb = bs[L] if nested else b
                fresh = mem[L] is None or not reuse
                if fresh:
                    mem[L] = core.Memory(o, 32 if last else 16)
                p = None if fresh else prev[L]
                ex = [tr[L - 1].up(up) - bb] if up is not None else None
                start = (p['x'], p['r']) if p else (np.zeros(o.n), -bb) if ex else None
                if last:
                    tc = time.perf_counter() - t0
                    k0 = mem[L].k
                te = Test(tau * delta) if last else Test()
                w = certify(o, bb, mu, *lu[L], mem[L], te, tol if last else CTOL, start=start, c0=p['c'] if p else None, extra=ex,
                            kmax=kmax if last else 0, keep=keep, early=dict(early=True, fixed=False).get(mode, 'both'),
                            inner=opt('inner', 3e-2), ml=ml if last else None, L_=L, alt='alt' in spec)
                if L < len(ops) - 1:
                    up = w['cL'] @ mem[L].V[:len(w['cL'])] + bb
                prev[L] = w
            sec = time.perf_counter() - t0
            rho = float(np.sqrt(mem[L].dot(w['r'], w['r'])))
            dec = te.dec or ('accept' if rho <= te.T else 'reject')
            out(dict(data=i, j=j, mu=mu, dec=dec, certified=te.dec is not None, lo=te.lo / delta, hi=te.hi / delta, rho=rho / delta, rel=w['rel'], solves=op.cnt, sec=sec,
                     coarse=tc, pde=op.t, steps=w['steps'], stored=mem[L].k, L=w['L'], U=w['U'], newton=0), w, b)
            if dec == 'accept' and not alldown:
                break


def newton_path(ops, tr, B, D, tau, spec, mode, out, refs, chk):
    op = ops[-1]
    lo, hi = op.cfg['box']
    lu = [(lo * o.sx, hi * o.sx) for o in ops]
    kind = spec[1]
    eta = next((float(w[3:]) for w in spec if w.startswith('eta')), .3)
    rec = next((int(w[7:]) for w in spec if w.startswith('recycle')), 0)
    pairs = [] if rec else None
    cto = next((float(w[4:]) for w in spec if w.startswith('ctol')), CTOL)
    mlt = next((float(w[2:]) for w in spec if w.startswith('ml')), 0.)
    ml = Multilevel(ops, tr, mlt) if mlt else None
    for i, b, delta in zip(D[0], B, D[1]):
        bs = restrict(tr, b) if kind != 'warm' else [b]
        E = [None] * len(ops)                                          # last (e, q, state) on every grid for this data set
        for j, mu in enumerate(MUS):
            op.reset()
            st = dict(cg=0, newton=0)
            clk, res = Clock(), {}
            up = None
            for L in range(0 if kind != 'warm' else len(ops) - 1, len(ops)):
                o, last = ops[L], L == len(ops) - 1
                bb = bs[L] if kind != 'warm' else b
                q = None
                old = E[L]
                if up is not None:
                    e = up - bb
                    if kind == 'delta' and old is not None:            # last solution on this grid plus the change on the coarser grid
                        e = old[0] + up - old[2]
                elif old is not None:
                    e, q = old[0], old[1]
                else:
                    e = -bb
                upc = up
                if last:
                    clk.stop()
                    tc = clk.t
                    clk.go()
                    te = Test(tau * delta)
                    Lref = refs['%d %d' % (i, j)]['L']

                    def stop(e, q):
                        x = np.clip(-q / mu, *lu[-1])
                        r = chk.G(x) - b
                        rr, xx = r @ chk.M(r), x @ x
                        F = .5 * rr + .5 * mu * xx
                        gt = F - Lref
                        De = -.5 * e @ chk.M(e) - e @ chk.M(b) + .5 * mu * xx + q @ x
                        s = r + e
                        te.ball(np.sqrt(rr), 2 * gt)
                        te.ball(.5 * np.sqrt(s @ chk.M(s)), F - De - .25 * ((r - e) @ chk.M(r - e)))
                        res.update(rel=gt / F, rho=float(np.sqrt(rr)), U=F, L=De)
                        if mode == 'fixed':
                            return gt <= TOL * F
                        return te.dec == 'reject' or (te.dec == 'accept' and gt <= TOL * F)
                    e, q = ssn(o, bb, mu, *lu[L], e, q, eta=eta, stop=stop, clk=clk, st=st, pairs=pairs, recycle=rec, ml=ml, L=L)
                    clk.stop()
                else:
                    e, q = ssn(o, bb, mu, *lu[L], e, q, eta=eta, ctol=cto, maxit=10, clk=clk, st=dict(cg=0, newton=0), ml=None if 'finest' in spec else ml, L=L)
                    up = tr[L].up(e + bb)
                E[L] = (e, q, upc)
            dec = te.dec or ('accept' if res['rho'] <= te.T else 'reject')
            out(dict(data=i, j=j, mu=mu, dec=dec, certified=te.dec is not None, lo=te.lo / delta, hi=te.hi / delta, rho=res['rho'] / delta, rel=res['rel'], solves=op.cnt, sec=clk.t,
                     coarse=tc, pde=op.t, steps=st['newton'], cg=st['cg'], stored=5 + 5 * rec, L=res['L'], U=res['U'], newton=st['newton']), None, b)
            if dec == 'accept':
                break


def schur_path(ops, tr, B, D, tau, spec, mode, out, refs, chk):
    op = ops[-1]
    lo, hi = op.cfg['box']
    inner, nu = spec[1][:-1], int(spec[1][-1])
    eta = next((float(w[3:]) for w in spec if w.startswith('eta')), .3)
    Kc = nw.KKT(chk)
    clk = Clock()
    KB = [(nw.KKT(o), nw.Blocks(o, inner, nu)) for o in ops]
    nw.newton_schur(ops[0], restrict(tr, B[0])[0], .1, lo, hi, inner=inner, nu=nu, maxit=1, ls='exact')      # compilation
    pro = [nw.prolong(a, o) for a, o in zip(ops, ops[1:])]
    for i, b, delta in zip(D[0], B, D[1]):
        bs = restrict(tr, b)
        E = [None] * len(ops)
        for j, mu in enumerate(MUS):
            op.reset()
            st = dict(newton=0, krylov=0, cycles=0, setups=0)
            clk, res, up = Clock(), {}, None
            for L, o in enumerate(ops):
                last, old = L == len(ops) - 1, E[L]
                p = up if up is not None else np.zeros(o.N * o.nt) if old is None else old[0]
                if up is not None and old is not None:
                    p = old[0] + up - old[1]
                kw = dict(inner=inner, nu=nu, eta=eta, ls='exact', clk=clk, kkt=KB[L][0], blk=KB[L][1], keep=False)
                if last:
                    clk.stop()
                    tc, k0 = clk.t, st['krylov']
                    te = Test(tau * delta)
                    Lref = refs['%d %d' % (i, j)]['L']

                    def stop(p):
                        e, q = Kc.Winv(Kc.At(p)), (Kc.control(p, mu, lo, hi)[0] * chk.sx1).ravel()
                        x = np.clip(-q / mu, lo * chk.sx, hi * chk.sx)
                        r = chk.G(x) - b
                        rr, xx = r @ chk.M(r), x @ x
                        F = .5 * rr + .5 * mu * xx
                        gt = F - Lref
                        De = -.5 * e @ chk.M(e) - e @ chk.M(b) + .5 * mu * xx + q @ x
                        s = r + e
                        te.ball(np.sqrt(rr), 2 * gt)
                        te.ball(.5 * np.sqrt(s @ chk.M(s)), F - De - .25 * ((r - e) @ chk.M(r - e)))
                        res.update(rel=gt / F, rho=float(np.sqrt(rr)), U=F, L=De)
                        return gt <= TOL * F if mode == 'fixed' else te.dec == 'reject' or (te.dec == 'accept' and gt <= TOL * F)
                    done = stop(p)
                    clk.go()
                    if not done:
                        p, _, st = nw.newton_schur(o, bs[L], mu, lo, hi, p, st=st, tol=1e-10, maxit=40, stop=stop, **kw)
                    clk.stop()
                else:
                    p, _, st = nw.newton_schur(o, bs[L], mu, lo, hi, p, st=st, tol=CTOL, maxit=20, **kw)
                E[L] = (p, up)
                if not last:
                    up = pro[L](p)
            dec = te.dec or ('accept' if res['rho'] <= te.T else 'reject')
            out(dict(data=i, j=j, mu=mu, dec=dec, certified=te.dec is not None, lo=te.lo / delta, hi=te.hi / delta, rho=res['rho'] / delta, rel=res['rel'], solves=st['krylov'] - k0, sec=clk.t,
                     coarse=tc, pde=0., steps=st['newton'], stored=20, L=res['L'], U=res['U'], newton=st['newton']), None, b)
            if dec == 'accept':
                break


def main(outdir, name, N, method, mode, dat, noise, tau, reps=1):
    a, z = (dat.split('-') + [dat])[:2]
    idx = list(range(int(a), int(z) + 1))
    spec = method.split(',')
    levels = 1
    if 'warm' not in spec and (method == 'reference' or 'nested' in spec or 'nest1' in spec or 'delta' in spec or spec[0] == 'schur'):
        while N >> levels >= 16 and levels < 4:
            levels += 1
    ops, tr = hierarchy(name, N, levels)
    op = ops[-1]
    chk = fem.make_op(name, N, N, 'lu')
    S = [data(chk, i, noise, op.cfg['box'][1]) for i in idx]
    B, D = [s[0] for s in S], (idx, [s[1] for s in S])
    rf = os.path.join(outdir, 'reference_%s_%d_%g_%g.json' % (name, N, noise, tau))
    refs = json.load(open(rf)) if os.path.exists(rf) else {}
    load = os.getloadavg()[0]
    print('== %s N=%d %s %s data %s noise %g tau %g, load %.1f' % (name, N, method, mode, dat, noise, tau, load), flush=True)
    rows = []

    def out(r, w, b):
        rows.append(r)
        if method == 'reference':
            x = S[idx.index(r['data'])][2]
            r['err'] = float(np.linalg.norm(w['x'] - x) / np.linalg.norm(x))
            r['free'] = float(np.mean((w['x'] > 0) & (w['x'] < op.cfg['box'][1] * op.sx)))
            refs['%d %d' % (r['data'], r['j'])] = {k: r[k] for k in ('mu', 'L', 'U', 'lo', 'hi', 'dec', 'rel', 'err', 'free')}
            json.dump(refs, open(rf, 'w'), indent=1)
        else:
            t = refs.get('%d %d' % (r['data'], r['j']))
            r['ref_ok'] = bool(t and t['dec'] == r['dec'] and r['lo'] <= t['hi'] and t['lo'] <= r['hi'])
        print('  data %d mu %.2e %s%s |r*|/delta in [%.5f, %.5f] rel gap %.1e solves %3d steps %3d stored %3d time %.2f (coarse %.2f, pde %.2f)%s' % (
            r['data'], r['mu'], r['dec'], '' if r['certified'] else ' (not certified)', r['lo'], r['hi'], r['rel'], r['solves'], r['steps'], r['stored'], r['sec'], r['coarse'], r['pde'],
            ' err %.3f free %.3f' % (r['err'], r['free']) if 'err' in r else ''), flush=True)
    if method == 'reference':
        spancut_path(ops, tr, B, D, tau, ['nest1', 'reuse', 'keep30'], 'both', out, tol=1e-7, alldown=mode == 'all')
        return
    best = None
    for _ in range(reps):
        rows = []
        if spec[0] == 'spancut':
            o, bc = ops[0], restrict(tr, B[0])[0]                      # loads the compiled loops, off the clock
            certify(o, bc, MUS[3], *(v * o.sx for v in op.cfg['box']), core.Memory(o), Test(0.), 1e-2, kmax=6, keep=2, early=False)
            spancut_path(ops, tr, B, D, tau, spec, mode, out)
        elif spec[0] == 'schur':
            schur_path(ops, tr, B, D, tau, spec, mode, out, refs, chk)
        else:
            newton_path(ops, tr, B, D, tau, spec, mode, out, refs, chk)
        if best is None or sum(r['sec'] for r in rows) < sum(r['sec'] for r in best):
            best = rows
    rows = best
    tot = dict(problem=name, N=N, method=method, mode=mode, data=dat, noise=noise, tau=tau, reps=reps, load=load, n=op.n, m=op.m, sec=sum(r['sec'] for r in rows), solves=sum(r['solves'] for r in rows),
               coarse=sum(r['coarse'] for r in rows), pde=sum(r['pde'] for r in rows), problems=len(rows), stored=max(r['stored'] for r in rows), chosen=[r['mu'] for r in rows if r['dec'] == 'accept'],
               all_certified=all(r['certified'] for r in rows), agrees_with_reference=all(r['ref_ok'] for r in rows), peak_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20, rows=rows)
    print('  TOTAL %.2f s, %d solves on the fine grid, coarse %.2f s, %d problems, stored %d, chosen %s, certified %s, agrees %s, peak %.1f GB' % (
        tot['sec'], tot['solves'], tot['coarse'], len(rows), tot['stored'], ['%.1e' % m for m in tot['chosen']], tot['all_certified'], tot['agrees_with_reference'], tot['peak_gb']), flush=True)
    with open(os.path.join(outdir, 'runs.jsonl'), 'a') as f:
        f.write(json.dumps(tot) + '\n')


if __name__ == '__main__':
    a = sys.argv
    main(a[1], a[2], int(a[3]), a[4], a[5], a[6], float(a[7]), float(a[8]), int(a[9]) if len(a) > 9 else 1)
