"""Independent implementation of the adversary of the lower bound 'every deterministic method' (Lemma chain + isometries U, V extended lazily).
Checks: Lemma chain (i),(ii); consistency of all answers with ONE operator G; prescribed singular values; the bound for F(x_N); what limits a method:
the chain index is min(#G*, #G + 1), so both kinds of products are needed.  Methods: CG on X_I, the subspace method (full memory), a method that asks random
and mixed questions, and the best point of X_I in the span of everything seen."""
import numpy as np
rng = np.random.default_rng(11)


def lanczos(kap, c):
    n = len(kap); Q = np.zeros((n, n)); q = c / np.linalg.norm(c)
    for j in range(n):
        Q[:, j] = q; z = kap * q
        for _ in range(3): z = z - Q[:, :j + 1] @ (Q[:, :j + 1].T @ z)
        q = z / np.linalg.norm(z) if j < n - 1 else q
    return np.triu(np.tril(Q.T @ (kap[:, None] * Q), 1), -1)


class Adv:
    """base coordinates: X = R^{2n} (w,w') + spares, H = R^{2n} (u,u') + spares.  Actual X = (X_I, X_J), H = R^dim."""
    def __init__(s, sig, N, mu, tau, m, nsp):
        n = s.n = N + 1; kp = 1 + sig[N] ** 2 / mu; e = (kp + 1 + tau) / 2 + (kp - 1 - tau) / 2 * np.cos(np.arange(n) * np.pi / N); s.eta = e
        w = np.array([1 / (e[i] * np.prod([abs(e[i] - e[j]) / kp for j in range(n) if j != i])) for i in range(n)]); w /= w.sum(); s.om = w
        K = lanczos(mu * (e - 1), np.sqrt(e * w)); J = np.eye(n)[::-1]; C = J @ np.linalg.cholesky(J @ K @ J).T @ J       # K = C'C, C lower bidiagonal
        L = C / sig[:n, None]; Z = np.eye(n) - L.T @ L; R = np.linalg.cholesky(Z + 1e-15 * np.eye(n)).T; Xi = np.vstack([L, R]); s.Xi = np.linalg.qr(Xi)[0] * np.sign(np.diag(np.linalg.qr(Xi)[1]))
        s.K, s.C = K, C; sp = np.r_[sig[n:m], sig[m + n:]][:nsp]; s.sv = np.r_[sig[:n], sig[m:m + n], sp]; d = len(s.sv)
        Q = np.eye(d); Q[:2 * n, :n] = s.Xi; Q[:2 * n, n:2 * n] = np.linalg.svd(np.eye(2 * n) - s.Xi @ s.Xi.T)[0][:, :n]        # base X in coordinates I: Xi, even spares; J: rest, odd spares
        s.PI = np.zeros((d, d)); s.PI[:2 * n, :2 * n] = s.Xi @ s.Xi.T; s.freeI, s.freeJ = list(range(2 * n, d, 2)), list(range(2 * n + 1, d, 2))
        for i in s.freeI: s.PI[i, i] = 1
        s.d = d; s.XB = np.zeros((d, 0)); s.XA = np.zeros((2 * d, 0)); s.HB = np.zeros((d, 0)); s.HA = np.zeros((2 * d, 0)); s.nG = s.nGt = 0; s.log = []
        b = np.zeros(d); b[0] = 1; s.b = s.new("H", b, None)
    # actual X: first d coordinates = X_I, last d = X_J
    def new(s, sp, base, I, tol=1e-12):
        B, A = (s.XB, s.XA) if sp == "X" else (s.HB, s.HA); co = B.T @ base; r = base - B @ co; r -= B @ (B.T @ r); nr = np.linalg.norm(r); out = A @ co
        if nr < tol: return out
        a = rng.normal(size=2 * s.d)
        if I is True: a[s.d:] = 0
        if I is False: a[:s.d] = 0
        for _ in range(3): a -= A @ (A.T @ a)
        a /= np.linalg.norm(a); s.put(sp, r / nr, a); return out + nr * a
    def put(s, sp, b, a):
        if sp == "X": s.XB, s.XA = np.c_[s.XB, b], np.c_[s.XA, a]
        else: s.HB, s.HA = np.c_[s.HB, b], np.c_[s.HA, a]
    def pull(s, sp, v):
        B, A = (s.XB, s.XA) if sp == "X" else (s.HB, s.HA); r = v - A @ (A.T @ v); r -= A @ (A.T @ r); parts = [(None, r)] if sp == "H" else [(True, np.r_[r[:s.d], 0 * r[s.d:]]), (False, np.r_[0 * r[:s.d], r[s.d:]])]
        base = B @ (A.T @ v)
        for I, p in parts:
            np_ = np.linalg.norm(p)
            if np_ > 1e-11 * max(np.linalg.norm(v), 1e-300):
                i = (s.freeI if (I or I is None and len(s.freeI) > len(s.freeJ)) else s.freeJ).pop(0); e = np.zeros(s.d); e[i] = 1; s.put(sp, e, p / np_); base = base + np_ * e
        return base
    def G(s, x): z = s.pull("X", x); s.nG += 1; o = s.new("H", s.sv * z, None); s.log.append(("G", x, o)); return o
    def Gt(s, y):
        z = s.sv * s.pull("H", y); s.nGt += 1; I = s.PI @ z; o = s.new("X", I, True) + s.new("X", z - I, False); s.log.append(("T", y, o)); return o
    def finish(s, mu):
        ev, W = np.linalg.eigh(s.PI)                                                      # complete U, V: all remaining base directions get random actual ones
        for c, I in [(c, l > .5) for l, c in zip(ev, W.T)]: s.new("X", c, bool(I), 1e-7)
        for c in np.eye(s.d): s.new("H", c, None, 1e-7)
        G = (s.HA @ s.HB.T * s.sv) @ (s.XA @ s.XB.T).T; err = max(np.linalg.norm((G @ v if k == "G" else G.T @ v) - o) / (np.linalg.norm(v) + 1e-300) for k, v, o in s.log)
        GI = G[:, :s.d]; xs = np.linalg.solve(GI.T @ GI + mu * np.eye(s.d), GI.T @ s.b); s.F = lambda x: .5 * np.sum((GI @ x - s.b) ** 2) + mu / 2 * x @ x; s.Fs = s.F(xs); s.Gm = G
        return err, np.abs(np.sort(np.linalg.svd(G, compute_uv=False)[:s.d])[::-1] - np.sort(s.sv)[::-1]).max()


def cg(o, N, mu):
    x = np.zeros(o.d); r = o.Gt(o.b)[:o.d]; p = r.copy()
    for t in range(N):
        q = o.G(np.r_[p, 0 * p]); al = r @ r / (q @ q + mu * p @ p); x = x + al * p
        if t == N - 1: break
        rn = r - al * (o.Gt(q)[:o.d] + mu * p); p = rn + (rn @ rn) / (r @ r) * p; r = rn
    return x


def curious(o, N, mu):                                                                    # random questions, mixes, products off X_I, several G per G*
    seen = [o.Gt(o.b)]
    for t in range(N - 1):
        seen = [v / np.linalg.norm(v) for v in seen]
        ys = [o.G(rng.normal(size=2 * o.d) * .1 + sum(rng.normal() * v for v in seen)) for _ in range(2)] + [o.G(np.r_[seen[-1][:o.d], 0 * seen[-1][:o.d]])]
        ys += [o.G(np.r_[0 * seen[-1][:o.d], seen[-1][o.d:]])]; ys = [v / (np.linalg.norm(v) + 1e-300) for v in ys]; seen.append(o.Gt(ys[2] + .3 * ys[0] + .1 * ys[3] + 1e-3 * rng.normal(size=2 * o.d)))
    return None


if __name__ == "__main__":
    for N, dec, mu, tau in ((2, 1., 1e-1, .1), (4, .5, 1e-2, .5), (6, 1.5, 1e-4, .2)):
        sig = np.r_[1e3, 1e2, 1 / np.arange(1., 4000) ** dec]; m = 3000; kp = 1 + sig[N] ** 2 / mu; bound = 1 / np.cosh(N * np.arccosh((kp + 1 + tau) / (kp - 1 - tau))) ** 2
        for name, meth in (("CG on X_I", cg), ("curious", curious), ("G* only after one G", None)):
            o = Adv(sig, N, mu, tau, m, 90)
            if meth is None:                                                              # N products with G* but only one with G
                a = o.Gt(o.b); h = o.G(np.r_[a[:o.d], 0 * a[:o.d]])
                for t in range(N - 1): a = o.Gt(rng.normal() * h + rng.normal() * o.b + .01 * rng.normal(size=2 * o.d))
                x = None
            else: x = meth(o, N, mu)
            S = o.XA[:o.d]; S = np.linalg.svd(S, full_matrices=False); S = S[0][:, S[1] > 1e-9]; nG, nT = o.nG, o.nGt
            e1, e2 = o.finish(mu); GI = o.Gm[:, :o.d]; xb = S @ np.linalg.solve(S.T @ (GI.T @ GI + mu * np.eye(o.d)) @ S, S.T @ (GI.T @ o.b)); F0 = o.F(0 * xb); best = (o.F(xb) - o.Fs) / (F0 - o.Fs)
            print("N=%d kappa=%.3g %-20s G:%2d G*:%2d | consistency %.0e, singular values %.0e | F ratio %s best in span %.4e, bound %.4e | F(0)-F*/(F(0)-D(0)) %.3f >= %.3f" % (
                N, kp, name, nG, nT, e1, e2, "%.4e" % ((o.F(x) - o.Fs) / (F0 - o.Fs)) if x is not None else "    -     ", best, bound, (F0 - o.Fs) / F0, tau / (1 + tau)))
