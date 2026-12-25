"""Proposition `inexact` (stopping rule of the model step relative to the gap): |s_t| <= rho (2 g_t)^(1/2) and D(y_t) does not decrease.  Own implementation of the method,
which does not use the package.  The model steps are made as bad as the rule permits: from the maximizer on S_t we move along a direction in S_t (random, back to the previous
point, or the one in which D is curved most) until the rule or the monotonicity becomes sharp.  Optionally random vectors in place of the residual in random iterations.
Checked: every regular step, the bound with the product over the singular values, and the exponential bound for all k and a grid of c.
usage: check_inexact_rule.py [number of problems]"""
import sys
import numpy as np


def solve(P, gb, mu, l, u, c):
    """maximizer of D on S_t in coordinates: min |c|^2/2 + c.gb - min_x (r(x) + c.P x), projected Newton with line search"""
    def ev(c):
        q = c @ P; x = np.clip(-q / mu, l, u); return .5 * c @ c + c @ gb - .5 * mu * x @ x - q @ x, c + gb - P @ x, x
    f, g, x = ev(c)
    for _ in range(200):
        if np.linalg.norm(g) < 1e-13 * (1 + np.linalg.norm(gb)):
            break
        a = (x > l) & (x < u); d = -np.linalg.solve(np.eye(len(c)) + P[:, a] @ P[:, a].T / mu, g); s = 1.
        while s > 1e-12:
            fn, gn, xn = ev(c + s * d)
            if fn <= f + 1e-4 * s * (g @ d) or np.linalg.norm(gn) < .5 * np.linalg.norm(g):
                break
            s /= 2
        c, f, g, x = c + s * d, fn, gn, xn
    return c, ev


def main(K=400):
    nstep = nprob = bad = 0; q1, q2, q3, used = [], [], [], []
    for seed in range(K):
        g = np.random.default_rng(seed); m, d = int(g.integers(3, 30)), int(g.integers(4, 60)); k = min(m, d)
        s = 3 * (1. + np.arange(k)) ** -g.uniform(.2, 2.5) * np.where(np.arange(k) < g.integers(0, 4), 30, 1); s = np.sort(s)[::-1]
        A = (np.linalg.qr(g.standard_normal((m, k)))[0] * s) @ np.linalg.qr(g.standard_normal((d, k)))[0].T
        mu, sc = 10 ** g.uniform(-3, 0), 10 ** g.uniform(-2, 1); b = A @ g.standard_normal(d) + .1 * g.standard_normal(m); l, u = -sc * g.random(d), sc * g.random(d)
        F = lambda x: .5 * np.sum((A @ x - b) ** 2) + .5 * mu * x @ x                                                                                       # noqa: E731
        for rho in (.9, .3, .09, .03, .003):
            for skip in (0., .5):
                xh = np.clip(np.zeros(d), l, u); r0 = A @ xh - b; V = (r0 / np.linalg.norm(r0))[None]; L0 = -np.inf; c = np.zeros(1); G = []; Nr = 0; fac = []; H = []
                for t in range(1, min(m, 40) + 1):
                    P, gb = V @ A, V @ b; c = np.r_[c, np.zeros(len(V) - len(c))]; cs, ev = solve(P, gb, mu, l, u, c); fs = ev(cs)[0]; UU = F(xh)
                    if (UU + fs) < 1e-11 * abs(UU):
                        break
                    regular = g.random() >= skip or t == 1
                    kind = g.integers(3); w = g.standard_normal(len(c)) if kind == 0 else c - cs if kind == 1 and np.linalg.norm(c - cs) > 0 else np.linalg.eigh(P @ P.T)[1][:, -1]
                    w = w / np.linalg.norm(w)
                    ok = lambda a: -ev(cs + a * w)[0] >= L0 and np.linalg.norm(ev(cs + a * w)[1]) <= rho * np.sqrt(2 * (UU + ev(cs + a * w)[0]))            # noqa: E731
                    if not ok(0.):                                                                                                                           # rounding level
                        break
                    lo, hi = 0., 1e-8
                    while ok(hi) and hi < 1e8:
                        lo, hi = hi, 2 * hi
                    for _ in range(40):
                        z = .5 * (lo + hi); lo, hi = (z, hi) if ok(z) else (lo, z)
                    cn = cs + lo * w; f, gr, x = ev(cn); L = -f; gt = UU - L; G.append((gt, Nr)); used.append(np.linalg.norm(gr) / np.sqrt(2 * gt) / rho)
                    c, L0 = cn, L; y = cn @ V
                    if regular:
                        res = A @ x - b; v = res - V.T @ (V @ res); v -= V.T @ (V @ v); de = np.linalg.norm(v)
                        if de < 1e-9 * np.linalg.norm(res):
                            break
                        v /= de; dx = x - xh; Gx = A @ dx; e2 = mu * dx @ dx + Gx @ Gx; h = de ** 2 / e2; th = np.clip(-((A @ xh - b) @ Gx + mu * xh @ dx) / e2, 0, 1)
                        xn = xh + th * dx; bound = (rho ** 2 + (1 - rho ** 2) * h) * gt; q1 += [(F(xn) - L) / bound] * int(gt > 1e-7 * abs(UU)); bad += F(xn) - L > bound * (1 + 1e-9) + 1e-12 * abs(UU); nstep += 1
                        xh = xn; Nr += 1
                    else:
                        v = g.standard_normal(m)
                        if len(V) == m:
                            break
                        v -= V.T @ (V @ v); v -= V.T @ (V @ v); v /= np.linalg.norm(v)
                    V = np.r_[V, v[None]]
                nprob += 1; lam = s ** 2 / mu; Pk = 1 + np.r_[lam, 0.]; be = np.r_[(lam + rho ** 2) / (lam + 1), np.full(50, rho ** 2)]
                for gt, N in G[1:]:
                    if gt < 1e-10 * abs(F(xh)):
                        continue
                    B = G[0][0] * np.prod(be[:N]); q2.append(gt / B); bad += gt > B * (1 + 1e-7)
                    for C in (.02, .1, .3, .6):
                        Th = .25 * (1 + np.sqrt(1 + 8 * Pk / (1 - C))); E = np.min(-(N - 2 * np.arange(len(Pk)) - .5) / Th) + 9 * rho ** 2 * N / C
                        q3.append(gt / G[0][0] / np.exp(min(E, 100.))); bad += q3[-1] > 1 + 1e-7
    print("%d runs, %d regular steps, share of the permitted residual that was used: median %.2f; largest quotients gap / bound: one step %.4f, product over the singular values %.4f, exponential bound %.4f; violations: %d"
          % (nprob, nstep, np.median(used), max(q1), max(q2), max(q3), bad))
    return bad


if __name__ == "__main__":
    sys.exit(int(main(*map(int, sys.argv[1:])) > 0))
