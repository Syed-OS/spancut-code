"""Independent check of Theorem memlow (more outliers than Ritz vectors) and of its proof.

Part A  the lemma of Step 1 in the limit eta -> 0: every constant and every residue of l modulo 2m,
        l from -4m to 4m, for many m = q+2 and s <= 1/(20 m); closed formulas against vectors.
Part B  builds the instance (eta, delta > 0) in high precision and runs Algorithm alg on it as a black box:
        the solver sees only G = I, b, the pieces of r, mu and the starting point. The model step is an
        active-set method for the dual quadratic program, x(y) is computed again by a separate solve,
        the line search minimizes the piecewise quadratic function on [0,1] by enumeration, the space is
        orthonormalized with a rank test. The run does not use the formulas for X_n, Y_n, h_n; these are
        only compared with it afterwards.
Part C  the same problem with full memory, with other choices of the Ritz vectors and with perturbed data.

Usage: python check_memlow.py [quick]
"""
import random
import sys
import time

import numpy as np
from mpmath import mp, mpf, matrix, lu_solve, sqrt, fdot, log

mp.dps = 110
RANK = mpf(10) ** (-45)
OK = mpf(10) ** (-40)
LONG = 60                                                       # iterations of the comparison runs


# ---------------------------------------------------------------- part A
def part_a():
    worst = dict(alpha=9, beta=9, py=9, pX_small=9, pX_large=9, pairs=9)
    err = 0.0
    for m in list(range(2, 13)) + [20, 35, 60]:
        for c in (1.0, 0.7, 0.3, 0.1, 0.01):
            s = c / (20 * m)
            rho, e = 1 - 4 * s, 2 * s
            Q = np.zeros((m, m))
            for j in range(m - 1):
                Q[j + 1, j] = 1
            Q[0, m - 1] = -1
            e1 = np.eye(m)[0]
            u = np.linalg.solve(np.eye(m) - rho * Q, e * e1)          # e * sum rho^i Q^i e_1
            om = rho ** m
            eps = e / (1 + om)
            err = max(err, np.abs(u - eps * rho ** np.arange(m)).max())
            x = u - e1
            p = -u - s * s * x
            alpha = p @ x / 2
            zeta_eta = -(1 + s * s) * ((u - e * e1) @ e1) / rho
            beta = zeta_eta / 4
            worst['alpha'] = min(worst['alpha'], alpha / eps - 9 / 20)
            worst['beta'] = min(worst['beta'], beta / eps - 1 / 5)
            Qi = [np.linalg.matrix_power(Q, l) for l in range(2 * m)]
            for l in range(-4 * m, 4 * m + 1):
                R, lam = Qi[l % (2 * m)], rho ** l
                # slope p_j, point Y_i, divided by eps rho^(i+j)
                worst['py'] = min(worst['py'], 0.1 - p @ R @ u / eps)
                worst['pairs'] = min(worst['pairs'], (alpha + beta * lam ** 2 - lam * (p @ R @ u)) / eps)
                r = l % (2 * m)
                D = p @ (x - R @ x)
                if r == 0:
                    err = max(err, abs(D))
                elif r < m:
                    low = r * s * s * (8 * (om ** 2 + om - 1) / (1 + om) ** 2 - 1 - 2 * eps ** 2)
                    worst['pX_small'] = min(worst['pX_small'], (D - low) / s ** 2)
                    worst['fraction'] = min(worst.get('fraction', 9), low / (r * s * s))
                    nu = ((u - R @ u) @ (u - R @ u)) / (2 * eps ** 2)
                    worst['2l'] = min(worst.get('2l', 9), 2 * r - nu)
                else:
                    worst['pX_large'] = min(worst['pX_large'], D / eps - (1 - 1 / 9 - 1 / 20))
                if l != 0:
                    val = alpha * (1 + lam ** 2) - lam * (p @ R @ x)
                    err = max(err, abs(val - alpha * (1 - lam) ** 2 - lam * D) / (1 + lam ** 2))
                    assert val > 0
    print('A: slack of each estimate (must be >= 0):')
    for k, v in worst.items():
        print('   %-9s %.3e' % (k, v))
    print('   largest error of the closed formulas %.1e' % err)
    assert min(worst.values()) > -1e-12 and err < 1e-12


def part_a_asymptotic():
    """Last paragraph of the appendix: rho = 1 - c s, e = c s/2 works for c > 2 sqrt 2 and fails for c < 2 sqrt 2."""
    out = []
    for c in (2.7, 2.8, 2.86, 3.0):
        low = 9.0
        for m in (2, 3, 5, 10):
            s = 1e-4 / m
            rho, e = 1 - c * s, c * s / 2
            Q = np.zeros((m, m))
            Q[range(1, m), range(m - 1)] = 1
            Q[0, m - 1] = -1
            e1 = np.eye(m)[0]
            u = np.linalg.solve(np.eye(m) - rho * Q, e * e1)
            x = u - e1
            p = -u - s * s * x
            low = min([low] + [p @ (x - np.linalg.matrix_power(Q, l) @ x) / s ** 2 for l in range(1, 2 * m)])
        out.append('c = %.2f: %.3f' % (c, low))
    print('A: smallest Delta_l / s^2 for s -> 0 with e = c s/2 (limit c^2/8 - 1):  ' + ',  '.join(out))


# ---------------------------------------------------------------- small vector tools
def dot(a, b):
    return fdot(a, b)


def lin(*terms):
    n = len(terms[0][1])
    return [fdot((c, v[i]) for c, v in terms) for i in range(n)]


def norm(a):
    return sqrt(dot(a, a))


def orth(vectors):
    """Orthonormal basis of the span, with a rank test relative to the length of each vector."""
    V = []
    for w in vectors:
        n0 = norm(w)
        if n0 == 0:
            continue
        w = [c / n0 for c in w]
        for _ in range(2):
            for v in V:
                w = lin((1, w), (-dot(v, w), v))
        n1 = norm(w)
        if n1 > RANK:
            V.append([c / n1 for c in w])
    return V


def proj(V, w):
    out = [mpf(0)] * len(w)
    for v in V:
        out = lin((1, out), (dot(v, w), v))
    return out


# ---------------------------------------------------------------- the instance
def instance(q, P, N, theta):
    m, d = q + 2, q + 4
    s = 1 / sqrt(mpf(P) - 1)
    assert s * 20 * m <= 1 + mpf(10) ** (-50)
    rho, e = 1 - 4 * s, 2 * s

    def unit(i):
        return [mpf(int(i == j)) for j in range(d)]             # e_1..e_m, f_0, yhat

    yhat = unit(m + 1)

    def zero_order(eta):
        c = sqrt(1 - m * eta ** 2)
        f = [eta] * m + [c, mpf(0)]
        fp = [eta] + [mpf(0)] * (m - 1) + [c, mpf(0)]
        e1 = unit(0)
        eprime = lin((-1, e1), (2 * eta / dot(fp, fp), fp))

        def Q(w):                                              # w = sum a_j e_j + a_0 f
            a0 = w[m] / c
            out = [a0 * t for t in f]
            for j in range(m):
                a = w[j] - a0 * eta
                out = lin((1, out), (a, unit(j + 1) if j < m - 1 else eprime))
            return out
        # Q is orthogonal and fixes f
        B = [Q(unit(j)) for j in range(m + 1)]
        for i in range(m + 1):
            for j in range(m + 1):
                assert abs(dot(B[i], B[j]) - int(i == j)) < OK
        assert norm(lin((1, Q(f)), (-1, f))) < OK
        # Y_0 = e (I - rho Q)^(-1) e_1
        M = matrix(m + 1, m + 1)
        for j in range(m + 1):
            for i in range(m + 1):
                M[i, j] = int(i == j) - rho * B[j][i]
        Y0 = list(lu_solve(M, matrix([e] + [0] * m))) + [mpf(0)]
        h, Y = [e1], [Y0]
        for n in range(N + 1):
            h.append([rho * t for t in Q(h[-1])])
            Y.append([rho * t for t in Q(Y[-1])])
        zeta = -(1 + s * s) * dot(Y[1], h[0]) / (rho * eta)
        return f, zeta, h[:N + 1], Y

    def triples(f, zeta0, h, tail):
        Y = [None] * (N + 1) + [tail]
        for n in range(N, -1, -1):
            Y[n] = lin((1, Y[n + 1]), (e, h[n]))
        X = [lin((1, Y[n]), (-1, h[n])) for n in range(N + 1)]
        z = [zeta0] + [-(1 + s * s) * dot(Y[n], h[n - 1]) / dot(f, h[n - 1]) for n in range(1, N + 1)]
        T = []
        for n in range(N + 1):
            p = lin((-1, Y[n]), (-s * s, X[n]))
            T.append((X[n], p, dot(p, X[n]) / 2))
            zz = [z[n] * t for t in f]
            T.append((Y[n], zz, dot(zz, Y[n]) / 2))
        T.append(([mpf(0)] * d, [mpf(0)] * d, mpf(0)))
        return T, X, Y

    def margin(T):
        return min(T[i][2] - T[j][2] - dot(T[j][1], lin((1, T[i][0]), (-1, T[j][0])))
                   for i in range(len(T)) for j in range(len(T)) if i != j)

    eta = mpf(1) / 4 / m
    while True:
        f, zeta, h0, Yall = zero_order(eta)
        T0, X0, Y0 = triples(f, zeta, h0, Yall[N + 1])
        if margin(T0) > 0:
            break
        eta /= 4
    assert max(norm(lin((1, Y0[n]), (-1, Yall[n]))) for n in range(N + 2)) < OK      # tail is consistent

    def solve_h(delta):
        h = [list(v) for v in h0]
        eqs = [(n, n - j) for n in range(N + 1) for j in range(1, min(n, q + 1) + 1)]
        size = len(eqs) + N + 1
        for _ in range(60):
            Y = [None] * (N + 1) + [Yall[N + 1]]
            for n in range(N, -1, -1):
                Y[n] = lin((1, Y[n + 1]), (e, h[n]))
            res, rows = [], []
            for n, k in eqs:
                res.append(dot(h[n], h[k]))
                rows.append({n: h[k], k: h[n]})
            for n in range(N + 1):
                w = lin((1, yhat), (delta, Y[n]))
                res.append(dot(h[n], w))
                row = {i: [delta * e * t for t in h[n]] for i in range(n, N + 1)}
                row[n] = lin((1, row[n]), (1, w))
                rows.append(row)
            if max(abs(r) for r in res) < mpf(10) ** (-mp.dps + 12):
                return h
            A = matrix(size, size)
            for i in range(size):
                for j in range(i + 1):
                    A[i, j] = A[j, i] = sum((dot(rows[i][k], rows[j][k]) for k in rows[i] if k in rows[j]), mpf(0))
            y = lu_solve(A, matrix([-r for r in res]))
            for i in range(size):
                for k, w in rows[i].items():
                    h[k] = lin((1, h[k]), (y[i], w))
        raise RuntimeError('Newton iteration for Step 2 did not converge')

    delta = mpf(1) / 100
    while True:
        try:
            h = solve_h(delta)
            T, X, Y = triples(f, zeta, h, Yall[N + 1])

            def gap(n):
                return dot(Y[n], h[n]) / 2 + (1 + s * s) / 2 * dot(Y[n], Y[n]) + T[2 * n + 1][2]
            if margin(T) > 0 and gap(N) >= theta * rho ** (2 * N) * gap(0):
                break
        except RuntimeError:
            pass
        delta /= 10
    ystar = [t / delta for t in yhat]
    pieces = [(g, nu - dot(g, x)) for x, g, nu in T]             # affine functions a + <g,x>
    prob = dict(d=d, s=s, b=[-t for t in ystar], c0=[-t for t in ystar], pieces=pieces, start=Y[0])
    return prob, dict(X=X, Y=Y, h=h, rho=rho, eta=eta, delta=delta, margin=margin(T), ystar=ystar,
                      gaps=[gap(n) for n in range(N + 1)])


# ---------------------------------------------------------------- the solver (black box)
def mul(prob, x):
    G = prob.get('G')
    return x if G is None else [dot(row, x) for row in G]


def mult(prob, y):                                             # G^* y
    G = prob.get('G')
    return y if G is None else lin(*zip(y, G))


def qp(prob, V, y):
    """argmin over x of 1/2 |V'(Gx-b)|^2 + r(x) + <y,Gx>, by an active-set method on the dual (simplex)."""
    s2 = prob['s'] ** 2
    b, pieces = prob['b'], prob['pieces']
    l0 = lin((1, prob['c0']), (1, mult(prob, y)), (-1, mult(prob, proj(V, b))))

    if prob.get('G') is None:
        def inv(w):                                            # (VV' + s2 I)^(-1) w
            return lin((1 / s2, w), (1 / (1 + s2) - 1 / s2, proj(V, w)))
    else:
        W0 = [mult(prob, v) for v in V]
        M = matrix(prob['d'], prob['d'])
        for i in range(prob['d']):
            for j in range(prob['d']):
                M[i, j] = s2 * int(i == j) + sum((w[i] * w[j] for w in W0), mpf(0))
        Minv = M ** -1
        Mrows = [[Minv[i, j] for j in range(prob['d'])] for i in range(prob['d'])]

        def inv(w):                                            # (G'VV'G + s2 I)^(-1) w
            return [dot(row, w) for row in Mrows]
    Ml = inv(l0)
    Mg = [inv(g) for g, _ in pieces]
    K = len(pieces)
    G = [[None] * K for _ in range(K)]

    def gram(i, j):
        if G[i][j] is None:
            G[i][j] = G[j][i] = dot(pieces[i][0], Mg[j])
        return G[i][j]
    cvec = [dot(pieces[i][0], Ml) - pieces[i][1] for i in range(K)]   # gradient of the dual at lambda = 0

    def primal(W, lam):
        return lin((-1, Ml), *[(-lam[i], Mg[i]) for i in W])

    # start: best single piece
    i0 = min(range(K), key=lambda i: gram(i, i) / 2 + cvec[i])
    W, lam = [i0], {i0: mpf(1)}
    for _ in range(500):
        x = primal(W, lam)
        vals = [a + dot(g, x) for g, a in pieces]
        tau = vals[W[0]]
        k = max(range(K), key=lambda i: vals[i])
        if vals[k] - tau <= OK * (1 + abs(tau)):
            return x
        # if g_k is an affine combination of the active slopes: exchange step along the null direction
        n = len(W)
        A = matrix(n + 1, n + 1)
        rhs = matrix(n + 1, 1)
        for i in range(n):
            for j in range(n):
                A[i, j] = gram(W[i], W[j])
            A[i, n] = A[n, i] = 1
            rhs[i] = gram(W[i], k)
        rhs[n] = 1
        mu = lu_solve(A, rhs)
        rest = lin((1, pieces[k][0]), *[(-mu[i], pieces[W[i]][0]) for i in range(n)])
        lam[k] = mpf(0)
        if norm(rest) < RANK * (1 + norm(pieces[k][0])):
            t, out = min((lam[W[i]] / mu[i], i) for i in range(n) if mu[i] > OK)
            for i in range(n):
                lam[W[i]] -= t * mu[i]
            lam[k] = t
            del lam[W[out]]
            del W[out]
        W.append(k)
        while True:
            n = len(W)
            A = matrix(n + 1, n + 1)
            rhs = matrix(n + 1, 1)
            for i in range(n):
                for j in range(n):
                    A[i, j] = gram(W[i], W[j])
                A[i, n] = A[n, i] = 1
                rhs[i] = -cvec[W[i]]
            rhs[n] = 1
            sol = lu_solve(A, rhs)
            if min(sol[i] for i in range(n)) > 0:
                for i in range(n):
                    lam[W[i]] = sol[i]
                break
            t, out = min((lam[W[i]] / (lam[W[i]] - sol[i]), i) for i in range(n) if sol[i] <= 0)
            for i in range(n):
                lam[W[i]] += t * (sol[i] - lam[W[i]])
            del lam[W[out]]
            del W[out]
    raise RuntimeError('active set')


def rfun(prob, x):
    return dot(prob['c0'], x) + prob['s'] ** 2 / 2 * dot(x, x) + max(a + dot(g, x) for g, a in prob['pieces'])


def Ffun(prob, x):
    r = lin((1, mul(prob, x)), (-1, prob['b']))
    return dot(r, r) / 2 + rfun(prob, x)


def line_search(prob, x, w):
    """Exact minimizer of F on [x, w]: stationary points of the pieces, kinks and end points."""
    dd = lin((1, w), (-1, x))
    Gd = mul(prob, dd)
    A = dot(Gd, Gd) + prob['s'] ** 2 * dot(dd, dd)
    r = lin((1, mul(prob, x)), (-1, prob['b']))
    B = dot(r, Gd) + dot(prob['c0'], dd) + prob['s'] ** 2 * dot(x, dd)
    al = [a + dot(g, x) for g, a in prob['pieces']]
    be = [dot(g, dd) for g, a in prob['pieces']]
    cand = [mpf(0), mpf(1)] + [-(B + t) / A for t in be]
    cand += [(al[j] - al[i]) / (be[i] - be[j]) for i in range(len(al)) for j in range(i) if be[i] != be[j]]
    cand = [t for t in cand if 0 <= t <= 1]
    t = min(cand, key=lambda t: A * t * t / 2 + B * t + max(a + c * t for a, c in zip(al, be)))
    return t, lin((1, x), (t, dd))


def run(prob, iters, memory, choice='recent', seed=0):
    """Algorithm alg; memory = None (full) or q. Returns the certified gaps g_1, g_2, ... and the history."""
    rng = random.Random(seed)
    b = prob['b']
    xh = prob['start']
    S = orth([lin((1, mul(prob, xh)), (-1, b))])
    vs, gaps, hist = [], [], []
    zero = [mpf(0)] * prob['d']
    for t in range(1, iters + 1):
        xm = qp(prob, S, zero)
        y = proj(S, lin((1, mul(prob, xm)), (-1, b)))
        xn = qp(prob, [], y)                                   # x(y_t), independent of the model step
        assert norm(lin((1, xn), (-1, xm))) < mpf(10) ** (-25) * (1 + norm(xn))
        L = -dot(y, y) / 2 - dot(y, b) + rfun(prob, xn) + dot(y, mul(prob, xn))
        gaps.append(Ffun(prob, xh) - L)
        res = lin((1, mul(prob, xn)), (-1, b), (-1, y))
        assert max([abs(dot(v, res)) for v in S] + [mpf(0)]) < mpf(10) ** (-25)   # first of the three facts
        dt = norm(res)
        step, xh1 = line_search(prob, xh, xn)
        hist.append(dict(y=y, x=xn, xh=xh, step=step, dimS=len(S)))
        if dt < mpf(10) ** (-30):
            gaps.append(Ffun(prob, xh1) - L)
            break
        v = [c / dt for c in res]
        Sbar = orth(S + [v])
        a = lin((1, mul(prob, xh1)), (-1, b))
        if memory is None:
            S = Sbar
        else:
            q = min(memory, len(Sbar))
            if choice == 'recent':                             # v_t, ..., v_(t-q+1), filled up if too few exist
                K = [w for w in reversed(vs)][:q]
                for w in K:
                    assert norm(lin((1, w), (-1, proj(Sbar, w)))) < mpf(10) ** (-25)       # admissible
                assert all(abs(dot(K[i], K[j])) < mpf(10) ** (-25) for i in range(len(K)) for j in range(i))
                if len(K) < q:
                    K = orth(K + Sbar)[:q]
            elif choice == 'ritz':                             # leading Ritz vectors of GG^* on Sbar
                W = [mult(prob, w) for w in Sbar]
                A = matrix(len(W), len(W))
                for i in range(len(W)):
                    for j in range(len(W)):
                        A[i, j] = dot(W[i], W[j])
                _, U = mp.eigsy(A)                             # ascending order
                n = len(W)
                K = [lin(*[(U[i, n - 1 - k], Sbar[i]) for i in range(n)]) for k in range(q)]
            elif choice == 'oldest':
                K = orth(vs + Sbar)[:q]
                K = [w for w in K if norm(lin((1, w), (-1, proj(Sbar, w)))) < mpf(10) ** (-25)]
                K = orth(K + Sbar)[:q]
            else:                                              # a random orthonormal basis of Sbar
                K = orth([lin(*[(mpf(rng.gauss(0, 1)), w) for w in Sbar]) for _ in range(q)]) if q else []
            hist[-1]['nK'] = len(K)
            S = orth(K + [y, a, v])
        vs.append(v)
        xh = xh1
    return gaps, hist


def decay(g, N):
    """Relative gap g_{N+1}/g_1 and the first iterations with a relative gap below 1e-3 and 1e-6."""
    val = mp.nstr(g[N] / g[0], 6) if len(g) > N else '0 (solved in iteration %d)' % (len(g) - 1)
    first = [next((n for n in range(len(g)) if g[n] <= mpf(10) ** (-k) * g[0]), None) for k in (3, 6)]
    return 'g_{N+1}/g_1 = %s; iterations for 1e-3, 1e-6: %s' % (val, first)


def part_bc(cases, theta=mpf('0.99')):
    for q, P, N in cases:
        t0 = time.time()
        prob, info = instance(q, P, N, theta)
        t1 = time.time()
        g, hist = run(prob, N + 1, q)
        rho = info['rho']
        assert len(g) == N + 1
        exy = max(norm(lin((1, hist[n]['y']), (-1, info['ystar']), (-1, info['Y'][n]))) for n in range(N + 1))
        exx = max(norm(lin((1, hist[n]['x']), (-1, info['X'][n]))) for n in range(N + 1))
        exh = max(norm(lin((1, hist[n]['xh']), (-1, info['Y'][n]))) for n in range(N + 1))
        egap = max(abs(g[n] / info['gaps'][n] - 1) for n in range(N + 1))
        ratio = [g[n] / g[0] / rho ** (2 * n) for n in range(N + 1)]
        print('B: q=%d P=%s N=%d  eta=%s delta=%s  smallest margin %s' %
              (q, P, N, mp.nstr(info['eta'], 3), mp.nstr(info['delta'], 3), mp.nstr(info['margin'], 3)))
        print('   run against formulas: y %s, x %s, xhat %s, gap (rel.) %s' %
              tuple(mp.nstr(v, 2) for v in (exy, exx, exh, egap)))
        print('   step length / 2s in [%s, %s], dim S_t %s, Ritz vectors kept %s' %
              (mp.nstr(min(h['step'] for h in hist[:-1]) / (2 * prob['s']), 8),
               mp.nstr(max(h['step'] for h in hist[:-1]) / (2 * prob['s']), 8),
               [h['dimS'] for h in hist], [h['nK'] for h in hist if 'nK' in h]))
        print('   g_{N+1}/g_1 = %s, bound theta rho^(2N) = %s, min and max of g_{n+1}/(g_1 rho^(2n)) %s %s' %
              (mp.nstr(g[N] / g[0], 8), mp.nstr(theta * rho ** (2 * N), 8), mp.nstr(min(ratio), 10),
               mp.nstr(max(ratio), 10)))
        assert g[N] >= theta * rho ** (2 * N) * g[0]
        assert max(exy, exx, exh) < mpf(10) ** (-20)
        eps = g[N] / g[0]
        print('   (sqrt(P-1)/8-1/2) log(g_1/g_{N+1}) = %s <= N = %d' %
              (mp.nstr((sqrt(mpf(P) - 1) / 8 - mpf(1) / 2) * log(1 / eps), 5), N))
        gf, _ = run(prob, LONG, None)
        print('C: full memory:            ', decay(gf, N), ' (q+4 = %d)' % (q + 4))
        if q:
            for ch in ('oldest', 'random'):
                gr, _ = run(prob, LONG, q, choice=ch, seed=1)
                print('   other Ritz vectors, %-6s: %s' % (ch, decay(gr, N)))
        rng = random.Random(5)
        for size in (12, 20):
            pr = dict(prob)
            sc = norm(prob['b'])
            pr['b'] = [t + sc * mpf(10) ** (-size) * mpf(rng.gauss(0, 1)) for t in prob['b']]
            gr, hh = run(pr, LONG, q)
            print('   b perturbed by 1e-%d |b|:   %s, max dim S_t %d' % (size, decay(gr, N), max(h['dimS'] for h in hh)))
        for size in (6, 12, 20):
            pr = dict(prob)
            pr['G'] = [[int(i == j) + mpf(10) ** (-size) * mpf(rng.gauss(0, 1)) for j in range(prob['d'])]
                       for i in range(prob['d'])]
            gr, hh = run(pr, LONG, q, choice='ritz')
            print('   G perturbed by 1e-%-2d:       %s, max dim S_t %d' % (size, decay(gr, N), max(h['dimS'] for h in hh)))
        print('   time: instance %.1f s, all runs %.1f s' % (t1 - t0, time.time() - t1), flush=True)


if __name__ == '__main__':
    part_a()
    part_a_asymptotic()
    if len(sys.argv) > 1 and sys.argv[1] == 'quick':
        part_bc([(0, 1601, 4), (1, 3601, 4)])
    else:
        part_bc([(0, 1601, 4), (0, 1601, 16), (0, 40001, 8), (1, 3601, 5), (1, 3601, 14), (2, 6401, 8),
                 (3, 10001, 9), (5, 19601, 12), (0, 1601, 30)])
