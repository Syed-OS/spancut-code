"""Condition of Proposition `inexact` for the version with proximal steps (every second iteration regular) on the 35 problems of rivals/compare.py.
usage: inner_accuracy_prox.py I     (I = index of the problem)
For two tolerances of the model step: products until the certified gaps 1e-2, 1e-4, 1e-6, inner iterations, and the largest quotient
|s_t| / min(delta_{t'} p_{t'}^{-1/2}, delta_t p_t^{-1/2}) over the regular iterations t, t' = previous regular one (the proposition needs a value below 1/7)."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rivals'))
import compare                                                                                  # noqa: E402
import spancut.core as core                                                                     # noqa: E402

name, (op, b, mu, l, u) = compare.problem(int(sys.argv[1]))
last, S, Z, solve, G = [None], [], [], core.Model.solve, op.G


def recorded(self, *a, **k):
    r = solve(self, *a, **k); last[0] = float(np.linalg.norm(r[3]))
    return r


def product(x):
    z = G(x); S.append(last[0]); Z.append(z - b)
    return z


core.Model.solve, op.G = recorded, product
for inner in (3e-2, 3e-4):
    S.clear(); Z.clear(); mem = core.Memory(op)
    R = core.spancut(op, b, mu, l, u, tols=(1e-2, 1e-4, 1e-6), maxsteps=500, inner=inner, prox=True, mem=mem)
    k = mem.k; P = mem.P[:k]; A = np.eye(k) + P @ P.T / mu
    if k != R.steps or len(S) != R.steps:
        raise SystemExit('unexpected number of vectors or products: %d %d %d' % (k, len(S), R.steps))
    p = np.diag(np.linalg.cholesky(A)) ** 2                                                     # p[j]: ratio of the determinants of the leading minors
    reg = range(1, R.steps, 2)                                                                  # iterations 1, 3, ... whose residual was added; vector number t (from 0)
    tau = np.array([mem.dot(mem.V[t], Z[t - 1]) / np.sqrt(p[t]) for t in reg]); s = np.array([S[t - 1] for t in reg])
    q = s / np.minimum(tau, np.r_[np.inf, tau[:-1]])
    print('%-26s tolerance %g: products %s, inner iterations %4d, largest quotient %.3f, condition holds in %d of %d regular steps' % (
        name, inner, '/'.join('%d' % m[1] for m in R.marks), R.newton, q.max(), (q < 1 / 7).sum(), len(q)), flush=True)
