"""Corollary `pen`: G = (S, sqrt(w_j) <c_j,.>), j <= m.  Checks s_{k+m}(G) <= s_k(S) for all k and the bound for the gap with P_k(S), for weights up to 1e8,
in random problems with bounds, with the package.   usage: check_penalty.py [number of problems]"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src"))
from spancut import spancut                                                                     # noqa: E402


class Op:
    def __init__(s, A):
        s.A, s.cnt = A, 0; s.m, s.n = A.shape

    def G(s, x):
        s.cnt += 1; return s.A @ x

    def Gt(s, y):
        s.cnt += 1; return s.A.T @ y


bad = nb = 0; q1, q2, its = [], [], {}
for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60):
    g = np.random.default_rng(seed); p, n, m = 40, 70, int(g.integers(1, 8)); sv = (1. + np.arange(p)) ** -g.uniform(.3, 1.5); mu = 10 ** g.uniform(-3.5, -1)
    S = np.linalg.qr(g.standard_normal((p, p)))[0] * sv @ np.linalg.qr(g.standard_normal((n, p)))[0].T; C = g.standard_normal((m, n)) / np.sqrt(n); u = g.random(n)
    x0 = .75 * u; z = S @ g.standard_normal(n)
    for w in (0., 1., 1e4, 1e8):
        ws = w * g.uniform(.1, 1, m); G = np.r_[S, np.sqrt(ws)[:, None] * C]; b = np.r_[z, np.sqrt(ws) * (C @ x0)]; s = np.linalg.svd(G)[1]
        q1.append(np.max(s[m:p] / sv[:p - m])); r = spancut(Op(G), b, mu, np.zeros(n), u, tols=(1e-7,), maxsteps=300, inner=1e-4); its.setdefault(w, []).append(r.steps)
        U, L = np.array([h[2] for h in r.hist]), np.array([h[3] for h in r.hist]); xh = np.zeros(n); g1 = .5 * b @ b - L[0]; P = 1 + np.r_[sv, 0] ** 2 / mu; k = np.arange(p + 1)
        for N in range(1, len(U)):                                                               # U[N-1] = F(xh_{N+1}), L[N] = L_{N+1}
            B = g1 * np.exp(-np.max((N - 2 * (k + m) - .5) / (np.sqrt(P / 2) + .5))); gap = U[N - 1] - L[N]; nb += 1; q2.append(gap / B); bad += gap > B * (1 + 1e-6) + 1e-9 * abs(U[N])
print("largest quotient s_{k+m}(G) / s_k(S): %.6f; %d gaps, largest quotient gap / bound %.3f, violations %d; iterations for the gap 1e-7, median and maximum: %s"
      % (max(q1), nb, max(q2), bad, ", ".join("w %g: %d %d" % (w, np.median(v), max(v)) for w, v in its.items())))
