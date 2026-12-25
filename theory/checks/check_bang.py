"""Bang-bang theorem: (1) the localized Weyl assumption s_k(G chi_I)^2 <= C |I| k^{-a}, a = 2s/d, for irregular I;  (2) the staged scheme with constructed solution:
values outside I_nu frozen, stage counts <= 2+2k+log7 sqrt(1+s_{k+1}(G chi_I)^2/nu), certified gap versus N; (3) kappa = 2."""
import numpy as np
from common import model, seg, orth, BoxR
rng = np.random.default_rng(2)


def volterra(n): return np.tril(np.ones((n, n))) / n                                     # Euclidean coordinates, |x|_2/sqrt n = L2 norm; s=1,d=1 -> a=2
def poisson1(n): h = 1 / (n + 1); return np.linalg.inv((2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)) / h ** 2)      # s=2,d=1 -> a=4
def poisson2(m): h = 1 / (m + 1); L = (2 * np.eye(m) - np.eye(m, k=1) - np.eye(m, k=-1)) / h ** 2; return np.linalg.inv(np.kron(L, np.eye(m)) + np.kron(np.eye(m), L))  # a=2


if __name__ == "__main__":
    for name, G, a, per in (("Volterra 1D", volterra(500), 2, None), ("Poisson 1D", poisson1(500), 4, None), ("Poisson 2D", poisson2(24), 2, 24)):
        n = G.shape[1]; w = []
        for fr in (1., .5, .2, .05, .02):
            for typ in ("random", "period", "block"):
                q = max(int(fr * n), 4); I = rng.choice(n, q, replace=False) if typ == "random" else (np.arange(0, n, max(int(1 / fr), 1)) if typ == "period" else np.arange(q) + (n - q) // 2)
                s = np.linalg.svd(G[:, I], compute_uv=False)[:max(len(I) // 3, 2)]; w.append((s ** 2 * np.arange(1, len(s) + 1.) ** a / (len(I) / n)).max())
        print("%-12s a=%d: sup_k s_k^2 k^a/|I| over 15 sets between %.3g and %.3g" % (name, a, min(w), max(w)))
    n = 1024; k = np.minimum(np.arange(n), n - np.arange(n)); x = (np.arange(n) + .5) / n; R = np.sqrt(n)                        # l=-1, u=1, c=0
    for sm, kap, amp in ((.75, 1, 3e-3), (1., 1, 3e-3), (.75, 2, 3e-3), (1., 1, 3e-5)):    # periodic operator (1+|k|)^{-sm}: a = 2 sm
        G = np.real(np.fft.ifft((1. + k)[:, None] ** -sm * np.fft.fft(np.eye(n), axis=0), axis=0)); G = (G + G.T) / 2; a = 2 * sm
        c = rng.normal(size=8); ps = sum(c[j] * np.cos(2 * np.pi * (j + 1) * x + j * j) for j in range(8)); ps /= abs(ps).max()
        if kap == 2: ps = np.sign(ps) * np.sqrt(abs(ps))
        ps *= amp; ys = np.linalg.solve(G, ps); xs = -np.sign(ps); b = G @ xs - ys; Fs = .5 * ys @ ys       # x* minimizes F over the box, F* = |y*|^2/2 + 0
        F = lambda z: .5 * np.sum((G @ z - b) ** 2); Fs = F(xs); gam = np.sqrt((G ** 2).sum(0).max())
        xh = np.zeros(n); V = (-b / np.linalg.norm(b))[:, None]; y = np.zeros(n); nu = 2 * F(xh) / (7 * n); N = 0; rows = []; bad = viol = 0
        while N < 230 and len(rows) < 13:
            r = BoxR(nu, -1., 1.); Iset = abs(ps) <= 4 * gam * R * np.sqrt(nu) + nu; ref = None; it = 0
            sI = np.r_[np.linalg.svd(G[:, Iset], compute_uv=False), 0] if Iset.any() else np.zeros(1)
            while True:
                it += 1; cc, x1, L = model(r, G.T @ V, V.T @ b, V.T @ y); y = V @ cc
                ref = x1 if ref is None else ref; viol += int(np.any(abs(x1 - ref)[~Iset] > 1e-9)); d = x1 - xh
                xh = xh + min(1, max(0, -((G @ d) @ (G @ xh - b) + nu * xh @ d) / (np.sum((G @ d) ** 2) + nu * d @ d + 1e-300))) * d
                v, dl = orth(V, G @ x1 - b - y)
                if dl > 1e-11 * np.linalg.norm(b): V = np.c_[V, v]
                if F(xh) + r.val(xh) - L <= .5 * nu * n or it > 100: break
            N += it; q = np.arange(len(sI)); bd = (2 + 2 * q + np.log(7) * np.sqrt(1 + sI ** 2 / nu)).min(); bad += it > bd
            Dy = -.5 * y @ y - y @ b - np.abs(G.T @ y).sum(); rows.append((N, it, bd, Iset.mean(), (F(xh) - Dy) / F(np.zeros(n)))); nu /= 4
        rows = np.array(rows); g, NN = rows[:, 4], rows[:, 0]; j = np.flatnonzero((g > 1e-13) & (rows[:, 3] < 1) & (rows[:, 3] > 5 / n))
        print("a=%.1f kappa=%d max|p*|=%.0e | frozen-value violations %d | stages above their bound %d" % (a, kap, amp, viol, bad))
        for lab, col, f in (("N", 0, "%7d"), ("its", 1, "%7d"), ("bound", 2, "%7.1f"), ("|I_nu|", 3, "%7.3f"), ("gap/F(0)", 4, "%7.0e")): print("   %-9s" % lab, " ".join(f % v for v in rows[:, col]))
        if len(j) > 2: print("   slope log gap / log N over the stages with 0 < |I_nu| < 1: %.1f   (theorem %s, general theorem %.1f)" % (np.polyfit(np.log(NN[j]), np.log(g[j]), 1)[0], "%.1f" % (-2 * (a + 2) / (2 - kap)) if kap < 2 else "-inf", -(a + 2)))
