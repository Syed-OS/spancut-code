"""Lower bound for ALL deterministic methods (any use of r, prox included): explicit resisting oracle.
Operator: exactly prescribed singular values, NO kernel condition; r = mu/2|x|^2 + indicator{x_J = 0} (mu = 0: plus the ball |x| <= R).
The oracle answers products adaptively; afterwards orthogonal U and V = V_I + V_J are completed, G = U G0 V^T is formed, and we check
 (a) all answers were products with this one G, (b) its singular values are the prescribed ones, (c) every primal output - even the best
 point of the span of ALL vectors seen - obeys the bound (up to the factor 1-delta caused by the small singular values Sigma')."""
import numpy as np
rng = np.random.default_rng(0)


def jacobi(nodes, w):
    """Jacobi matrix with eigenvalues `nodes` whose first eigenvector components squared are proportional to w (Lanczos)"""
    n = len(nodes); Q = np.zeros((n, n)); q = np.sqrt(w / w.sum())
    for j in range(n):
        Q[:, j] = q; z = nodes * q
        for _ in range(3): z = z - Q[:, :j + 1] @ (Q[:, :j + 1].T @ z)
        q = z / np.linalg.norm(z) if j < n - 1 else q
    return np.triu(np.tril(Q.T @ (nodes[:, None] * Q), 1), -1)


def base(sig, n, tail, mu, tau=1e-3):
    """chain: Sigma = sig[:n], Sigma' = sig[tail:tail+n]; all other singular values serve as dump directions"""
    s2 = sig[n - 1] ** 2; N = n - 1
    if mu > 0:
        kap = 1 + s2 / mu; eta = (kap + 1 + tau) / 2 + (kap - 1 - tau) / 2 * np.cos(np.arange(n) * np.pi / N)
        nodes = mu * (eta - 1); wt = np.ones(n); wt[[0, -1]] = .5                      # spectral measure of e_1: Chebyshev-Lobatto
    else:
        nodes = s2 * np.cos(np.arange(n) * np.pi / (2 * N + 1)) ** 2                    # positive extreme points of T_{2N+1}, squared
        dl = np.array([np.prod([abs(nodes[i] - nodes[j]) / s2 for j in range(n) if j != i]) for i in range(n)])
        wt = nodes ** 2 / (nodes ** 1.5 * dl)                                           # kappa^2 a*^2 with a*_i^2 ~ kappa_i^{-3/2}/prod
    K = jacobi(nodes, wt); P = np.eye(n)[::-1]
    C = np.triu(np.tril(P @ np.linalg.cholesky(P @ K @ P).T @ P), -1); assert np.allclose(C.T @ C, K, atol=1e-12 * s2)   # K = C^T C, C lower bidiagonal
    L = C / sig[:n, None]; Rr = np.linalg.cholesky(np.eye(n) - L.T @ L + 1e-15 * np.eye(n)).T                            # upper bidiagonal
    Q, S = np.linalg.qr(np.vstack([L, Rr])); E = Q * np.sign(np.diag(S)); Eo = np.linalg.svd(np.eye(2 * n) - E @ E.T)[0][:, :n]
    return C, E, Eo, np.r_[sig[:n], sig[tail:tail + n]], np.r_[sig[n:tail], sig[tail + n:]]


class Oracle:
    def __init__(o, C, E, Eo, ch, rest, beta):
        n = C.shape[0]; k = len(rest); m2 = 2 * n; o.nI = n + (k + 1) // 2; o.nX = o.nI + n + k // 2; o.m = m2 + k
        G = np.zeros((o.m, o.nX)); G[:m2, :n] = ch[:, None] * E; G[:m2, o.nI:o.nI + n] = ch[:, None] * Eo; o.pairs = []
        for i in range(k):
            col = n + i // 2 if i % 2 == 0 else o.nI + n + i // 2; G[m2 + i, col] = rest[i]; o.pairs.append((m2 + i, col))
        o.G0 = G; o.I = np.arange(o.nX) < o.nI; o.free = list(range(k)); o.log = []; o.nf = o.na = 0
        o.HB = np.zeros((o.m, 0)); o.HA = o.HB.copy(); o.XB = np.zeros((o.nX, 0)); o.XA = o.XB.copy()   # known directions: base / actual
        b0 = np.zeros(o.m); b0[0] = beta; o.b = o.conv(b0, "H", True)

    def add(o, b, a, sp):
        if sp == "H": o.HB = np.c_[o.HB, b]; o.HA = np.c_[o.HA, a]
        else: o.XB = np.c_[o.XB, b]; o.XA = np.c_[o.XA, a]

    def dump(o, sp, I):
        for j, i in enumerate(o.free):
            r, c = o.pairs[i]
            if sp == "H" or o.I[c] == I:
                o.free.pop(j); e = np.zeros(o.m if sp == "H" else o.nX); e[r if sp == "H" else c] = 1; return e
        raise RuntimeError("out of dump directions")

    def conv(o, z, sp, reveal):
        """reveal: base -> actual (unknown base directions get fresh random actual ones); else actual -> base (new components go to dumps)"""
        out = 0
        for i, q in enumerate([z] if sp == "H" else [np.where(o.I, z, 0), np.where(o.I, 0, z)]):
            B, A = (o.HB, o.HA) if sp == "H" else (o.XB, o.XA); F, T = (B, A) if reveal else (A, B)
            d = q - F @ (F.T @ q); d -= F @ (F.T @ d); nd = np.linalg.norm(d)
            if nd > 1e-10 * np.linalg.norm(q) and nd > 1e-14:
                if reveal:
                    a = rng.standard_normal(len(z)); a = a if sp == "H" else np.where(o.I == (i == 0), a, 0)
                    for _ in range(3): a = a - A @ (A.T @ a)
                    o.add(d / nd, a / np.linalg.norm(a), sp)
                else: o.add(o.dump(sp, i == 0), d / nd, sp)
            B, A = (o.HB, o.HA) if sp == "H" else (o.XB, o.XA); F, T = (B, A) if reveal else (A, B); out = out + T @ (F.T @ q)
        return out

    def g(o, x): o.nf += 1; y = o.conv(o.G0 @ o.conv(x, "X", False), "H", True); o.log.append(("g", x.copy(), y)); return y
    def gt(o, y): o.na += 1; x = o.conv(o.G0.T @ o.conv(y, "H", False), "X", True); o.log.append(("t", y.copy(), x)); return x

    def finish(o):
        f = lambda M: np.linalg.svd(M, full_matrices=True)[0][:, M.shape[1]:] if M.shape[1] else np.eye(M.shape[0])
        comp = lambda B, A: A @ B.T + f(A) @ f(B).T
        U = comp(o.HB, o.HA); V = np.zeros((o.nX, o.nX))
        for s in (o.I, ~o.I): j = np.abs(o.XB[s]).sum(0) > 0; V[np.ix_(s, s)] = comp(o.XB[np.ix_(s, j)], o.XA[np.ix_(s, j)])
        G = U @ o.G0 @ V.T
        err = max(np.linalg.norm((G @ a if k == "g" else G.T @ a) - z) / (np.linalg.norm(a) + 1e-300) for k, a, z in o.log)
        return G, max(err, np.linalg.norm(U.T @ U - np.eye(o.m)), np.linalg.norm(V.T @ V - np.eye(o.nX)))


def fista(o, N, mu, prox, step, seen):
    x = z = np.zeros(o.nX); q = np.sqrt(mu * step); be = (1 - q) / (1 + q); t = 1.0
    for _ in range(N):
        gr = o.gt(o.g(z) - o.b); xn = prox(z - step * gr, step); seen += [gr, xn]
        if mu == 0: tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; be = (t - 1) / tn; t = tn
        z = xn + be * (xn - x); x = xn


def probes(o, N, mu, prox, step, seen):
    """seeded random probes in both spaces, block power steps, queries that mix the I and J parts"""
    ys = [o.b]
    for i in range(N):
        y = ys[-1] / np.linalg.norm(ys[-1]) + (rng.standard_normal(o.m) if i % 2 else 0); x = o.gt(y); seen.append(x)
        for f in (x, np.where(o.I, x, 0) - np.where(o.I, 0, x) * 2, prox(x, step) + .1 * rng.standard_normal(o.nX)): w = o.g(f); seen.append(f); ys.append(w)


def subspace(o, N, mu, prox, step, seen):
    """exact model on the span of everything known, with separate products of the I part and of the full vector"""
    V = [o.b / np.linalg.norm(o.b)]; P = [o.gt(V[0])]; seen += P
    while o.na < N:
        Vm, Pm = np.array(V).T, np.array(P).T; PI = np.where(o.I[:, None], Pm, 0); m_ = mu if mu else 1e-2 / step
        x = -PI @ np.linalg.solve(np.eye(len(V)) + PI.T @ PI / m_, -Vm.T @ o.b) / m_; seen.append(x)
        for z in (o.g(x) - o.b, o.g(np.where(o.I, P[-1], 0)), o.g(P[-1])):
            Vm = np.array(V).T; nz = np.linalg.norm(z); z = z - Vm @ (Vm.T @ z); z -= Vm @ (Vm.T @ z)
            if o.na < N and np.linalg.norm(z) > 1e-8 * nz: V.append(z / np.linalg.norm(z)); P.append(o.gt(V[-1])); seen.append(P[-1])


def best(A, b, mu, R):
    """min 1/2|A a-b|^2 + mu/2|a|^2  (mu = 0: over the ball of radius R)"""
    ev, W = np.linalg.eigh(A.T @ A); cc = W.T @ (A.T @ b); f = lambda l: cc / (np.maximum(ev, 0) + l); l = mu
    if mu == 0:
        lo, hi = 1e-16 * ev[-1], 1e4 * ev[-1]
        for _ in range(200): l = np.sqrt(lo * hi); lo, hi = (l, hi) if np.linalg.norm(f(l)) > R else (lo, l)
        l = hi
    a = W @ f(l); return .5 * np.sum((A @ a - b) ** 2) + mu / 2 * a @ a


if __name__ == "__main__":
    specs = {"power": 10 * np.arange(1, 141.) ** -1.5, "outliers": np.r_[[1e3, 3e2, 50], np.full(37, 2.), 2 * .7 ** np.arange(1, 101)], "flat": np.r_[np.full(40, 3.), 3 * .8 ** np.arange(1, 101)]}
    for name, sig in specs.items():
        for mu in (1e-2, 1.0, 0.0):
            for N in (3, 6):
                n = N + 1; C, E, Eo, ch, rest = base(sig, n, len(sig) - n - 2, mu); s2 = sig[N] ** 2; R = 1.0; out = []
                if mu > 0: kap = 1 + s2 / mu; t = 1e-3; bound = np.cosh(N * np.arccosh((kap + 1 + t) / (kap - 1 - t))) ** -2; beta = 1.0
                else: beta = R / np.linalg.norm(np.linalg.solve(C, np.eye(n)[0])); bound = s2 * R * R / (2 * (2 * N + 1) ** 2)
                for alg in (fista, probes, subspace):
                    o = Oracle(C, E, Eo, ch, rest, beta); seen = []
                    def prox(v, s):
                        v = np.where(o.I, v, 0) / (1 + s * mu); return v if mu else v * min(1, R / (np.linalg.norm(v) + 1e-300))
                    alg(o, N, mu, prox, 1 / sig[0] ** 2, seen); G, err = o.finish(); srt = np.sort(np.r_[ch, rest])[::-1]
                    serr = np.abs(np.linalg.svd(G, compute_uv=0)[:len(srt)] - srt).max() / srt[0]
                    S = np.array(seen).T[o.I]; S = S / (np.linalg.norm(S, axis=0) + 1e-300); Q, sq, _ = np.linalg.svd(S, full_matrices=False); Q = Q[:, sq > 1e-8 * sq[0]]
                    GI = G[:, o.I]; Fs = best(GI, o.b, mu, R); val = (best(GI @ Q, o.b, mu, R) - Fs) / ((.5 * beta ** 2 - Fs) if mu else 1.0)
                    out.append("%s: %.4f (adj %d fwd %d, err %.0e, sv %.0e)" % (alg.__name__, val / bound, o.na, o.nf, err, serr))
                print("%-8s mu %.0e N %d bound %.2e  best-possible-output/bound  " % (name, mu, N, bound) + " | ".join(out), flush=True)
