"""Second test of the exact rate of exact subspace minimization (Theorems conj, sharp, Corollary DT, Proposition output).
Own implementation, 60 digits.  Written from the text of the paper only.
 1. all interpolation inequalities from explicit vectors, relations (relP), (Fzero), closed form of W_n, signs, P=1.01...1e6
 2. exact subspace minimization on the interpolating function (two different interpolants), the space being built only from
    the computed gradients, in a randomly rotated basis; every subproblem is certified by its KKT conditions
 3. root of the quartic, monotonicity, P_c, the bound C_P, the product bound, numbers quoted in the text
 4. constant of the proposition on other outputs
 5. the largest possible error for small N by semidefinite performance estimation, between rbar^N and the product bound"""
import sys, time
import mpmath as mp
import numpy as np
mp.mp.dps = 60
M = mp.mpf
def quart(P, s): return P**2*s**4+2*P*s**3-2*P*s-2*P+1
def root(P):
    lo, hi = M(0), M(1)
    for _ in range(230):
        c = (lo+hi)/2
        if quart(P, c) < 0: lo = c
        else: hi = c
    return (lo+hi)/2
def dot(a, b): return mp.fdot(a, b)
def data(P, N):
    s = root(P); m = 1-s; r = 1-s*s; a = (P*s*s-1)/(1+s); z = a+1; h = (1-s)/(2*s); c = P/(P-1)
    X = h*a*a+z*z/s**2; Fo = c*(P*z-(X+P)/2); sr = mp.sqrt(r)
    zeta = [z*sr**j for j in range(N+1)]+[z*sr**(N+1)/s]
    x = [[(a*m**(t-j)*sr**j if j < t else zeta[j]) for j in range(N+2)] for t in range(N+1)]+[[M(0)]*(N+2)]
    g = [[(P*sr**t if j == t else M(0)) for j in range(N+2)] for t in range(N+1)]+[[M(0)]*(N+2)]
    return dict(s=s, m=m, r=r, a=a, z=z, h=h, c=c, X=X, Fo=Fo, zeta=zeta, x=x, g=g, F=[Fo*r**t for t in range(N+1)]+[M(0)])

def test_pairs(P, N):
    """smallest slack of (pair) over all ordered pairs, relative to F_min(i,j); explicit vectors, no reduction"""
    d = data(P, N); p = 1/(P-1); x, g, F = d['x'], d['g'], d['F']; w = M('inf'); eq = M(0); n = N+2
    for i in range(n):
        for j in range(n):
            if i == j: continue
            dx = [u-v for u, v in zip(x[i], x[j])]; e = [u-v-y for u, v, y in zip(g[i], g[j], dx)]
            sl = (F[i]-F[j]-dot(g[j], dx)-dot(dx, dx)/2-p/2*dot(e, e))/max(F[i], F[j]); w = min(w, sl)
            q = d['c']/2*d['a']**2*d['h']*(d['m']**2/d['r'])                             # predicted slack of the tight pairs
            if j == i+1 and j <= N: eq = max(eq, abs(sl-q*d['s']**2*(d['m']**2/d['r'])**(i-1)/d['Fo']))
            if i == N+1: eq = max(eq, abs(sl-q*(d['m']**2/d['r'])**(j-1)/d['Fo']))
    return w, eq

def test_reduction(P, nmax):
    d = data(P, 1); s, m, r, a, z, h, c, X = (d[k] for k in ('s', 'm', 'r', 'a', 'z', 'h', 'c', 'X')); fo = d['Fo']/c; bad = M(0)
    rel = [s*s*a*a-2*(1-s)*(1+(1+s)*a), (P-1-(1+s)*a*(a+2)/2)/P, (d['Fo']-P/(2*s*s)*((2+s)*a+2)/(a+2))/d['Fo'], m*m/r-(1-s)/(1+s),
           ((fo-X/2-P/2+z)-(1-s*s)*(1-s+a)/s**3)/P]
    err = max(abs(v) for v in rel); low1 = low2 = M('inf')
    ns = sorted(set(list(range(1, 25))+[int(1.35**k) for k in range(1, 200) if 1.35**k < nmax]))
    for n in ns:
        if n <= 60:
            W = h*a*a*(1-m**n)**2+sum(r**l*(z-m**(n-l)*a)**2 for l in range(n))
            W2 = h*a*a*(1+r**n-2*m**n)+z*z/s**2*(1-r**n)-2*a*z/s*(r**n-m**n); err = max(err, abs(W-W2)/W)
        else: W = h*a*a*(1+r**n-2*m**n)+z*z/s**2*(1-r**n)-2*a*z/s*(r**n-m**n)
        v = z-m**n*a; S1 = fo*(1-r**n)-W/2-P/2*(1+r**n)+v; S2 = P*v-W/2-P/2*(1+r**n)-fo*(1-r**n)
        S2f = (r**n-m**n)*a*(P+1/s+(1+s)*a/(2*s)); err = max(err, abs(S2-S2f)/P**2)
        if n == 1: err = max(err, abs(S1)/P)
        else: low1 = min(low1, S1/P)
        assert S2f > 0; low2 = min(low2, S2/P)
    return err, low1

# ---- quadratic program min mu'H mu/2+q'mu on the simplex, active set in high precision, certified by KKT -----------------
def simplex_qp(H, q, start):
    n = len(q); A = sorted(start)
    for it in range(200):
        k = len(A); K = mp.zeros(k+1); b = mp.zeros(k+1, 1)
        for i in range(k):
            for j in range(k): K[i, j] = H[A[i], A[j]]
            K[i, k] = K[k, i] = 1; b[i] = -q[A[i]]
        b[k] = 1; sol = mp.lu_solve(K, b); mu = [sol[i] for i in range(k)]
        if min(mu) < -mp.mpf(10)**-40: A.pop(int(np.argmin([float(v) for v in mu]))); continue
        full = [M(0)]*n
        for i, v in zip(A, mu): full[i] = v
        gr = [mp.fsum(H[i, j]*full[j] for j in A)+q[i]+sol[k] for i in range(n)]; i = min(range(n), key=lambda i: gr[i])
        if gr[i] > -mp.mpf(10)**-38*(1+max(abs(v) for v in q)): return full, gr[i]
        A = sorted(A+[i])
    raise RuntimeError('active set')

def run_method(P, N, kind, seed):
    """exact subspace minimization on f(y) = phi(y+x_0).  kind 0: phi from the largest convex function with values <= c_i
    (the paper), kind 1: from the smallest one, max_i of the affine functions.  Returns the largest relative deviations."""
    d = data(P, N); L = P-1; n = N+2; rng = np.random.default_rng(seed)
    R = mp.qr(mp.matrix(rng.normal(size=(n, n)).tolist()))[0]                            # random rotation
    rot = lambda v: [mp.fsum(R[i, j]*v[j] for j in range(n)) for i in range(n)]
    x = [rot(v) for v in d['x']]; g = [rot(v) for v in d['g']]; F = d['F']
    e = [[u-v for u, v in zip(g[i], x[i])] for i in range(n)]; xi = [[u-v/L for u, v in zip(x[i], e[i])] for i in range(n)]
    c = [F[i]-dot(x[i], x[i])/2-dot(e[i], e[i])/(2*L) for i in range(n)]; x0 = x[0]; V = []; dev = devy = kkt = M(0); f0 = None
    for t in range(N+1):
        pr = lambda v: [dot(v, w) for w in V]                                            # coordinates in the current space
        if kind == 0:    # min over mu, y in span V of |z|^2/2 + sum mu_i c_i + L/2 |z-Xi mu|^2, z = x0+y
            PX = [pr(v) for v in xi]; p0 = pr(x0); H = mp.matrix(n, n); q = []
            for i in range(n):
                for j in range(n): H[i, j] = L*dot(xi[i], xi[j])-(L*L/P*dot(PX[i], PX[j]) if V else 0)
                q.append(c[i]-L*dot(x0, xi[i])+(L*dot(p0, PX[i]) if V else 0))
            mu, k = simplex_qp(H, q, [t]); b = [mp.fsum(mu[i]*xi[i][l] for i in range(n)) for l in range(n)]
            co = [(L*dot(b, w)-P*dot(x0, w))/P for w in V]
        else:            # max over lam of <beta,lam> + min_z |z|^2/2 + <E lam, z> - |E lam|^2/(2L)
            PE = [pr(v) for v in e]; p0 = pr(x0); H = mp.matrix(n, n); q = []
            for i in range(n):
                for j in range(n): H[i, j] = dot(e[i], e[j])/L+(dot(PE[i], PE[j]) if V else 0)
                q.append(-(c[i]-dot(e[i], xi[i])+dot(e[i], x0))+(dot(PE[i], p0) if V else 0))
            mu, k = simplex_qp(H, q, [t]); z_ = [mp.fsum(mu[i]*e[i][l] for i in range(n)) for l in range(n)]
            co = [-(dot(x0, w)+dot(z_, w)) for w in V]
        z = [x0[l]+mp.fsum(co[i]*V[i][l] for i in range(len(V))) for l in range(n)]
        if kind == 0:
            grad = [z[l]+L*(z[l]-b[l]) for l in range(n)]; dz = [u-v for u, v in zip(z, b)]
            val = dot(z, z)/2+dot(mu, c)+L/2*dot(dz, dz)
        else:
            grad = [u+v for u, v in zip(z, z_)]; val = dot(z, z)/2+mp.fsum(mu[i]*(c[i]+dot(e[i], z)-dot(e[i], xi[i])) for i in range(n))-dot(z_, z_)/(2*L)
        if t == 0: f0 = val
        dev = max(dev, abs(val/f0/d['r']**t-1)); devy = max(devy, mp.sqrt(sum((u-v)**2 for u, v in zip(z, x[t]))/dot(x[t], x[t])))
        gn = mp.sqrt(dot(grad, grad)); kkt = max([kkt, -k]+[abs(dot(grad, w))/gn for w in V])
        w = grad
        for _ in range(2):
            cc = [dot(w, v) for v in V]; w = [w[l]-mp.fsum(cc[i]*V[i][l] for i in range(len(V))) for l in range(n)]
        nw = mp.sqrt(dot(w, w)); V.append([u/nw for u in w])
    return dev, devy, kkt

def Bf(P, s): return (mp.sqrt((1+s)*(2*P-1+s))-s)/P
def pep(P,N):
    """vectors: X=x_0-x_*, d_1..d_N (x_t=x_0+d_t), g_0..g_N ; largest F_N for F_0=1 ; only g_t _|_ g_j (j<t), g_t _|_ d_j (j<=t)"""
    import cvxpy as cp
    n=2*N+2; I=np.eye(n); G=cp.Variable((n,n),PSD=True); F=cp.Variable(N+1); p=1/(P-1)
    x=[I[0]]+[I[0]+I[t] for t in range(1,N+1)]+[0*I[0]]; g=[I[N+1+t] for t in range(N+1)]+[0*I[0]]; f=[F[t] for t in range(N+1)]+[0]
    ip=lambda a,b: cp.sum(cp.multiply((np.outer(a,b)+np.outer(b,a))/2,G)); c=[F[0]==1]
    for i in range(N+2):
        for j in range(N+2):
            if i!=j: d=x[i]-x[j]; e=g[i]-g[j]-d; c.append(f[i]>=f[j]+ip(g[j],d)+ip(d,d)/2+p/2*ip(e,e))
    for t in range(N+1):
        c+=[G[N+1+t,N+1+j]==0 for j in range(t)]+[G[N+1+t,j]==0 for j in range(1,t+1)]
    pr=cp.Problem(cp.Maximize(F[N]),c); pr.solve(solver=cp.CLARABEL); A=G.value; res=0
    for t in range(1,N+1): res=max(res,1-sum(A[t,N+1+j]**2/A[N+1+j,N+1+j] for j in range(t))/A[t,t])
    return pr.value,res

if __name__ == '__main__':
    T = time.time(); Ps = [M(v) for v in ('1.01', '1.2', '1.9', '2', '2.5', '3', '3.0051', '3.01', '5', '10', '100', '1e4', '1e6')]
    print('      P       rbar        min slack(all pairs)  equalities   identities   min Sigma_n/P, n>=2   dev f    dev y    kkt')
    for P in Ps:
        w, eq = test_pairs(P, 14); er, l1 = test_reduction(P, 60*float(P)**.5+200)
        o = [run_method(P, 6, k, 5) for k in (0, 1)]; o = [max(a) for a in zip(*o)]; r = data(P, 1)['r']
        print('%9.4g %.9f %14.2e %17.1e %12.1e %14.3e %17.1e %.1e %.1e' % tuple(float(v) for v in (P, r, w, eq, er, l1, *o)))
        assert w > -M(10)**-50 and eq < M(10)**-50 and er < M(10)**-45 and l1 > 0 and max(o) < M(10)**-25
    # 3
    grid = [M(1)+M(10)**(M(k)/20) for k in range(-80, 161)]; S = [root(P) for P in grid]; assert all(u > v for u, v in zip(S, S[1:]))
    C = [(2+1/(P-1))*mp.exp(2*s*s/(1-s*s)) for P, s in zip(grid, S)]; assert all(u > v for u, v in zip(C, C[1:]))
    sc = mp.findroot(lambda s: s**3+4*s*s-4, M('.9')); Pc = 2/sc**4; r = 1-root(Pc)**2; print('P_c =', mp.nstr(Pc, 15), ' rbar-(1-sqrt(2/P_c)) =', mp.nstr(r-1+mp.sqrt(2/Pc), 3), '')
    print('C_P at P_c: %.4g ; at 10: %.4g ; 100: %.4g ; 1e6: %.4g' % tuple(float((2+1/(P-1))*mp.exp(2*root(P)**2/(1-root(P)**2))) for P in (Pc, M(10), M(100), M(10)**6)))
    for P, s in zip(grid, S):
        if P > 2: assert (1-s*s <= 1-mp.sqrt(2/P)) == (P >= Pc)
    ab = mp.findroot(lambda P: (1-root(P)**2)-(mp.sqrt(2/P)-1), M('1.3')); print('for P<2: rbar <= |1-sqrt(2/P)| iff P <= %.5f' % float(ab))
    worst = 0
    for P in Ps:                                      # product bound and C_P
        s = root(P); rb = 1-s*s; si = M(0); b = 1/mp.sqrt(P); pr = M(1)
        for i in range(400):
            pr *= (1-b)/rb; si = (b+si)/(1+si); b = Bf(P, si); worst = max(worst, pr/mp.exp(2*s*s/rb)); assert si <= s*(1+M(10)**-50) and pr >= 1
    print('max of prod(1-b_i)/rbar^N relative to exp(2 s^2/rbar): %.4f' % float(worst))
    def C2(P): s, q = root(P), 1/mp.sqrt(P); return (2+1/(P-1))*mp.exp((s*s-q+s*(1+s)*(s-q)/2)/(1-s*s))      # the constant of theorem `conj`
    for P in Ps:
        s = root(P); si = M(0); b = 1/mp.sqrt(P); pr = 2+1/(P-1)
        for i in range(400): pr *= (1-b)/(1-s*s); si = (b+si)/(1+si); b = Bf(P, si); assert pr <= C2(P)
    c2 = [C2(P) for P in grid]; assert all(u > v for u, v in zip(c2, c2[1:])); print('smaller constant C_P\': at P_c %.4g ; at 10: %.4g ; 100: %.4g' % tuple(float(C2(P)) for P in (Pc, M(10), M(100))))
    P = M(100); print('P=100: rbar %.4f  1-sqrt(2/P) %.4f  exp(-1/Theta) %.4f' % (1-root(P)**2, 1-mp.sqrt(2/P), mp.exp(-4/(1+mp.sqrt(1+8*P)))))
    for P in (M(10)**4, M(10)**8, M(10)**12): print('P=%.0e: -log(rbar)*Theta = %.5f, (that-1)*P^(1/4) = %.4f' % (P, -mp.log(1-root(P)**2)*(1+mp.sqrt(1+8*P))/4, (-mp.log(1-root(P)**2)*(1+mp.sqrt(1+8*P))/4-1)*P**M('.25')))
    # 4
    q = []
    for P in grid: d = data(P, 1); q.append(d['z']**2/(2*d['s']**2)/d['Fo'])
    print('proposition: (zeta^2/(2 s^2))/F_0 between %.4f (P=%.4g) and %.4f' % (float(min(q)), float(grid[q.index(min(q))]), float(max(q)))); assert min(q) > M(1)/3
    # 5
    for P,Ns in ((1.3,(1,2,3)),(2.5,(1,2,3,4)),(10.,range(1,10)),(100.,(1,2,4,6))):
        s=root(M(P)); rb=float(1-s*s)
        for N in Ns:
            si=M(0); b=1/mp.sqrt(P); q=2+1/(P-1)
            for i in range(N): q*=float(1-b); si=(b+si)/(1+si); b=Bf(M(P),si)
            v,res=pep(P,N); assert rb**N<v*(1+1e-6)<q; print('P=%g N=%d sup=%.6g sup/rbar^N=%.4f sup/product bound=%.4f  part of y_t outside the span %.1e'%(P,N,v,v/rb**N,v/q,res),flush=True)
    print('time %.0f s' % (time.time()-T))
