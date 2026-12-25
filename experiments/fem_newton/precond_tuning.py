"""PCG iterations on S at the optimal active set for variants of the matching shift: scaling alpha and smoothing of the indicator."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem, newton as nw  # noqa: E402

N = nt = 32
for tk in ('smooth', 'rough'):
    for mu in (1e-3, 1e-5):
        op, b, mu, l, u = fem.make_problem('par_cyl', N, nt, mu, tk, solver='lu')
        R = core.spancut(op, b, mu, l, u, tols=(1e-8,))
        x = np.clip(-op.Gt(R.y) / mu, l, u)
        K = nw.KKT(op)
        chi = ((x > l) & (x < u)).reshape(op.nt, -1) * 1.0
        A = abs(op.A.tocsr()); A.data[A.data < 1e-12] = 0; A.eliminate_zeros(); A.data[:] = 1
        import scipy.sparse as sp
        Q = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        S = lambda v: K.A(K.Winv(K.At(v))) + K.C(v, chi, mu)
        rhs = np.random.default_rng(0).standard_normal(K.nn)

        def smooth(s, j):
            for _ in range(j):
                s = (Q @ s.T).T
                s = np.vstack([s[:1] * .75 + s[1:2] * .25, .25 * s[:-2] + .5 * s[1:-1] + .25 * s[2:], s[-1:] * .75 + s[-2:-1] * .25])
            return s
        for inner, nu in (('chol', 1), ('dilu', 1)):
            for lab, al, js in (('alpha .25', .25, 0), ('alpha .5', .5, 0), ('alpha .7', .7, 0), ('alpha 1', 1, 0), ('alpha 1.5', 1.5, 0), ('smooth1 a1', 1, 1), ('smooth2 a1', 1, 2), ('smooth4 a1', 1, 4), ('smooth1 a.5', .5, 1), ('smooth4 a.5', .5, 4)):
                B = nw.Blocks(op, inner, nu)
                B.setup(al * np.sqrt(op.tau / mu * op.D * op.geo['ml'] * op.tau) * smooth(chi, js))
                pc = lambda r: B.sweep(B.sweep(r.reshape(op.nt, op.N), False) * K.wd, True).reshape(-1)
                r = rhs.copy(); z = pc(r); p = z.copy(); rz = r0 = r @ z
                its = {}
                for j in range(1, 100):
                    Sp = S(p); a = rz / (p @ Sp); r -= a * Sp; z = pc(r); rn = r @ z
                    for t in (1e-1, 1e-2, 1e-4, 1e-6):
                        if rn <= t * t * r0 and t not in its:
                            its[t] = j
                    p = z + rn / rz * p; rz = rn
                    if len(its) == 4:
                        break
                print(tk, 'mu=%.0e' % mu, inner, '%-12s' % lab, 'PCG its to 1e-1,1e-2,1e-4,1e-6:', list(its.values()), flush=True)
