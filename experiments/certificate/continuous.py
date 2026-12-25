"""Certificate for the CONTINUOUS problem  min 1/2|y-yd|^2 + mu/2|u|^2, -Lap y = u in the unit square, y=0 on the boundary, l<=u<=h  (all norms L2).
P1 elements on uniform right triangles.  |G f - G_h f| <= (C h)^2 |f|, C = 0.493 (H1 interpolation constant of the right isosceles
triangle, Liu-Kikuchi; convex domain).  For any feasible xh and any y in V_h:
   sqrt(2 gap) <= sqrt(rho^2 + 2B) + eps sqrt(|xh|^2 + |y|^2/mu),  rho = |G_h xh - yd - y|,  B = r(xh) + r*(-G_h y) + (xh, G_h y).
yd is piecewise linear on the coarsest mesh, so it is represented exactly on every mesh.  r*(-G_h y) is bounded from above by exact
integration on uncut elements and by the vertex rule (convexity) on subdivided cut elements."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
from spancut import spancut
C = 0.493

class P1:
    def __init__(s, n):                                  # n intervals per side, interior nodes only
        m = n - 1; s.nn, s.h = n, 1 / n; s.n = s.m = m * m; I = sp.identity(m); E = sp.diags([np.ones(m - 1)], [1], shape=(m, m))
        s.K = (sp.kron(I, sp.diags([-1, 4, -1], [-1, 0, 1], shape=(m, m))) - sp.kron(E + E.T, I)).tocsc()
        D = sp.kron(E, E); s.Mc = (s.h ** 2 / 12 * (6 * sp.identity(m * m) + sp.kron(I, E + E.T) + sp.kron(E + E.T, I) + D + D.T)).tocsr()   # diagonal (i,j)-(i+1,j+1)
        s.lu = spl.splu(s.K); s.cnt = 0; g = np.arange(1, n) / n; s.X, s.Y = np.meshgrid(g, g, indexing="ij")
    # lumped control: Euclidean coordinate x = h * nodal value; observation inner product = consistent mass
    def G(s, x): s.cnt += 1; return s.lu.solve(s.h * x)
    def Gt(s, y): s.cnt += 1; return s.h * s.lu.solve(s.Mc @ y)
    def M(s, y): return s.Mc @ y
    def solve(s, f): return s.lu.solve(s.Mc @ f)         # consistent G_h

def rstar(op, z, mu, l, u, sub=3):
    """upper bound of int psi(z), psi(z) = max_{l<=x<=u} z x - mu/2 x^2, z in P1 (interior nodal values, zero on the boundary)."""
    n = op.nn; Z = np.zeros((n + 1, n + 1)); Z[1:-1, 1:-1] = z.reshape(n - 1, n - 1); area = op.h ** 2 / 2
    T = np.concatenate([np.stack([Z[:-1, :-1], Z[1:, :-1], Z[1:, 1:]], -1).reshape(-1, 3), np.stack([Z[:-1, :-1], Z[:-1, 1:], Z[1:, 1:]], -1).reshape(-1, 3)])
    psi = lambda q: np.where(q < mu * l, l * q - mu * l * l / 2, np.where(q > mu * u, u * q - mu * u * u / 2, q * q / (2 * mu)))
    reg = np.where(T <= mu * l, -1, np.where(T >= mu * u, 1, 0)); lo, hi = T.min(1), T.max(1)
    inn = (lo >= mu * l) & (hi <= mu * u); act = (hi <= mu * l) | (lo >= mu * u); cut = ~(inn | act)
    A = T[inn]; v = area / 12 * (A.sum(1) ** 2 + (A ** 2).sum(1)).sum() / (2 * mu) + area / 3 * psi(T[act]).sum(); Q = T[cut]; w = area
    for _ in range(sub):
        a, b, c = Q.T; ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        Q = np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]); w /= 4
    return v + w / 3 * psi(Q).sum(), int(cut.sum())

def certify(op, x, yd, mu, l, u):
    """x: nodal values of a feasible P1 control.  Returns upper bound of the continuous gap F(x)-F*, computed gap, upper and LOWER bound of
    F(x) (F(x) itself is known only up to the state error, so the enclosure of F* is O(h^2) wide although the gap bound is O(h^4))."""
    nrm2 = lambda a: a @ (op.Mc @ a); y = op.solve(x) - yd; p = op.solve(y); B0, ncut = rstar(op, -p, mu, l, u)
    B = max(mu / 2 * nrm2(x) + B0 + x @ (op.Mc @ p), 0); eps = (C * op.h) ** 2
    err = eps * np.sqrt(nrm2(x) + nrm2(y) / mu); gap = .5 * (np.sqrt(2 * B) + err) ** 2
    U = .5 * (np.sqrt(nrm2(y)) + eps * np.sqrt(nrm2(x))) ** 2 + mu / 2 * nrm2(x)
    Fl = .5 * max(np.sqrt(nrm2(y)) - eps * np.sqrt(nrm2(x)), 0) ** 2 + mu / 2 * nrm2(x)
    return gap, B, U, ncut, Fl

if __name__ == "__main__":
    n0 = 8; rng = np.random.default_rng(4); c = rng.standard_normal((n0 + 1, n0 + 1)) * .4 + 1; c[0] = c[-1] = 0; c[:, 0] = c[:, -1] = 0; c *= .05; out = []
    for mu, bd in ((1e-3, 4.), (1e-5, 8.)):
        best = [-np.inf, np.inf]; keep = {}
        for n in (16, 32, 64, 128, 256, 512):
            op = P1(n); g = np.arange(1, n) / n * n0
            i = np.minimum(g.astype(int), n0 - 1); f = g - i; X, Y = np.meshgrid(range(n - 1), range(n - 1), indexing="ij"); a, b = f[X], f[Y]; I, J = i[X], i[Y]
            yd = np.where(a >= b, (1 - a) * c[I, J] + (a - b) * c[I + 1, J] + b * c[I + 1, J + 1], (1 - b) * c[I, J] + (b - a) * c[I, J + 1] + a * c[I + 1, J + 1]).ravel()
            t = time.time(); o = np.ones(op.n) * op.h * bd; r = spancut(op, yd, mu, -o, o, tols=(1e-12 if n < 200 else 1e-11,), maxsteps=60)
            x = np.clip(r.x / op.h, -bd, bd)
            for _ in range(1):                               # one variational step: x = I_h clip(-p/mu)
                x2 = np.clip(-op.solve(op.solve(x) - yd) / mu, -bd, bd); x = x2 if certify(op, x2, yd, mu, -bd, bd)[0] < certify(op, x, yd, mu, -bd, bd)[0] else x
            gap, comp, U, ncut, Fl = certify(op, x, yd, mu, -bd, bd); best = [max(best[0], Fl - gap), min(best[1], U)]; keep[n] = (x, yd, gap)
            out.append(dict(mu=mu, n=n, gap=gap, computed=comp, U=U, L=Fl - gap, solves=r.solves, cut=ncut)); print("mu=%.0e n=%3d  enclosure of the continuous optimum [%.10e, %.10e]  guaranteed relative gap of the control %.2e  (discrete part %.1e)  rate %s  solves %d  %.1fs" % (mu, n, Fl - gap, U, gap / U, comp / U, "%.2f" % np.log2(out[-2]["gap"] / gap) if n > 16 else "-", r.solves, time.time() - t), flush=True)
        print("   intersection of all enclosures nonempty:", best[0] <= best[1], best)
        # independent check: true suboptimality of the coarse controls, evaluated on the finest mesh
        opf = P1(512); Ff = lambda x, yd: .5 * (lambda e: e @ (opf.Mc @ e))(opf.solve(x) - yd) + mu / 2 * x @ (opf.Mc @ x); xf, ydf, _ = keep[512]; Fs = Ff(xf, ydf)
        for n in (16, 32, 64, 128):
            x = keep[n][0]; k = 512 // n; Z = np.zeros((n + 1, n + 1)); Z[1:-1, 1:-1] = x.reshape(n - 1, n - 1); g = np.arange(1, 512) / k; i = g.astype(int).clip(0, n - 1); f = g - i
            a, b = f[:, None], f[None, :]; I, J = i[:, None], i[None, :]
            xx = np.where(a >= b, (1 - a) * Z[I, J] + (a - b) * Z[I + 1, J] + b * Z[I + 1, J + 1], (1 - b) * Z[I, J] + (b - a) * Z[I, J + 1] + a * Z[I + 1, J + 1]).ravel()
            t = Ff(xx, ydf) - Fs; print("   n=%3d true gap (fine mesh) %.3e  guaranteed bound %.3e  ratio %.1f" % (n, t, keep[n][2], keep[n][2] / t), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "../../results/continuous_certificate.json"), "w"), indent=1)
