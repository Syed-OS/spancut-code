"""Second check of the constants in Theorem `prox`(a), independent of check_prox_constants.py (one core, a few minutes).

(a) The parameters are read from prox_constants_table.txt, not from the other script.
(b) The one-step quadratic form is built from the DEFINITIONS (optimality condition, the three inequalities, the gain of
    the lemma on the loss, V_t) and compared with the printed forms A, B, C, T as an identity in all symbols.
(c) Positivity for ALL eps in (0, eps_0] with another method: exact definiteness at one point eps_0 (rational LDL^T) and
    a Sturm count that shows that the determinant of the form has no zero in (0, eps_0]; so no eigenvalue changes sign.
    (H1), (H2), (H4) by Sturm counts too, with the printed C and Gamma.
(d) The lemma on the loss: minimum over the free vectors in closed form for random configurations.
(e) Runs of the method on random problems and an evolution strategy over the problem data that tries to violate the
    one-step inequality, the final bound and the bound for the gap.
(f) The comparison with the exact rate for kappa = 0.
usage: check_prox_constants_independent.py [seconds for (e), default 120]
"""
import re, sys, time, os
import numpy as np
import sympy as sp

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prox_constants_table.txt')
eps, y = sp.symbols('eps y', positive=True)
R = sp.Rational


def affine(txt):
    txt = txt.strip().strip('$').replace('\\,', '').replace(' ', '')
    m = re.fullmatch(r'(-?[\d.]+)(?:([+-][\d.]+)\\varepsilon)?', txt); assert m, txt
    return R(m.group(1)) + (R(m.group(2)) if m.group(2) else 0)*eps


def read_tables():
    t = open(TEX).read(); rows = [l for l in t.splitlines() if re.match(r'^[1-7]&', l)]
    assert len(rows) == 21
    out = []
    for i in range(7):
        a, b, c = ([x.strip() for x in rows[i+7*j].rstrip('\\').split('&')] for j in range(3))
        kap = re.fullmatch(r'\$([\d.]+)\\sqrt P-([\d.]+)\$', a[4]); w = dict(P0=int(a[1]), c=R(a[2]), c2=R(a[3]), C=R(a[5]), Gam=R(a[6]))
        w.update(K=R(b[1]), tau0=R(b[2]), h=affine(b[3]), chi1=R(b[4]), chi0=R(b[5]), psi=R(b[6]))
        assert sp.expand(w['h']-(R(kap.group(1))-R(kap.group(2))*eps)) == 0       # kappa = h/eps agrees with table 1
        w.update({n: affine(x) for n, x in zip(('u', 'q', 'r', 'm0', 'm1', 'm2', 'a', 'B1', 'B2'), c[1:])}); out.append(w)
    return out


NAMES = 'u q r m0 m1 m2 a B1 B2 h chi1 chi0 psi r1 r0'.split()
SY = dict(zip(NAMES, sp.symbols(NAMES)))


def one_step():
    """total(part; i, j): contribution of one coordinate to  h-terms + V_{t+1} - r V_t  from the definitions"""
    u, q, r, m0, m1, m2, a, B1, B2, h, c1, c0, psi, r1, r0 = (SY[n] for n in NAMES)
    kap = h/eps; x, D0, D, z, g = sp.symbols('x D0 D z g'); out = {}
    Q = lambda x, d: u*x**2+eps*(2*q*x*d/eps+r*d**2/eps**2)                          # d = eps*D
    M = lambda j, z, g: m0*z**2+2*m1*z*g+m2*g**2 if j else a*z**2
    for i in (1, 0):
        rr = r1 if i else r0; l = 1-eps*B2
        def rhs(X, dm, d, G, Gn):                                                  # one coordinate of all vectors
            Xn = X+d; et = G-kap*dm-X; en = Gn-kap*d-Xn; N = G-Gn; m = (kap+1)*d-kap*dm
            assert sp.expand(et-en-N-m) == 0
            up = (1-i*eps*B2)*en*d+i*eps*B1*et*X+i*eps*B2*en*Xn
            gain = i*l*(N**2+2*N*m-c1*m**2)-(1-i)*c0*m**2+i*eps*B1*(G**2+2*G*(et-G)-psi*(et-G)**2)+i*eps*B2*(Gn**2+2*Gn*(en-Gn)-psi*(en-Gn)**2)
            return up-eps**2/2*gain
        out['A', i] = (rhs(x, eps*D0, eps*D, 0, 0)+Q(x+eps*D, eps*D)-rr*Q(x, eps*D0), (x, D0, D))
        for j in (1, 0):
            out['B', i, j] = (rhs(z, 0, eps*D, g/eps, 0)+Q(z+eps*D, eps*D)-rr*M(j, z, g), (z, g, D))
        out['C', i] = (rhs(z, 0, 0, 0, g/eps)+M(i, z, g)-rr*a*z**2, (z, g))         # G_{t+1} = +gamma' v_{t+2}
        out['T', i] = (rhs(x, 0, 0, 0, 0)+a*x**2-rr*a*x**2, (x,))
    return out


def printed():
    """the forms as printed in the paper"""
    u, q, r, m0, m1, m2, a, b1, b2, h, c1, c0, psi, r1, r0 = (SY[n] for n in NAMES); H = h+eps; e = eps
    x, D0, D, z, g = sp.symbols('x D0 D z g'); o = {}; Q = lambda x, D: u*x**2+e*(2*q*x*D+r*D**2); h2 = R(1, 2)
    M = lambda j: m0*z**2+2*m1*z*g+m2*g**2 if j else a*z**2; l = 1-e*b2
    for i in (1, 0):
        B1, B2, li, X, ri = i*b1, i*b2, 1-e*i*b2, (l*c1 if i else c0), (r1 if i else r0)
        o['A', i] = -e*li*(x+H*D)*D-e*B1*(x+h*D0)*x-e*B2*(x+H*D)*(x+e*D)+e**2/2*X*(H*D-h*D0)**2+e**3/2*psi*(B1*(x+h*D0)**2+B2*(x+H*D)**2)+Q(x+e*D, D)-ri*Q(x, D0)
        for j in (1, 0):
            o['B', i, j] = (-e*li*(z+H*D)*D+B1*(g*z-e*z**2)-e*B2*(z+H*D)*(z+e*D)-i*(l/2*g**2+e*l*H*g*D+e*b1*(h2*g**2-e*g*z))
                            + e**2/2*X*H**2*D**2+e**3/2*psi*(B1*z**2+B2*(z+H*D)**2)+Q(z+e*D, D)-ri*M(j))
        o['C', i] = -i*(l/2*g**2+e*b2*(h2*g**2-e*g*z))+B2*g*z-e*(B1+B2)*(1-e**2/2*psi)*z**2+M(i)-ri*a*z**2
        o['T', i] = ((1-ri)*a-e*(B1+B2)*(1-e**2/2*psi))*x**2
    return o


def positive(p, v, end):
    """p > 0 on (0, end], exactly: Sturm count on [0, end] after division by the power of v"""
    p = sp.Poly(sp.expand(p), v, domain='QQ'); assert not p.is_zero
    while p.eval(0) == 0: p = sp.Poly(sp.quo(p, sp.Poly(v, v, domain='QQ')), v, domain='QQ')
    return p.eval(end) > 0 and p.eval(0) > 0 and p.count_roots(0, end) == 0


def neg_def(form, var, e0):
    """form < 0 for all eps in (0, e0]"""
    var = [v for v in var if sp.expand(sp.diff(form, v)) != 0]
    M = sp.Matrix(len(var), len(var), lambda i, j: sp.expand(-sp.diff(form, var[i], var[j])/2))
    N = M.subs(eps, e0); piv = []                                                    # LDL^T at eps_0
    for k in range(N.rows):
        piv.append(N[k, k]); assert piv[-1] > 0
        N = N-N[:, k]*N[k, :]/N[k, k]
    return positive(M.det(method='berkowitz') if M.rows > 1 else M[0, 0], eps, e0)


def certificate(w, forms):
    n = sp.sqrt(w['P0']); e0 = 1/n; assert e0.is_Rational
    x = w['c']*eps; r1 = sp.expand(1-x+x**2/2-x**3/6); L = w['c']*w['c2']/(2*w['K']); sub = {SY[k]: w[k] for k in NAMES if k in w}
    r0 = sp.expand(r1*(1+L*eps)); sub[SY['r1']] = r1; sub[SY['r0']] = r0; pos = lambda p: positive(p, eps, e0)
    assert all(pos(w[k]) for k in ('h', 'u', 'r', 'm0', 'm2', 'a', 'B1', 'B2')) and w['c']*e0 < 1                              # H1
    Bb = max(w[k].subs(eps, t) for k in ('B1', 'B2') for t in (0, e0)); assert Bb*e0 < 1
    assert pos(eps*(w['B1']+w['B2'])-1+r1) and pos(r0-1)
    vs = Bb*e0/(1-Bb*e0)*(1+1/w['psi']); a = y/w['K']; s = 1-y; tau = 1-(1-w['tau0'])*y; X = s*w['chi1']+(1-s)*w['chi0']         # H2
    for th in (0, 1):
        assert positive(X*(tau*(2-tau)*(1-th*a)-s-vs*s*a)-(tau-s)**2-th*tau*(2*s-tau)*a, y, 1)
    for nm, (F, var) in forms.items(): assert neg_def(sp.expand(F.subs(sub)), var, e0), nm                                    # H3
    am = max(1, *(2*w['a'].subs(eps, t) for t in (0, e0))); om = am/(2*w['C']); assert om <= R(1, 2)                           # H4
    assert pos((w['u']-om)*w['r']-eps*w['q']**2) and pos((w['m0']-om)*w['m2']-w['m1']**2) and pos(w['a']-om)
    G = w['Gam']/am; assert pos((G*w['m2']-1)*w['m0']-G*w['m1']**2) and pos(2*G*(w['r']*w['u']-eps*w['q']**2)-w['h']**2*eps*w['u'])
    return float(w['K']/(1+1/w['chi1']+vs)-1)


def loss(w, rng, trials):
    """lemma `loss`: for random orthonormal pairs v, v' and projectors E, minimum of (brackets - gain) >= 0; the choice in the proof
    of eta, zeta, xi is replaced by the optimal one for B = P(I-E) on ker E, eta in ker E"""
    f = {k: (sp.lambdify(eps, v) if hasattr(v, 'free_symbols') and v.free_symbols else (lambda t, v=float(v): v)) for k, v in w.items()}; wst = np.inf
    for _ in range(trials):
        e = rng.uniform(0, 1)**2/np.sqrt(w['P0']); e = max(e, 1e-4); B1, B2, K, c1, c0, psi = (f[k](e) for k in ('B1', 'B2', 'K', 'chi1', 'chi0', 'psi'))
        d = int(rng.integers(3, 7)); k = int(rng.integers(1, d)); E = np.linalg.qr(rng.normal(size=(d, k)))[0]; E = E@E.T; J = np.eye(d)-E
        sm = 10**rng.uniform(-4, 0); V = np.linalg.qr(J@rng.normal(size=(d, 2))+sm*rng.normal(size=(d, 2)))[0]; al = np.sum((E@V)**2); s = max(0, 1-K*al); l = 1-e*B2
        if s == 0: continue
        Z = np.zeros((d, d)); I = np.eye(d); o = np.zeros((d, 1)); G, H = (np.hstack([V[:, :1]]+[o]+[Z]*3), np.hstack([o, V[:, 1:]]+[Z]*3))
        m, p, q = (np.hstack([o, o]+[I if a == b else Z for a in range(3)]) for b in range(3)); N = G-H; S = lambda A, B: (A.T@B+B.T@A)/2
        L = (1-s*e*B2)*S(J@(N+m), J@(N+m))+s*e*B1*S(J@(G+p), J@(G+p))+s*e*B2*S(J@(H+q), J@(H+q))
        L -= s*l*(S(N, N)+2*S(N, m)-c1*S(m, m))-(1-s)*c0*S(m, m)+s*e*B1*(S(G, G)+2*S(G, p)-psi*S(p, p))+s*e*B2*(S(H, H)+2*S(H, q)-psi*S(q, q))
        wst = min(wst, np.linalg.eigvalsh(L)[0])
    return wst


class F:
    """f(y) = |y|^2/2 + sum psi_i((Gy-b)_i), psi'' in [0,1]: kinds quadratic, one-sided, Huber(1)"""
    def __init__(s, G, b, kind): s.G, s.b, s.kind = G, b, kind
    def psi(s, t):
        v, d, c = .5*t*t, t.copy(), np.ones_like(t); i = (s.kind == 1) & (t < 0); v[i] = d[i] = c[i] = 0
        i = (s.kind == 2) & (np.abs(t) > 1); v[i], d[i], c[i] = np.abs(t[i])-.5, np.sign(t[i]), 0; return v, d, c
    def val(s, y): v, d, c = s.psi(s.G@y-s.b); return .5*y@y+v.sum(), y+s.G.T@d
    def prox(s, V, w, kap):
        GV = s.G@V; c = V.T@w; cw = c.copy()
        def ev(c): v, d, k = s.psi(GV@c-s.b); return .5*c@c+v.sum()+.5*kap*np.sum((c-cw)**2), c+GV.T@d+kap*(c-cw), k
        tol = 1e-13*(1+np.abs(GV).max())*(1+np.abs(s.b).max())
        for _ in range(80):
            v, g, k = ev(c)
            if np.linalg.norm(g) < tol: break
            st = -np.linalg.solve((1+kap)*np.eye(len(c))+(GV.T*k)@GV, g); lo, hi = 0., 1.             # exact line search:
            while ev(c+hi*st)[1]@st > 0 and hi > 1e-14: hi /= 2                                       # slope is increasing
            if hi < 1:
                lo, hi = hi, 2*hi
                for _ in range(50): mid = (lo+hi)/2; lo, hi = (lo, mid) if ev(c+mid*st)[1]@st > 0 else (mid, hi)
            else: lo = 1.
            c = c+lo*st
        return V@c


def trajectory(pb, E, P, k, w, N, extra=0):
    """ratios (one step, bound for t >= 1, gap bound); directions are orthonormalised twice, w = numerical parameters at P.
    extra > 0: the last `extra` coordinates are the auxiliary ones of the proof, used as v_{t+1} whenever G_t = 0"""
    used = 0
    n = pb.G.shape[1]; e = P**-.5; kap = w['h']/e; ys = pb.prox(np.eye(n), np.zeros(n), 0.); fs, gs = pb.val(ys); wt = np.zeros(n); V = np.zeros((n, 0)); d = np.zeros(n)
    scale = np.linalg.norm(pb.val(wt)[1])
    if np.linalg.norm(gs) > 1e-8*scale or fs >= .999999*pb.val(wt)[0]: REJ[0] += 1; return None
    S = []; L = w['c']*w['c2']/(2*w['K']); r1 = 1-w['c']*e+(w['c']*e)**2/2-(w['c']*e)**3/6
    for t in range(min(N, n-1-extra if not extra else N)+1):
        f, g = pb.val(wt); G = g+kap*d
        if np.linalg.norm(V.T@G) > 1e-8*scale: REJ[0] += 1; return None                             # w_t is not the minimizer
        G = G-V@(V.T@G); G -= V@(V.T@G); gam = np.linalg.norm(G)
        if S and f-fs < 1e-9*S[0][0]: break
        if gam < 1e-7*(1+np.linalg.norm(g)):
            if used >= extra: break
            v = np.zeros(n); v[n-1-used] = 1.; used += 1; gam = 0.
        else: v = G/gam
        S.append((f-fs, wt-ys, d.copy(), V, v, gam, g@g)); V = np.column_stack([V, v]); wn = pb.prox(V, wt, kap); d = wn-wt; wt = wn
    a = [np.sum((E.T@s[4])**2) for s in S]; sp_ = 0.; one = fin = gap = 0.; Vo = None
    for t, (fg, X, d, V, v, gam, gg) in enumerate(S):
        x = V@(V.T@X); z = v@X; T = max(X@X-x@x-z*z, 0); D = d/e; g = e*gam
        Vt = fg-.5*X@X+w['u']*x@x+e*(2*w['q']*x@D+w['r']*D@D)+sp_*(w['m0']*z*z+2*w['m1']*z*g+w['m2']*g*g)+(1-sp_)*w['a']*z*z+w['a']*T
        if t: one = max(one, Vt/(rs*Vo))
        bd = S[0][0]*np.exp(-w['c']*e*(t-w['c2']*k)); fin = max(fin, fg/(w['C']*bd)) if t else 0.
        if t and sp_ >= .5: gap = max(gap, .5*gg/(w['Gam']*P*bd))
        if t+1 < len(S): sp_ = max(0., 1-w['K']*(a[t]+a[t+1])); rs = r1*(1+(1-sp_)*L*e); Vo = Vt
    return (one, fin, gap) if not extra else (one, fin, gap, used, len(S))


REJ = [0]                                                                   # runs rejected because a subproblem was not solved


def numeric(w, P):
    e = P**-.5; return {k: float(sp.sympify(v).subs(eps, e)) for k, v in w.items()}


def problem(th, n, m, k, P, kind):
    """theta -> data; the k outliers have size up to 1e7, the others fill [0, P-1], lambda_{k+1}(A) = P"""
    G = th[:m*n].reshape(m, n); U, _, Vt = np.linalg.svd(G, full_matrices=False); q = min(m, n); x = th[m*n:m*n+q]
    s = np.empty(q); s[:k] = np.sqrt(P-1+P*10**np.clip(2+x[:k], -2, 5)); s[k:] = np.sqrt(P-1)*np.abs(np.sin(x[k:]+1.2)); s[k] = np.sqrt(P-1)
    return F((U*s)@Vt, th[m*n+q:]*10, kind), Vt[:k].T


def attack(W, seconds, rng):
    """(1+1) evolution strategy with step size control over all data"""
    best = {}; t0 = time.time(); cnt = 0; job = 0; T = max(seconds/30, 1.)
    while time.time()-t0 < seconds:
        row = job % 7; goal = (job//7) % 3; k = int(rng.integers(0, 4)); job += 1; w0 = W[row]; P = w0['P0']*float(rng.choice([1, 1, 1.7, 30])); w = numeric(w0, P)
        n, m = int(rng.integers(8, 16)), int(rng.integers(8, 16)); kind = rng.integers(0, 3, m); q = min(n, m); N = n-1
        def val(th):
            pb, E = problem(th, n, m, k, P, kind); r = trajectory(pb, E, P, k, w, N); return (0, 0, 0) if r is None else r
        th = rng.normal(size=m*n+q+m); v = val(th); sg = .3; t1 = time.time()
        while time.time()-t1 < T:
            c = th+sg*rng.normal(size=th.size)*(rng.random(th.size) < rng.choice([.05, .3, 1])); vc = val(c); cnt += 1
            for i in range(3): best[row, i] = max(best.get((row, i), 0), vc[i])
            if vc[goal] >= v[goal]: th, v, sg = c, vc, min(sg*1.5, 1.)
            else: sg = max(sg*.9, 1e-4)
    return best, cnt


def degenerate(W, rng, trials):
    """few distinct eigenvalues or low rank: G_t = 0 after a few steps, and the proximal iteration goes on in a fixed space"""
    b = np.zeros(3); used = steps = 0
    for i in range(trials):
        w0 = W[i % 7]; P = float(w0['P0'])*rng.choice([1, 10]); k = int(rng.integers(0, 3)); q = int(rng.integers(max(k, 1), 5)); n, N = 6, 30
        s = np.sqrt((P-1)*rng.uniform(.0, 1, q)); s[:k] = np.sqrt(P*10**rng.uniform(0, 5, k)); V = np.linalg.qr(rng.normal(size=(n, q)))[0]
        G = np.hstack([(V*s).T, np.zeros((q, N+1))]); E = np.vstack([V[:, :k], np.zeros((N+1, k))])
        r = trajectory(F(G, rng.normal(size=q)*10, rng.integers(0, 3, q)), E, P, k, numeric(w0, P), N, N+1)
        if r is not None: b = np.maximum(b, r[:3]); used += r[3]; steps += r[4]
    return b, used, steps


def many_outliers(W, rng, trials):
    """k comparable with the number of steps"""
    b = np.zeros(3)
    for i in range(trials):
        w0 = W[i % 7]; P = float(w0['P0'])*rng.choice([1, 5]); k = int(rng.integers(5, 25)); n = m = 50
        pb, E = problem(np.concatenate([rng.normal(size=m*n), rng.normal(size=n)*2, rng.normal(size=m)*rng.choice([.1, 1])]), n, m, k, P, rng.integers(0, 3, m))
        r = trajectory(pb, E, P, k, numeric(w0, P), 48)
        if r is not None: b = np.maximum(b, r)
    return b


def break_even(w, P, k):
    """log10(1/delta) from which on  sqrt(P)/c log(C/delta) + c2 k  <=  Theta log(2/delta) + 2k + 1/2,  Theta = sqrt(P/2)+1/2"""
    a, Th = P**.5/float(w['c']), (P/2)**.5+.5
    return (a*np.log(float(w['C']))+float(w['c2'])*k-Th*np.log(2)-2*k-.5)/(Th-a)/np.log(10)


def exact_rate(P):
    c = [P*P, 2*P, 0, -2*P, 1-2*P]; s = [z.real for z in np.roots(c) if abs(z.imag) < 1e-12 and 0 < z.real < 1]; assert len(s) == 1; return 1-s[0]**2


if __name__ == '__main__':
    W = read_tables(); fo = one_step(); pr = printed()
    for k in fo: assert sp.expand(fo[k][0]-pr[k]) == 0, k
    print('forms rebuilt from the definitions = printed forms, identically in all parameters')
    t0 = time.time()
    for i, w in enumerate(W): print('row %d: (H1)-(H4) hold on (0, 1/%d], printed C and Gamma included;  K/(1+1/chi1+varsigma)-1 = %.4f' % (i+1, sp.sqrt(w['P0']), certificate(w, fo)))
    print('exact certificate: %.1f s' % (time.time()-t0)); rng = np.random.default_rng(7)
    print('loss lemma, smallest eigenvalue: %.1e' % min(loss(w, rng, 4000) for w in W))
    print('comparison of e^{-c/sqrt P} with the exact factor for kappa = 0 (k = 0) and with triple momentum')
    for i, w in enumerate(W):
        c = float(w['c']); b = lambda P: np.exp(-c/np.sqrt(P))-exact_rate(P); P0 = w['P0']
        gr = np.geomspace(P0, 1e8, 20000); sgn = np.array([b(P) for P in gr]) < 0; first = gr[np.argmax(sgn)] if sgn.any() else np.inf
        print('  row %d: P0 = %d: bound %.4f, exact kappa=0 %.4f (exponent %.3f), triple momentum %.4f; bound better for P >= %.0f (and for all larger grid values: %s)'
              % (i+1, P0, np.exp(-c/P0**.5), exact_rate(P0), -np.log(exact_rate(P0))*P0**.5, (1-P0**-.5)**2, first, bool(sgn[np.argmax(sgn):].all())))
    print('break-even accuracy -log10(delta) against the PROVED bound for kappa = 0 with outliers (corollary `gen`)')
    for i in (0, 3, 6): print('  row %d: ' % (i+1)+'; '.join('P=%g: ' % P+' '.join('k=%d:%.1f' % (k, break_even(W[i], P, k)) for k in (0, 1, 5, 10, 20)) for P in (100, 1e3, 1e4) if P >= W[i]['P0']))
    print('degenerate runs (ratios), auxiliary directions used, steps:', *degenerate(W, rng, 700)); print('many outliers (ratios):', many_outliers(W, rng, 140), ' rejected runs: %d of 840' % REJ[0]); REJ[0] = 0
    sec = float(sys.argv[1]) if len(sys.argv) > 1 else 120.
    best, cnt = attack(W, sec, rng); print('attack: %d trajectories, %d rejected; largest ratios  row: V_{t+1}/(r V_t), error/bound (t >= 1), gap/bound' % (cnt, REJ[0]))
    for r in range(7): print('  %d: %s' % (r+1, '  '.join('%.4f' % best.get((r, i), 0) for i in range(3))))
    assert max(best.values()) < 1
