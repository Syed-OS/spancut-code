"""Extremal function of Theorem `sharp` (k=0; the function of Lemma `interp` for the data in the proof): errors of w_t of Theorem `prox` for
varkappa = c sqrt(P), c = 0, 1/4, 1/2.  c = 0 must reproduce the factor r = 1 - s^2 per step.

f(x) = |x|^2/2 + h(x), h = Moreau envelope of phi(xi) = max_i c_i + <e_i, xi - xi_i>, that is h(x) = max over the simplex of
sum al_i (b_i + <e_i, x>) - |E^T al|^2/(2L), L = P - 1.  So every step is a quadratic program over the simplex (active set method).
usage: check_prox_extremal.py [P N T]    data for N + 1 steps, T <= N steps of the method (default: 100 60 12, the numbers in the paper); writes results/smooth/extremal_P<P>.json"""
import json
import os
import sys
import numpy as np

P, N, T = [f(v) for f, v in zip((float, int, int), sys.argv[1:] or (100, 60, 12))]
L = P - 1
s = [z.real for z in np.roots([P * P, 2 * P, 0, -2 * P, 1 - 2 * P]) if abs(z.imag) < 1e-9 and 0 < z.real < 1][0]            # equation `quartic`
r, a, h = 1 - s * s, (P * s * s - 1) / (1 + s), (1 - s) / (2 * s)
zeta = a + 1
F0 = P / L * (P * zeta - (h * a * a + zeta ** 2 / s ** 2 + P) / 2)
n = N + 2
z = zeta * r ** (np.arange(n) / 2)
z[-1] /= s
x = np.array([[a * (1 - s) ** (t - j) * r ** (j / 2) if j < t else z[j] for j in range(n)] for t in range(N + 1)] + [np.zeros(n)])
g = np.diag(P * r ** (np.arange(n) / 2))
g[-1] = 0
F = np.append(F0 * r ** np.arange(N + 1.), 0)
e = g - x
b = F - (x ** 2).sum(1) / 2 - (e * x).sum(1) + (e ** 2).sum(1) / (2 * L)


def simplex_qp(Q, q):
    """max q'al - al'Q al/2 over the simplex"""
    A, al = [int(np.argmax(q - np.diag(Q) / 2))], np.zeros(len(q))
    al[A] = 1
    for _ in range(2000):
        while True:
            m = len(A)
            new = np.linalg.lstsq(np.block([[Q[np.ix_(A, A)], np.ones((m, 1))], [np.ones((1, m)), np.zeros((1, 1))]]), np.append(q[A], 1), rcond=None)[0][:-1]
            old = al[A]
            al[:] = 0
            if new.min() >= -1e-13:
                al[A] = np.maximum(new, 0)
                break
            bad = new < 0
            old = old + np.min(old[bad] / (old[bad] - new[bad])) * (new - old)
            old[old < 1e-15] = 0
            al[A] = old
            A = [i for i, v in zip(A, old) if v > 0]
        gr = q - Q @ al
        i = int(np.argmax(gr))
        if gr[i] <= gr[A].mean() + 1e-11 * (1 + abs(gr[i])) or i in A:
            return al
        A.append(i)
    raise RuntimeError('active set method')


def f(y):
    al = simplex_qp(e @ e.T / L, b + e @ y)
    d = al @ e
    return al @ (b + e @ y) - d @ d / (2 * L) + y @ y / 2, y + d


for t in range(N + 1):
    v, d = f(x[t])
    assert abs(v / F[t] - 1) < 1e-9 and np.abs(d - g[t]).max() < 1e-9 * P, 'interpolation'
out = {}
for c in (0., .25, .5):
    vk, w, V = c * P ** .5, x[0], np.zeros((n, 0))
    val, d = f(w)
    err = [val]
    for t in range(T):
        for _ in range(2):
            d = d - V @ (V.T @ d)
        V = np.column_stack([V, d / np.linalg.norm(d)])
        k0, eV = -(V.T @ x[0] + vk * V.T @ (x[0] - w)), e @ V                       # minimizer over x_0 + span V: (1 + vk) k = k0 - eV' al
        al = simplex_qp(e @ e.T / L + eV @ eV.T / (1 + vk), b + e @ x[0] + eV @ k0 / (1 + vk))
        w = x[0] + V @ ((k0 - eV.T @ al) / (1 + vk))
        val, d = f(w)
        err.append(val)
    out[c] = (np.array(err) / err[0]).tolist()
    print('P=%g N=%d varkappa=%.2f sqrt(P): f(w_t)/f(0) at t=%d: %.4f   (r^t = %.4f)' % (P, N, c, T, out[c][-1], r ** T))
assert np.abs(np.array(out[0.]) / r ** np.arange(T + 1) - 1).max() < 1e-6, 'c = 0 must give r^t'
json.dump(dict(P=P, N=N, r=r, errors=out), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../results/smooth/extremal_P%g.json' % P), 'w'))
