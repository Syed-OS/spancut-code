"""Attempts to violate (rate), (ratedual), (ratefree) with the constant Theta_k, and Lemma step(b): random search with hill climbing over small box problems
(outliers up to 1e3 in sigma, S_1={0}, 0 not in dom r, kappa close to 1), exact model steps by common.model."""
import sys, time, numpy as np
from common import model, seg, orth, BoxR
def trial(p):
    s, U, W, b, l, u, x0, zero = p; m, n = U.shape[0], W.shape[0]
    G = U @ (s[:, None] * W[:, :m].T); r = BoxR(1., l, u); xh = np.clip(x0, l, u)
    if zero: b = G @ xh
    lam = np.sort(1 + s ** 2)[::-1]; A = np.eye(m) + G @ G.T; Ai = np.linalg.inv(A)
    ys, xs, Ds = model(r, G.T, b, np.zeros(m))
    for _ in range(3): ys, xs, Ds = model(r, G.T, b, ys)
    if np.linalg.norm(G @ xs - b - ys) > 1e-9 * (1 + np.linalg.norm(b)): return None
    V, d = np.zeros((m, 0)), G @ xh - b
    if np.linalg.norm(d) > 1e-13: V = (d / np.linalg.norm(d))[:, None]
    z = V @ (V.T @ ys); y = V @ np.zeros(V.shape[1]); Ls, gs, th, vs, ph = [], [], [], [], []
    U_ = .5 * d @ d + r.val(xh)
    for t in range(m + 1):
        c, x, L = model(r, G.T @ V, V.T @ b, V.T @ y); y = V @ c; Ls.append(L); gs.append(U_ - L)
        g = G @ x - b - y; v, dl = orth(V, g)
        if V.shape[1] == m or dl < 1e-7 * (1 + np.linalg.norm(b)): break
        vs.append((v, dl, y, z.copy(), L)); xh, Un = seg(r, G, b, xh, x); U_ = min(U_, Un); V = np.c_[V, v]
    T = len(vs); Ls = np.array(Ls); gs = np.array(gs); best = [0, 0, 0, 0]; fl = 1e-9 * (abs(Ds) + 1)
    if T < 2: return best
    z = vs[0][3]; Phi = Ds - Ls[0] + .5 * np.sum((ys - z) ** 2)
    for t in range(T - 1):
        v, dl, y, _, L = vs[t]; w = vs[t + 1][0]
        q = v @ Ai @ v - (v @ Ai @ w) ** 2 / (w @ Ai @ w); th = np.sqrt(q)
        z = (1 - th) * z + th * (y + dl * v); Pn = Ds - Ls[t + 1] + .5 * np.sum((ys - z) ** 2)
        if (1 - th) * Phi > 1e3 * fl: best[0] = max(best[0], Pn / ((1 - th) * Phi))
        Phi = Pn
    P1 = Ds - Ls[0] + .5 * np.sum((ys - (vs[0][3])) ** 2)
    for k in range(m):
        C = .5 * np.sum(np.log(lam[:k] / lam[k])); Th = .25 * (1 + np.sqrt(1 + 8 * lam[k]))
        for N in range(1, len(Ls)):
            e = min(np.exp(-(N - 2 * k - .5) / Th), np.exp(-(N - C) / np.sqrt(lam[k])))
            if Ds - Ls[N] > 100 * fl: best[1] = max(best[1], (Ds - Ls[N]) / (P1 * e))
            if gs[N] > 100 * fl: best[3] = max(best[3], gs[N] / (gs[0] * e))
            j = N + 4 * k + 1
            if j < len(gs) and gs[j] > 100 * fl: best[2] = max(best[2], gs[j] / (4 * lam[k] * (Ds - Ls[0]) * e))
    return best
def start(rng):
    m = rng.integers(3, 13); n = m + rng.integers(0, 12); q = lambda a: np.linalg.qr(rng.normal(size=(a, a)))[0]
    s = 10 ** rng.uniform(-2, 1) * rng.uniform(.3, 1, m); k = rng.integers(0, min(4, m)); s[:k] *= 10 ** rng.uniform(0, 3, k)
    l = -rng.exponential(1, n) * (rng.random(n) < .9); u = l + rng.exponential(1, n) * (rng.random(n) < .8)
    if rng.random() < .3: sh = rng.normal(size=n) * 3; l, u = l + sh, u + sh
    if rng.random() < .3: l, u = np.where(rng.random(n) < .5, 0, -50.), np.where(rng.random(n) < .5, 0, 50.)
    return [s, q(m), q(n), rng.normal(size=m) * 10 ** rng.uniform(-1, 2), l, u, rng.normal(size=n), rng.random() < .15]
def move(p, rng, h):
    p = [a.copy() if isinstance(a, np.ndarray) else a for a in p]
    p[0] = np.clip(p[0] * np.exp(h * rng.normal(size=len(p[0]))), 1e-3, 3e3); p[3] = p[3] * np.exp(h * rng.normal(size=len(p[3]))) + h * rng.normal(size=len(p[3])) * abs(p[3]).max() * .3
    for i in (1, 2): p[i] = np.linalg.qr(p[i] + h * .5 * rng.normal(size=p[i].shape))[0]
    c = p[4] + h * rng.normal(size=len(p[4])); w = (p[5] - p[4]) * np.exp(h * rng.normal(size=len(c))); p[4], p[5] = c, c + w
    return p
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); top = np.zeros(4); cnt = 0; t0 = time.time()
while time.time() - t0 < 50:
    p = start(rng); f = trial(p); cnt += 1
    if f is None: continue
    top = np.maximum(top, f); i = rng.integers(4); h = .3
    for _ in range(60):
        p2 = move(p, rng, h); f2 = trial(p2); cnt += 1
        if f2 is None: continue
        top = np.maximum(top, f2)
        if f2[i] >= f[i]: p, f = p2, f2; h = min(1.2 * h, .5)
        else: h = max(.93 * h, 1e-3)
print("problems %d; largest quotient left/right side: step(b) %.6f, ratedual %.4f, ratefree %.4f, rate %.4f (violation if > 1)" % (cnt, *top))
