"""Prototype: subspace minimisation of the dual function Phi(p) of the all-at-once system (see spancut/newton.py) with
preconditioned search directions z = S_hat(chi)^{-1} grad Phi(p).

With the preconditioner S_hat = A W^{-1} A' (exact PDE solves, no shift) the new direction is A^{-T} W (y - G u): this is SpanCut.
With the matching shift Lam(chi) and one cheap sweep per time block, a step costs two approximate sweeps instead of two PDE
solves, and the relevant spectrum is that of S_hat^{-1} S instead of I + GG*/mu.  -Phi(p) is a valid lower bound for every p."""
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem, newton as nw  # noqa: E402


def model_step(P, gb, mu, l, u, c, tol, maxit=100):
    """max_c  -|c|^2/2 - <c, gb> + min_{l<=x<=u} mu/2 |x|^2 + <P'c, x>  by a damped semismooth Newton method.
    returns c, x, value, gradient norm, number of Newton steps."""
    def ev(c):
        q = c @ P
        x = np.clip(-q / mu, l, u)
        return x, .5 * c @ c + c @ gb - .5 * mu * x @ x - q @ x
    x, f = ev(c)
    for it in range(maxit):
        g = c + gb - P @ x
        ng = np.linalg.norm(g)
        if ng <= tol:
            break
        Pi = P[:, (x > l) & (x < u)]
        d = -np.linalg.solve(np.eye(len(c)) + Pi @ Pi.T / mu, g)
        a = 1.0
        while True:
            xn, fn = ev(c + a * d)
            if fn <= f + 1e-4 * a * (g @ d) or a < 1e-8:
                break
            a *= .5
        if a < 1e-8:
            break
        c, x, f = c + a * d, xn, fn
    return c, x, -f, ng, it


def precond_span(op, yd, mu, lo, hi, p=None, inner='dilu', nu=1, cap=8, keepd=3, maxit=200, shift=True, inner_tol=3e-2, clk=None, stop=None, tol=1e-9,
                 kkt=None, blk=None, level=99, refresh=1):
    clk = clk or nw.Clock()
    K = kkt or nw.KKT(op)
    Bk = blk or nw.Blocks(op, inner, nu)
    nt, N, nn = K.nt, K.N, K.nn
    sw = 1 / np.sqrt(K.wd.ravel())
    box = core.Box(mu, lo * op.sx, hi * op.sx)
    V, P, Z = np.empty((cap, nn)), np.empty((cap, op.n)), np.empty((cap, nn))
    k = 0
    ydw = yd / sw
    c = np.zeros(0)
    rec = []
    c0 = Bk.cycles
    inside = 0

    def add(z):
        nonlocal k
        v = K.At(z) * sw
        n0 = np.linalg.norm(v)
        for _ in range(2):
            h = V[:k] @ v
            v -= h @ V[:k]
            z = z - h @ Z[:k]
        nv = np.linalg.norm(v)
        if nv <= 1e-10 * n0:
            return False
        V[k] = v / nv
        Z[k] = z / nv
        P[k] = (Z[k].reshape(nt, N) if op.Bdiag is not None else op.BtP(Z[k].reshape(nt, N)) / op.D).reshape(-1) * op.sx
        k += 1
        return True
    if p is not None and p.any():
        add(p)
        c = np.array([np.linalg.norm(K.At(p) * sw)])
    phi = np.inf
    gn0 = None
    for it in range(maxit):
        if k:
            gb = V[:k] @ ydw
            tolr = inner_tol * (dl if it else np.linalg.norm(gb))
            c, x, L, ng, ni = model_step(P[:k], gb, mu, box.l, box.u, np.r_[c, np.zeros(k - len(c))], tolr)
            inside += ni
            p, ap = c @ Z[:k], c @ V[:k]
            chi = (x > box.l) & (x < box.u)
        else:
            p, ap, x, chi, L = np.zeros(nn), np.zeros(nn), np.zeros(op.n), np.ones(op.n, bool), 0
        u = (x / op.sx).reshape(nt, -1)
        g = K.A(yd + ap * sw) - K.BU(u)
        gn = np.linalg.norm(g)
        gn0 = gn0 or gn
        clk.stop()
        rec.append(dict(t=clk.t, it=it, k=k, cycles=Bk.cycles - c0, dual=L, p=p, level=level, res=gn / gn0))
        clk.go()
        if gn <= tol * gn0 or nw._halt(clk, stop, p):
            break
        if it % refresh == 0:
            Bk.setup(K.lam(chi.reshape(nt, -1).astype(float) * (1.0 if shift else 0.0), mu)[0])
        w = Bk.sweep(g.reshape(nt, N), False)
        w *= K.wd
        z = Bk.sweep(w, True).reshape(-1)
        dl = np.sqrt(max(g @ z, 0))
        if k == cap:                                                     # keep the current point and the last directions
            C = np.c_[c / np.linalg.norm(c), np.eye(k)[:, k - keepd:]]
            q, _ = np.linalg.qr(C)
            j = q.shape[1]
            V[:j], P[:j], Z[:j] = q.T @ V[:k], q.T @ P[:k], q.T @ Z[:k]
            c = q.T @ c
            k = j
        add(z)
    return p, rec, dict(steps=len(rec), inside=inside, cycles=Bk.cycles - c0)


def nested_span(probs, ctol=1e-3, **kw):
    clk = nw.Clock()
    p = None
    rec = []
    for L, (op, yd, mu, lo, hi) in enumerate(probs):
        last = L == len(probs) - 1
        p, r, st = precond_span(op, yd, mu, lo, hi, p, clk=clk, level=99 if last else L, **(kw if last else dict(kw, stop=None, tol=ctol)))
        rec += r
        if not last:
            p = nw.prolong(op, probs[L + 1][0])(p)
    return p, rec, st


def main(name, N, nt, mu, tk, levels, inner, nu):
    """Seconds, steps and sweeps per time step to true gaps 1e-2 / 1e-4 / 1e-6, for several memory limits."""
    P = [fem.make_problem(name, N >> j, max(nt >> j, 1), mu, tk, solver='lu') for j in range(levels - 1, -1, -1)]
    op, b, _, l, u = P[-1]
    box = op.cfg['box']
    Fs = core.spancut(op, b, mu, l, u, tols=(1e-9,)).L
    K = nw.KKT(op)

    def gap(p):
        x = (K.control(p, mu, *box)[1] * op.sx1).ravel()
        d = op.G(x) - b
        return (.5 * d @ op.M(d) + .5 * mu * x @ x - Fs) / Fs

    pr = [(o, bb, m, *box) for o, bb, m, _, _ in P]
    for cap, kd in ((5, 2), (8, 3), (12, 5), (20, 8), (100, 8)):
        best = None
        for _ in range(2):
            g = []
            p, rec, st = nested_span(pr, inner=inner, nu=nu, cap=cap, keepd=kd, stop=lambda p: (g.append(gap(p)), g[-1] <= 1e-6)[1])
            F = [r for r in rec if r['level'] == 99]
            o = {t: next(((round(r['t'], 3), r['it'], r['cycles'] // op.nt) for r, x in zip(F, g) if x <= t), None) for t in (1e-2, 1e-4, 1e-6)}
            if best is None or F[-1]['t'] < best[0]:
                best = (F[-1]['t'], o)
        print('span', inner, nu, 'cap', cap, 'keep', kd, '(sec, steps, cycles/nt):', best[1], flush=True)


if __name__ == '__main__':
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]), float(a[4]), a[5], int(a[6]), a[7], int(a[8]))
