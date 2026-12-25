"""Attempts to violate the stage counts in Theorem bang, kappa < 1, = 1, > 2: periodic operators (a = 2 sm), constructed solution.
Checked in every iteration: frozen values outside I_nu, |x_{t+1}-x*|_1 and |xh_t-x*|_1 <= explicit bounds, delta_t <= gamma |x_{t+1}-xh_t|_1,
decrease of the gap (if the model step was solved, residual^2 < 1e-6 gap); per stage: count <= count from the growth bound and <= 2k+5/2+log7 Theta_k (hence <= 2k+3+3(..)^{1/2})."""
import time, numpy as np
from common import model, orth, BoxR
def growth_L1(ap, val):                      # largest |x-x*|_1 with sum |p*||x-x*| <= val, |x-x*| <= 2 (sorted ap)
    c = np.cumsum(2 * ap); i = np.searchsorted(c, val); return 2 * len(ap) if i >= len(ap) else 2 * i + (val - (c[i - 1] if i else 0)) / max(ap[i], 1e-300)
n = 1024; f = np.minimum(np.arange(n), n - np.arange(n)); x = (np.arange(n) + .5) / n; R = np.sqrt(n); rng = np.random.default_rng(3)
print("e1 = 1/(1-kappa), e2 = 2(a+2)/(2-kappa); beta = 1/max(e1,e2); a stage may need O(nu^-beta) iterations")
for sm, kap, amp in ((.55, .2, 1e-3), (.55, .5, 1e-3), (.55, .8, 1e-3), (1., .5, 1e-4), (.55, 1., 1e-3), (.55, 2.5, 1e-3)):
    G = np.real(np.fft.ifft((1. + f)[:, None] ** -sm * np.fft.fft(np.eye(n), axis=0), axis=0)); G = (G + G.T) / 2; a = 2 * sm; t0 = time.time()
    w = rng.normal(size=160); ps = sum(w[j] * np.cos(2 * np.pi * (j + 1) * x + j * j) for j in range(160)); ps = amp * np.sign(ps) * (abs(ps) / abs(ps).max()) ** (1 / kap)
    ys = np.linalg.solve(G, ps); xs = -np.sign(ps); b = G @ xs - ys; F = lambda z: .5 * np.sum((G @ z - b) ** 2); Fs = F(xs)
    gam = np.sqrt((G ** 2).sum(0).max()); ap = np.sort(abs(ps)); xh = np.zeros(n); V = (-b / np.linalg.norm(b))[:, None]; y = np.zeros(n)
    nu = 2 * F(xh) / (7 * n); N = 0; rows = []; bad = np.zeros(6, int); skip = 0
    while N < 400 and len(rows) < 17 and time.time() - t0 < 9.5:
        r = BoxR(nu, -1., 1.); I = abs(ps) <= 4 * gam * R * np.sqrt(nu) + nu; it = 0; B1 = 2 * I.sum(); B2 = growth_L1(ap, 4 * nu * n)
        dmax = (gam * (B1 + B2)) ** 2; gl = None
        while True:
            it += 1; cc, x1, L = model(r, G.T @ V, V.T @ b, V.T @ y); y = V @ cc; g = F(xh) + r.val(xh) - L
            if gl is None: h, T = max(g, 3.5 * nu * n), 0
            bad[0] += np.any(abs(x1 - xs)[~I] > 1e-8); bad[1] += abs(x1 - xs).sum() > B1 * (1 + 1e-9); bad[2] += abs(xh - xs).sum() > B2 * (1 + 1e-9)
            v, dl = orth(V, G @ x1 - b - y); bad[3] += dl > gam * abs(x1 - xh).sum() * (1 + 1e-9) + 1e-12
            d = x1 - xh; xh = xh + min(1, max(0, -((G @ d) @ (G @ xh - b) + nu * xh @ d) / (np.sum((G @ d) ** 2) + nu * d @ d + 1e-300))) * d
            gn = F(xh) + r.val(xh) - L; W = V[:, :len(cc)]; ok = np.sum((cc + W.T @ (b - G @ x1)) ** 2) < 1e-6 * g; skip += not ok; bad[4] += ok and g > 1e-12 * F(np.zeros(n)) and gn > (1 - .5 * min(1, g / max(dl ** 2, 1e-300))) * g + 1e-11 * F(np.zeros(n)); gl = gn
            if dl > 1e-11 * np.linalg.norm(b): V = np.c_[V, v]
            if gn <= .5 * nu * n or it > 200: break
        while h > .5 * nu * n and T < 10 ** 7:
            q = .5 * min(1, h / dmax); m = 1 if q > .01 else max(1, int(.01 / q)); h *= (1 - q) ** m; T += m
        sI = np.r_[np.linalg.svd(G[:, I], compute_uv=False), 0] if I.any() else np.zeros(1); q = np.arange(len(sI))
        bd = (2 * q + 2.5 + np.log(7) / 4 * (1 + np.sqrt(9 + 8 * sI ** 2 / nu))).min(); bad[5] += it > min(bd, T + 2); N += it; rows.append((nu, it, min(bd, 9e9), T, I.mean())); nu /= 4
    beta = 1 / max(1 / (1 - kap) if kap < 1 else np.inf, 2 * (a + 2) / (2 - kap) if kap < 2 else np.inf); rows = np.array(rows)
    print("a=%.1f kappa=%.1f beta=%.2f  violations (frozen, L1 of x, L1 of xh, delta, decrease, stage count): %s; model step not solved in %d of %d iterations" % (a, kap, beta, bad, skip, N))
    print("   its   ", *("%7d" % v for v in rows[:, 1])); print("   sing.v.", *("%7.0f" % v for v in rows[:, 2])); print("   growth ", *("%7.0f" % v for v in rows[:, 3]))
    print("   |I_nu| ", *("%7.3f" % v for v in rows[:, 4])); print("   its*(nu/nu1)^beta", *("%5.2f" % v for v in rows[:, 1] * (rows[:, 0] / rows[0, 0]) ** beta))
