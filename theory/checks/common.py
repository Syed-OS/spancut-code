"""Independent small dense implementation used by several scripts of this folder (does not import the package).

Problem: min 1/2|Gx-b|^2 + r(x).  Two families of r:
  box/l1 :  r = mu/2|x-c|^2 + lin.x + beta|x|_1 + box[l,u]
  quad   :  r^*(z) = z'Tz/(2 mu), 0<=T<=I (r = mu/2 x'T^+x on range T)
run(...) performs the method with exact model steps.
mode: plain (Algorithm 1) | enriched, simple, lazy (variants with a second vector per iteration, not in the paper);  window=m, pairs=q (limited memory)."""
import numpy as np


def theta(h, p):
    s = 1 + h; return 0.5 * (s - np.sqrt(max(s * s - 4 * h * (1 - 1 / p), 0.0)))


def Theta(p):
    x = 1 / np.asarray(p, float); return 1 - 0.5 * (x + np.sqrt(x * (4 - 3 * x)))


class BoxR:
    def __init__(s, mu, l, u, lin=0.0, beta=0.0): s.mu, s.l, s.u, s.lin, s.beta = mu, l, u, lin, beta
    def grad(s, z):
        z = z - s.lin; y = np.sign(z) * np.maximum(abs(z) - s.beta, 0) / s.mu
        x = np.clip(y, s.l, s.u); return x, ((y > s.l) & (y < s.u) & (y != 0)) / s.mu
    def val(s, x): return s.mu / 2 * x @ x + np.sum(s.lin * x) + s.beta * abs(x).sum()
    def conj(s, z): x, _ = s.grad(z); return z @ x - s.val(x)
    def H(s, P, d): return (P.T * d) @ P


class QuadR:
    def __init__(s, mu, T): s.mu, s.T, s.Tp = mu, T, np.linalg.pinv(T, rcond=1e-13, hermitian=True)
    def grad(s, z): return s.T @ z / s.mu, None
    def val(s, x): return s.mu / 2 * x @ s.Tp @ x
    def conj(s, z): return z @ s.T @ z / (2 * s.mu)
    def H(s, P, d): return P.T @ s.T @ P / s.mu


def model(r, P, gb, c):
    """max_c -1/2|c|^2 - c.gb - r^*(-Pc)   (columns of P are G^*V)"""
    f = lambda c: 0.5 * c @ c + c @ gb + r.conj(-P @ c)
    fc = f(c); I = np.eye(len(c)); tol = 1e-14 * (1 + np.linalg.norm(gb))
    x, d = r.grad(-P @ c); g = c + gb - P.T @ x; ng = np.linalg.norm(g)
    for _ in range(300):
        if ng < tol: break
        s = -np.linalg.solve(I + r.H(P, d), g); a = 1.0; ok = False
        while a > 1e-9:
            cn = c + a * s; fn = f(cn)
            if fn <= fc + 1e-4 * a * (g @ s): ok = True; break
            if abs(fn - fc) < 1e-14 * (1 + abs(fc)):
                xn, dn = r.grad(-P @ cn); ok = np.linalg.norm(cn + gb - P.T @ xn) < 0.9 * ng; break
            a /= 2
        if not ok:                       # Newton stalls at a kink: majorizer step (r^* is 1/mu-smooth), guaranteed decrease
            cn = c - np.linalg.solve(I + P.T @ P / r.mu, g); fn = f(cn)
            xn, _ = r.grad(-P @ cn)
            if fn >= fc and np.linalg.norm(cn + gb - P.T @ xn) >= ng: break
        c, fc = cn, fn; x, d = r.grad(-P @ c); g = c + gb - P.T @ x; ng = np.linalg.norm(g)
    return c, x, -fc


def seg(r, G, b, xh, x1):
    F = lambda e: 0.5 * np.sum((G @ (xh + e * (x1 - xh)) - b) ** 2) + r.val(xh + e * (x1 - xh))
    lo, hi = 0.0, 1.0; q = (5 ** .5 - 1) / 2; m1, m2 = hi - q, lo + q; f1, f2 = F(m1), F(m2)
    for _ in range(40):
        if f1 < f2: hi, m2, f2 = m2, m1, f1; m1 = hi - q * (hi - lo); f1 = F(m1)
        else: lo, m1, f1 = m1, m2, f2; m2 = lo + q * (hi - lo); f2 = F(m2)
    e = min([0.0, 1.0, (lo + hi) / 2], key=F); return xh + e * (x1 - xh), F(e)


def orth(V, r):
    d = r - V @ (V.T @ r); d -= V @ (V.T @ d); n = np.linalg.norm(d); return d / n if n > 0 else d, n


def basis(vs, m, tol=1e-10):
    Q = np.zeros((m, 0))
    for z in vs:
        nz = np.linalg.norm(z)
        if nz == 0: continue
        q, nq = orth(Q, z / nz)
        if nq > tol: Q = np.c_[Q, q]
    return Q


def run(G, b, r, N, mode="enriched", window=0, pairs=None, xh=None, V=None, plist=None, floor=1e-9, omega=None, tol=None):
    m, n = G.shape; mu = r.mu; xh = np.zeros(n) if xh is None else xh
    rh = G @ xh - b; U = 0.5 * rh @ rh + r.val(xh)
    if V is None: V = np.zeros((m, 0))
    d, nd = orth(V, rh)
    if nd > 1e-12 * np.linalg.norm(rh): V = np.c_[V, d]
    B = G @ G.T; A = np.eye(m) + B / mu
    g, ps, hs, en, rho, md = [], [], [], [], [], 0; E = 0; plist = [] if plist is None else plist
    y = np.zeros(m); inexact = False
    for t in range(N + 1):
        c, x, L = model(r, G.T @ V, V.T @ b, V.T @ y); y = V @ c
        if model_residual(r, G.T @ V, V.T @ b, c) ** 2 > 1e-8 * max(U - L, 0): inexact = True; break   # D is 1-strongly concave: error <= res^2/2
        g.append(U - L)
        if tol and g[-1] <= tol: break
        if t == N or g[-1] < floor * g[0]: break
        r1 = G @ x - b; w = x - xh; v, dl = orth(V, r1)
        if dl < 1e-10 * np.linalg.norm(r1): break
        ro = G @ xh - b; xh, Un = seg(r, G, b, xh, x); U = min(U, Un)
        hs.append(dl ** 2 / (mu * w @ w + np.sum((G @ w) ** 2)))
        if window and t % window == 0:
            V = basis([y, ro] + [a for _, q, Bq in plist for a in (q, Bq)], m)
        S1 = np.c_[V, v]; k = S1.shape[1]; zc = np.linalg.solve(S1.T @ A @ S1, np.eye(k)[-1]); p = 1 / zc[-1]; ps.append(p)
        rho.append(v @ B @ v); vt = S1 @ (zc * p); f = A @ vt if mode != "simple" else B @ v; V = S1
        do = mode in ("enriched", "simple")
        if mode == "lazy": do = E + 1 <= omega * np.sqrt(p) * np.log(g[0] / tol)
        en.append(do)
        if do:
            E += 1; q, nq = orth(V, f / np.linalg.norm(f))
            if nq > 1e-11: V = np.c_[V, q]
            if pairs is not None:
                key = (p - 1) * mu if mode != "simple" else rho[-1]; q = v if mode == "simple" else vt
                plist.append((key, q, B @ q)); plist.sort(key=lambda a: -a[0]); del plist[pairs:]
        md = max(md, V.shape[1])
    return dict(g=np.array(g), p=np.array(ps), h=np.array(hs), rho=np.array(rho), en=np.array(en), V=V, x=xh, E=E, plist=plist, md=md, inexact=inexact)


def model_residual(r, P, gb, c):
    """norm of the dual gradient at c, relative to the size of the data: exactness test of a model step"""
    x, _ = r.grad(-P @ c); return np.linalg.norm(c + gb - P.T @ x)
