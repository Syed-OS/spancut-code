"""Stopping rule of the model step, |s_t| <= rho (2 g_t)^(1/2): the smallest rho for which it holds in all regular iterations of a run to the certified gap 1e-6
(hypothesis of Proposition `inexact`; the code tries 0.03 and accepts 0.09), and whether D(y_t) never decreases.  The 35 problems of rivals/compare.py.
usage: inner_rule.py I [VALID]     (I = index of the problem; VALID: index into the 32 problems of rivals/validation.py)"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rivals'))
import compare                                                                                  # noqa: E402
import spancut.core as core                                                                     # noqa: E402

name, (op, b, mu, l, u) = compare.problem(int(sys.argv[1]))
last, S, solve, G = [None], [], core.Model.solve, op.G


def recorded(self, *a, **k):
    r = solve(self, *a, **k); last[0] = (float(np.linalg.norm(r[3])), float(r[2]))
    return r


def product(x):
    S.append(last[0])
    return G(x)


core.Model.solve, op.G = recorded, product
x1 = np.clip(np.zeros(op.n), l, u); r1 = G(x1) - b; U1 = .5 * r1 @ (op.M(r1) if hasattr(op, 'M') else r1) + .5 * mu * x1 @ x1
for inner in (3e-2, 3e-4):
    for tag, kw in (('full', {}), ('prox', dict(prox=True)), ('prox w1 t10', dict(prox=True, window=1, thick=10))):
        S.clear(); last[0] = None; R = core.spancut(op, b, mu, l, u, tols=(1e-6,), maxsteps=1000, inner=inner, **kw)
        T = S[1:] if S[0] is None else S                                                        # the first product may belong to the start
        U = np.r_[U1, [h[2] for h in R.hist]][:len(T)]; s, D = np.array(T).T; q = s / np.sqrt(2 * np.maximum(U - D, 1e-300))
        reg = slice(0, None, 2 if kw.get('prox') else 1)
        # in the iterations with a proximal step the residual belongs to the proximal problem; only the regular ones count
        print('%-26s %-12s tolerance %g: %3d iterations, rho: largest %.4f, median %.4f; largest decrease of D(y_t) relative to the gap %.1e' % (
            name, tag, inner, len(T), q[reg].max(), np.median(q[reg]), max(0., np.max(-np.diff(D[reg]) / (U[reg][1:] - D[reg][1:])))), flush=True)
