"""Checks for the constants in Theorem `prox`(a) (one core, about a minute).

1. Certificates, exact rational arithmetic: for every row of TABLE the hypotheses (H1)-(H4) of the proof hold for ALL
   eps in (0, 1/n].  Everything is a polynomial in eps; for the quadratic forms Sylvester's minors are used.  A
   polynomial is divided by the power of eps it contains; then all its Bernstein coefficients on [0, 1/n] must be > 0.
2. The lemma on the loss by outliers: smallest eigenvalue for random subspaces.
3. Random functions (quadratic, piecewise quadratic, smooth) with outliers: along the iterates
      V_{t+1} - r(s_t) V_t <= (sum of the forms A, B, C, T at the actual coordinates) <= 0,
   the final bound, and the bound for the certified gap, for several k, with P = max(n^2, lambda_{k+1}).
"""
import sys
from fractions import Fraction as Fr
from math import comb
import numpy as np

KEYS = ('u', 'q', 'r', 'm0', 'm1', 'm2', 'a', 'B1', 'B2')
# n (P >= n^2), c, c2, K, tau0, h = (h0, h1), chi1, psi, chi0, then for each of KEYS (v0, v1); v(eps) = v0 + v1*eps
TABLE = [
    (3, '1.7', '10', '2.916', '0.55', ('0.26', '-0.51'), '1.18', '0.61', '4.08',
     ('0.248', '0.29'), ('0.149', '-0.39'), ('0.156', '-0.44'), ('0.595', '0.92'), ('-0.001', '-1.2'), ('0.045', '1.1'), ('0.998', '-0.09'), ('0.854', '-1.19'), ('0.852', '0.02')),
    (4, '1.8', '10', '2.322', '0.6', ('0.32', '-0.4'), '1.5', '0.83', '2.2',
     ('0.17', '0.26'), ('0.048', '0.01'), ('0.05', '-0.05'), ('0.614', '1.15'), ('-0.034', '-1.38'), ('0.035', '1.5'), ('1', '-0.1'), ('0.897', '-1.18'), ('0.907', '-0.2')),
    (5, '1.8', '8', '2.056', '0.65', ('0.5', '-1.3'), '1.83', '0.79', '2.61',
     ('0.155', '0.42'), ('0.128', '-0.4'), ('0.157', '-0.58'), ('0.609', '1.48'), ('-0.04', '-1.76'), ('0.049', '1.78'), ('0.998', '-0.08'), ('0.903', '-1.45'), ('0.903', '0.02')),
    (10, '1.8', '5', '1.408', '0.8', ('0.63', '-2.4'), '4.21', '1.52', '0.93',
     ('0.153', '0.54'), ('0.141', '-0.68'), ('0.207', '-1.16'), ('0.671', '2.48'), ('-0.091', '-2.94'), ('0.086', '3.25'), ('0.998', '-0.07'), ('0.903', '-1.58'), ('0.903', '0.04')),
    (10, '1.9', '8', '1.439', '0.8', ('0.64', '-2.2'), '3.91', '1.46', '0.96',
     ('0.082', '0.4'), ('0.147', '-0.51'), ('0.215', '-1.08'), ('0.997', '-0.07'), ('-0.478', '0.02'), ('0.497', '0'), ('1', '-0.07'), ('0.947', '-1.57'), ('0.957', '-0.12')),
    (20, '1.9', '6', '1.265', '0.7', ('0.71', '-3'), '5.5', '1.97', '0.56',
     ('0.091', '0.46'), ('0.133', '-0.54'), ('0.232', '-1.56'), ('0.608', '5.76'), ('-0.089', '-6.02'), ('0.069', '6.38'), ('0.999', '-0.06'), ('0.903', '-1.58'), ('0.997', '-0.16')),
    (30, '1.93', '8', '1.214', '0.6', ('0.73', '-3.3'), '7.39', '1.05', '0.45',
     ('0.06', '0.39'), ('0.171', '-1.41'), ('0.279', '-2.88'), ('0.979', '0.12'), ('-0.522', '-0.15'), ('0.476', '0.12'), ('1.001', '-0.03'), ('0.847', '-1.83'), ('1.087', '0')),
]


class Pol:
    """polynomial in eps with rational coefficients"""
    def __init__(s, c): s.c = list(c)
    @staticmethod
    def of(x): return x if isinstance(x, Pol) else Pol([Fr(x)])
    def __add__(s, o):
        o = Pol.of(o); n = max(len(s.c), len(o.c)); z = Fr(0)
        return Pol([(s.c[i] if i < len(s.c) else z)+(o.c[i] if i < len(o.c) else z) for i in range(n)])
    __radd__ = __add__
    def __mul__(s, o):
        if isinstance(o, (Lin, Quad)): return NotImplemented
        o = Pol.of(o); r = [Fr(0)]*(len(s.c)+len(o.c)-1)
        for i, x in enumerate(s.c):
            for j, y in enumerate(o.c): r[i+j] += x*y
        return Pol(r)
    __rmul__ = __mul__
    def __neg__(s): return s*Fr(-1)
    def __sub__(s, o): return s+(-Pol.of(o))
    def __rsub__(s, o): return Pol.of(o)-s
    def __call__(s, x): return sum(float(c)*x**i for i, c in enumerate(s.c))


def margin(p, e0):
    """smallest Bernstein coefficient on [0,e0] of p/eps^m, relative to the largest; m = order of the zero at 0"""
    c = list(p.c)
    while c and c[-1] == 0: c.pop()
    if not c: return Fr(0), 0
    m = 0
    while c[0] == 0: c.pop(0); m += 1
    n = len(c)-1; d = n+6                                      # degree elevation by 6
    c = [x*e0**i for i, x in enumerate(c)]+[Fr(0)]*(d-n)
    b = [sum(Fr(comb(j, i), comb(d, i))*c[i] for i in range(j+1)) for j in range(d+1)]
    return min(b)/max(abs(x) for x in b), m


def det(M):
    n = len(M)
    if n == 1: return Pol.of(M[0][0])
    return sum(((-1)**j*M[0][j]*det([r[:j]+r[j+1:] for r in M[1:]]) for j in range(n)), Pol([Fr(0)]))


class Quad:
    """quadratic form in at most three scalars (matrix of polynomials)"""
    def __init__(s, M): s.M = M
    def __add__(s, o): return Quad([[x+y for x, y in zip(a, b)] for a, b in zip(s.M, o.M)])
    def __rmul__(s, t): return Quad([[t*x for x in a] for a in s.M])
    def __neg__(s): return (-1)*s
    def __sub__(s, o): return s+(-1)*o


class Lin:
    """linear form"""
    def __init__(s, v): s.v = v
    def __add__(s, o): return Lin([x+y for x, y in zip(s.v, o.v)])
    def __sub__(s, o): return Lin([x-y for x, y in zip(s.v, o.v)])
    def __rmul__(s, t): return Lin([t*x for x in s.v])
    def __mul__(s, o): return Quad([[Fr(1, 2)*(x*w+y*v) for w, y in zip(o.v, s.v)] for x, v in zip(s.v, o.v)])


def basis(n): return [Lin([Pol([Fr(int(i == j))]) for j in range(n)]) for i in range(n)]


def rates(w):
    """(r_1-1)/eps and (r_0-1)/eps with r_1 = 1-x+x^2/2-x^3/6, x = c eps, and r_0 = r_1 (1+Lambda eps)"""
    c, L = w['c'], w['c']*w['c2']/(2*w['K']); g = Pol([-c, c*c/2, -c**3/6]); e = Pol([Fr(0), Fr(1)])
    return g+(1+g*e)*L, g


def blocks(w):
    """The forms of the proof, with d = eps*D and gamma = g/eps.  'A1': s_t=1, 'A0': s_t=0; 'Bij': s_t=i, s_{t-1}=j.
    A and T are divided by eps."""
    e = Pol([Fr(0), Fr(1)]); F = {}; half = Fr(1, 2)
    u, q, r, m0, m1, m2, a, h, chi1, chi0, psi = (w[x] for x in ('u', 'q', 'r', 'm0', 'm1', 'm2', 'a', 'h', 'chi1', 'chi0', 'psi'))
    he = h+e; rho_ = rates(w)
    for i in (1, 0):
        B1, B2 = (w['B1'], w['B2']) if i else (Fr(0), Fr(0)); l = 1-B2*e; rho = rho_[i]; R = 1+rho*e; X = l*chi1 if i else chi0
        x, D0, D = basis(3); w0, w1, mm = x+h*D0, x+he*D, he*D-h*D0
        A = -l*(w1*D)-B1*(w0*x)-B2*(w1*(x+e*D))+half*e*X*(mm*mm)+half*e*e*psi*(B1*(w0*w0)+B2*(w1*w1))
        F['A%d' % i] = A+u*(2*(x*D)+e*(D*D))+2*q*((x+e*D)*D)+r*(D*D)-rho*u*(x*x)-R*(2*q*(x*D0)+r*(D0*D0))
        for j in (1, 0):
            z, g, D = basis(3); w1 = z+he*D
            B = -(l*e)*(w1*D)+B1*(g*z-e*(z*z))-(B2*e)*(w1*(z+e*D))
            B += i*(-half*(l*(g*g))-(l*e*he)*(g*D)-(B1*e)*(half*(g*g)-e*(g*z)))
            B += half*e*e*X*((he*D)*(he*D))+half*e*e*e*psi*(B1*(z*z)+B2*(w1*w1))
            B += u*((z+e*D)*(z+e*D))+e*(2*q*((z+e*D)*D)+r*(D*D))
            F['B%d%d' % (i, j)] = B-R*(m0*(z*z)+2*m1*(z*g)+m2*(g*g) if j else a*(z*z))
        z, g = basis(2)
        C = i*(-half*(l*(g*g))-(B2*e)*(half*(g*g)-e*(g*z)))-((B1+B2)*e)*(z*z)+B2*(g*z)+(half*e*e*e*psi*(B1+B2))*(z*z)
        F['C%d' % i] = C+(m0*(z*z)+2*m1*(z*g)+m2*(g*g) if i else a*(z*z))-R*a*(z*z)
        F['T%d' % i] = -rho*a-(B1+B2)*(1-half*e*e*psi)
    return F


def certify(n, w, verbose=True):
    e0 = Fr(1, n); one = Fr(1); worst = [(one, '')]; e = Pol([Fr(0), Fr(1)])
    def pos(p, nm, end=e0):
        mg, _ = margin(Pol.of(p), end); assert mg > 0, (nm, float(mg)); worst.append((mg, nm))
    # (H1) signs
    rho0, rho1 = rates(w); assert min(w[x] for x in ('chi1', 'chi0', 'psi')) > 0 and w['K'] > 1 and w['c']*e0 < 1
    for x in ('h', 'r', 'm2', 'a', 'B1', 'B2'): pos(w[x], x)
    pos(1-w['B2']*e, '1-B2 eps'); pos(w['B1']+w['B2']+rho1, 'B1+B2>=(1-r1)/eps'); pos(rho0, 'r0>=1')
    # (H2) the choice of K, polynomials in y = K a on [0,1]
    Bb = max(max(w[x].c[0], w[x].c[0]+w[x].c[1]*e0) for x in ('B1', 'B2'))
    assert Bb*e0 < 1
    vs = Bb*e0/(1-Bb*e0)*(1+1/w['psi']); y = Pol([Fr(0), one]); a = y*(1/w['K']); s = 1-y; tau = 1-(1-w['tau0'])*y; X = s*w['chi1']+y*w['chi0']
    pos(X*(tau*(2-tau)-s-vs*(s*a))-(tau-s)*(tau-s), 'K,0', one)
    pos(X*(tau*(2-tau)*(1-a)-s-vs*(s*a))-(tau-s)*(tau-s)-tau*(2*s-tau)*a, 'K,1', one)
    # (H3) the forms
    for nm, F in blocks(w).items():
        if nm[0] == 'T': pos(-Pol.of(F), nm); continue
        M = [[-Pol.of(x) for x in row] for row in F.M]
        if nm in ('B00', 'C0'):                                 # g does not occur
            assert all(all(c == 0 for c in M[1][j].c) and all(c == 0 for c in M[j][1].c) for j in range(len(M)))
            M = [[M[i][j] for j in range(len(M)) if j != 1] for i in range(len(M)) if i != 1]
        for m in range(1, len(M)+1): pos(det([r[:m] for r in M[:m]]), nm)
    # (H4) V_t >= low |X_t|^2, constant C; V_t >= (|grad f(w_t)|^2/2)/(g P) if s_{t-1}>=1/2, constant Gam (rounded upwards)
    am = max(one, 2*max(w['a'].c[0], w['a'].c[0]+w['a'].c[1]*e0)); u, q, r, m0, m1, m2, h = (w[x] for x in ('u', 'q', 'r', 'm0', 'm1', 'm2', 'h'))
    def ok(low): return all(margin(p, e0)[0] > 0 for p in ((u-low)*r-e*q*q, (m0-low)*m2-m1*m1, w['a']-low))
    def okg(g): return margin((g*m2-1)*m0-g*(m1*m1), e0)[0] > 0 and margin(2*g*(r*u-e*q*q)-h*h*e*u, e0)[0] > 0
    pos(u, 'u'); pos(m0, 'm0'); low = Fr(1, 2)
    while not ok(low): low -= Fr(1, 1000); assert low > 0
    g = Fr(1)
    while not okg(g): g += Fr(1, 2); assert g < 10**4
    up = lambda x: Fr(-((-x*10)//1), 10); C, Gam = up(am/(2*low)), up(am*g); wm = min(worst)
    if verbose:
        print('P >= %-5d c = %-5s c2 = %-4s kappa = %.2f sqrt(P) %+.2f : K = %.3f  C = %.1f  Gamma = %.1f  smallest relative Bernstein coefficient %.1e (%s)'
              % (n*n, float(w['c']), float(w['c2']), w['h'].c[0], w['h'].c[1], w['K'], C, Gam, wm[0], wm[1]))
    return C, Gam


def table():
    out = []
    for n, c, c2, K, tau0, h, chi1, psi, chi0, *v in TABLE:
        w = dict(c=Fr(c), c2=Fr(c2), K=Fr(K), tau0=Fr(tau0), chi1=Fr(chi1), psi=Fr(psi), chi0=Fr(chi0), h=Pol([Fr(x) for x in h]))
        w.update({k: Pol([Fr(x) for x in y]) for k, y in zip(KEYS, v)}); out.append((n, w))
    return out


class Problem:
    """f(y) = |y|^2/2 + sum_i psi_i(<g_i,y>-b_i), psi_i'' in {0,1} or smooth in (0,1];  A = I + G^T G"""
    def __init__(s, G, b, kind): s.G, s.b, s.kind = G, b, kind; s.A = np.eye(G.shape[1])+G.T@G
    def psi(s, t):
        if s.kind == 0: return .5*t*t, t, np.ones_like(t)                                    # quadratic
        if s.kind == 1: p = np.maximum(t, 0); return .5*p*p, p, (t > 0)*1.                    # one-sided quadratic
        r = np.sqrt(1+t*t); return r-1, t/r, r**-3                                           # smooth, curvature <= 1
    def fg(s, y):
        v, d, _ = s.psi(s.G@y-s.b); return .5*y@y+v.sum(), y+s.G.T@d
    def argmin(s, V, w, kap):
        """min over span V of f + kap/2 |y-w|^2 : Newton with line search"""
        GV = s.G@V; c = V.T@w; wV = V.T@w
        def F(c): v, d, dd = s.psi(GV@c-s.b); return .5*c@c+v.sum()+.5*kap*(c-wV)@(c-wV), c+GV.T@d+kap*(c-wV), dd
        for _ in range(100):
            v, g, dd = F(c)
            if np.linalg.norm(g) < 1e-13*(1+np.linalg.norm(s.b)*np.linalg.norm(GV, 2)): break
            st = -np.linalg.solve((1+kap)*np.eye(len(c))+GV.T@(dd[:, None]*GV), g); a = 1.
            while F(c+a*st)[0] > v+1e-4*a*(g@st)+1e-15*abs(v) and a > 1e-8: a /= 2
            c = c+a*st
        return V@c


def loss_lemma(n, w, rng, trials):
    """smallest eigenvalue of (sum of the brackets) - (claimed gain), as a form in (gamma, gamma', m, e-G, e'-G'), for
    B = P(I-E) + infinity*E, random E and v_{t+1}, v_{t+2} in R^4, relative to the largest one"""
    worst = np.inf
    for _ in range(trials):
        e = rng.uniform(0, 1)/n; B1, B2, K, c1, c0, psi = (float(w[x](e) if isinstance(w[x], Pol) else w[x]) for x in ('B1', 'B2', 'K', 'chi1', 'chi0', 'psi'))
        U = np.linalg.qr(rng.normal(size=(4, 4)))[0]; rk = int(rng.integers(1, 3)); th = rng.uniform(0, np.pi/2, 2)*rng.uniform(0, 1)
        v1 = np.cos(th[0])*U[:, 2]+np.sin(th[0])*U[:, 0]; v2 = np.cos(th[1])*U[:, 3]+np.sin(th[1])*U[:, rk-1]; v2 -= (v2@v1)*v1; v2 /= np.linalg.norm(v2)
        R = np.eye(4)-U[:, :rk]@U[:, :rk].T; al = 2-v1@R@v1-v2@R@v2; s = max(0., 1-K*al); l = 1-e*B2
        if s == 0: continue                                      # then the claim is F >= 0 without gain, trivial
        z = np.zeros((4, 4)); I = np.eye(4); Z = np.zeros((4, 1)); G = np.hstack([v1[:, None], Z, z, z, z]); H = np.hstack([Z, v2[:, None], z, z, z])
        m, p, q = (np.hstack([Z, Z]+[I if i == j else z for j in range(3)]) for i in range(3)); N = G-H; sq = lambda A: A.T@A
        cr = lambda A, B: A.T@B+B.T@A; F = (1-s*e*B2)*sq(R@(N+m))+s*e*B1*sq(R@(G+p))+s*e*B2*sq(R@(H+q))
        F -= s*l*(sq(N)+cr(N, m)-c1*sq(m))-(1-s)*c0*sq(m)+s*e*B1*(sq(G)+cr(G, p)-psi*sq(p))+s*e*B2*(sq(H)+cr(H, q)-psi*sq(q))
        ev = np.linalg.eigvalsh(F); worst = min(worst, ev[0]/ev[-1])
    return worst


def run(pb, k, n, w, C, Gam, N, forms):
    lam, U = np.linalg.eigh(pb.A); dim = len(lam); P = max(float(n*n), lam[-1-k]); E = U[:, dim-k:]; e = P**-.5
    f = {x: (v(e) if isinstance(v, Pol) else float(v)) for x, v in w.items()}; kap = f['h']/e
    r0, r1 = (1+p(e)*e for p in rates(w)); L = f['c']*f['c2']/(2*f['K'])
    Q = {nm: (Pol.of(q)(e) if nm[0] == 'T' else np.array([[Pol.of(x)(e) for x in row] for row in q.M])) for nm, q in forms.items()}
    ev = lambda nm, *v: sum(Q[nm][i, j]*np.dot(v[i], v[j]) for i in range(len(v)) for j in range(len(v)))
    ys = pb.argmin(np.eye(dim), np.zeros(dim), 0.); fs = pb.fg(ys)[0]; g0 = np.linalg.norm(pb.fg(np.zeros(dim))[1])
    y = np.zeros(dim); V = np.zeros((dim, 0)); dold = np.zeros(dim); a_ = []; F = []; st = []
    for t in range(N+1):
        fy, g = pb.fg(y); X = y-ys; G = g-V@(V.T@g); G -= V@(V.T@G); gam = np.linalg.norm(G)
        if gam < 1e-6*g0 or (F and fy-fs < 1e-8*F[0]) or V.shape[1] == dim: break
        F.append(fy-fs); v = G/gam; a_.append(np.sum((E.T@v)**2)); x = V@(V.T@X); z = v@X
        st.append((F[-1]-.5*X@X, x, dold/e, z, gam*e, X@X-x@x-z*z, v, g@g))
        V = np.column_stack([V, v]); yn = pb.argmin(V, y, kap); dold, y = yn-y, yn
    so = 0.; slack = low = sl2 = np.inf; Vo = None; nb = 0; gr = 0.
    for t, (h, x, D, z, g, T, v, gg) in enumerate(st):
        M = so*(f['m0']*z*z+2*f['m1']*z*g+f['m2']*g*g)+(1-so)*f['a']*z*z
        Vt = h+f['u']*x@x+e*(2*f['q']*x@D+f['r']*D@D)+M+f['a']*T; low = min(low, Vt/F[t]*float(C)/max(1, 2*f['a']))
        if so >= .5: gr = max(gr, .5*gg/(float(Gam)*P*F[0]*np.exp(-f['c']*e*(t-f['c2']*k))))
        if t:
            rs = so*r1+(1-so)*r0; assert rs <= np.exp(e*(L*(1-so)-f['c']))*(1+1e-12)
            ho, xo, Do, zo, go, To, vo, _ = st[t-1]; dv = D@vo; Dp = D-dv*vo; bnd = 0.
            for i, si in ((1, so), (0, 1-so)):
                bnd += si*(e*ev('A%d' % i, xo, Do, Dp)+ev('C%d' % i, z, g)+e*Q['T%d' % i]*T)
                bnd += si*sum(sj*ev('B%d%d' % (i, j), zo, go, dv) for j, sj in ((1, sold), (0, 1-sold)))
            slack = min(slack, -bnd/Vo); sl2 = min(sl2, (bnd-(Vt-rs*Vo))/Vo)
        sold = so
        if t+1 < len(st): so = max(0., 1-f['K']*(a_[t]+a_[t+1])); nb += so < 1
        Vo = Vt
    bound = max((F[m]/F[0])/(float(C)*np.exp(-f['c']*e*(m-f['c2']*k))) for m in range(len(F)))
    return slack, sl2, bound, len(F)-1, low, nb, gr


if __name__ == '__main__':
    ROWS = table(); Cs = [certify(n, w) for n, w in ROWS]; FO = [blocks(w) for n, w in ROWS]
    rng = np.random.default_rng(1)
    print('lemma on the loss by outliers, smallest relative eigenvalue: %.1e' % min(loss_lemma(n, w, rng, 1500) for n, w in ROWS))
    w1 = w2 = wl = np.inf; wb = wg = 0; ws = cnt = nbad = 0
    for trial in range(int(sys.argv[1]) if len(sys.argv) > 1 else 45):
        dim, m, ko = int(rng.integers(30, 80)), int(rng.integers(30, 80)), int(rng.integers(0, 6)); mn = min(m, dim)
        Q1 = np.linalg.qr(rng.normal(size=(m, m)))[0]; Q2 = np.linalg.qr(rng.normal(size=(dim, dim)))[0]
        s = np.sqrt(10**rng.uniform(1., 3.2))*rng.uniform(0, 1, mn)**rng.uniform(.2, 2); s[:ko] = np.sqrt(10**rng.uniform(3, 6, ko))
        G = (Q1[:, :mn]*s)@Q2[:, :mn].T; pb = Problem(G, rng.normal(size=m)*10**rng.uniform(-1, 1), trial % 3)
        for (n, w), (C, Gam), fo in zip(ROWS, Cs, FO):
            for k in sorted({0, ko, ko+2}):
                sl, s2, bd, N, lo, nb, gr = run(pb, k, n, w, C, Gam, 40, fo); wg = max(wg, gr)
                w1 = min(w1, sl); w2 = min(w2, s2); wb = max(wb, bd); wl = min(wl, lo); ws += N; cnt += 1; nbad += nb
    print('random problems: %d runs, %d steps (%d with s_t<1); min of (-forms)/V_t = %.1e ; min of (forms-(V_{t+1}-rV_t))/V_t = %.1e ;\n'
          '   max of error/bound = %.3f ; max of gap/bound = %.3f ; min of V_t/(lower bound) = %.3f' % (cnt, ws, nbad, w1, w2, wb, wg, wl))
    assert w1 > 0 and w2 > -1e-6 and wb < 1 and wg < 1 and wl > 1-1e-6
