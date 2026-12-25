"""Theorem `hdet`: with full memory g_{N+1} <= g_1 prod_{i<=N} s_i^2/(mu+s_i^2), and with N' (number of regular iterations) in place of N if every second
iteration is a proximal step or uses an arbitrary direction.  Random dense problems with bounds, several spectra; nearly exact model steps.
usage: check_superlinear.py [number of problems]"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src"))
from spancut import spancut                                                                    # noqa: E402


class Mat:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


def main(K=400):
    worst, count, bad = {}, {}, 0
    for seed in range(K):
        g = np.random.default_rng(seed); m, n = int(g.integers(2, 30)), int(g.integers(2, 40)); k = min(m, n)
        s = [3 * (1. + np.arange(k)) ** -g.uniform(.5, 3), 10 * g.uniform(.2, .9) ** np.arange(k), np.sort(10 ** g.uniform(-2, 2, k))[::-1]][seed % 3]
        A = (np.linalg.qr(g.standard_normal((m, k)))[0] * s) @ np.linalg.qr(g.standard_normal((n, k)))[0].T
        mu, sc = 10 ** g.uniform(-4, 0), 10 ** g.uniform(-2, 1)
        b, l, u = A @ g.standard_normal(n) + .1 * g.standard_normal(m), -sc * g.random(n), sc * g.random(n)
        for name, opt, reg in (("full memory", {}, lambda N: N), ("proximal", dict(prox=True), lambda N: (N + 1) // 2), ("random directions", dict(direction=lambda r, x: g.standard_normal(m)), lambda N: (N + 1) // 2)):
            R = spancut(Mat(A), b, mu, l, u, tols=(1e-9,), maxsteps=150, inner=1e-6, **opt)
            U, L = np.array([h[2] for h in R.hist]), np.array([h[3] for h in R.hist])
            g1 = .5 * b @ b - L[0]
            s2 = np.r_[s ** 2, np.zeros(400)]
            for N in range(1, len(U)):
                gap, bound = U[N - 1] - L[N], g1 * np.prod(s2[:reg(N)] / (mu + s2[:reg(N)]))
                if gap > 1e-10 * abs(U[-1]):                                                   # above rounding and the errors of the model steps
                    q = gap / bound if bound > 0 else np.inf
                    worst[name] = max(worst.get(name, 0), q); count[name] = count.get(name, 0) + 1; bad += q > 1 + 1e-6
    for k in worst:
        print("%-18s %6d gaps checked, largest quotient gap / bound %.4f" % (k, count[k], worst[k]))
    print("violations:", bad)
    return bad


if __name__ == "__main__":
    sys.exit(int(main(*map(int, sys.argv[1:])) > 0))
