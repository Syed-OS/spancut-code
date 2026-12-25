"""How good is the free certificate of the Newton iterate?  lower bound -Phi(p) (no PDE solve), upper bound F(clip(-p/mu)) (one PDE solve).
usage: newton_certificate.py N"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
from spancut import core, fem, newton as nw  # noqa: E402
N = int(sys.argv[1])
for mu in (1e-3, 1e-5):
    P = [fem.make_problem('par_cyl', N >> j, N >> j, mu, 'smooth', solver='lu') for j in (2, 1, 0)]
    op, b, mu, l, u = P[-1]
    c = op.cfg['box']
    Fs = core.spancut(op, b, mu, l, u, tols=(1e-9,)).L
    K = nw.KKT(op)
    p, rec, st = nw.nested_newton([(o, bb, m, *c) for o, bb, m, _, _ in P], mus=[10 * mu], inner='dilu', eta=.3, ctol=1e-3, cit=20, ls='exact', maxit=25, tol=1e-8)
    print('mu=%.0e  N=%d   true relative gap | certified relative gap' % (mu, N))
    for r in rec:
        if r['level'] == 99:
            x = (K.control(r['p'], mu, *c)[1] * op.sx1).ravel()
            d = op.G(x) - b
            F = .5 * d @ op.M(d) + .5 * mu * x @ x
            print('   %.1e | %.1e' % ((F - Fs) / Fs, (F - r['dual']) / F))
