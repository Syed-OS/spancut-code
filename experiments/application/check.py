"""Check of the certified quantities on a small grid: in every step of every variant the exact residual norm (from core.spancut, relative gap
1e-12) has to lie in the enclosure and the exact value between the bounds.  usage: check.py [N]"""
import sys
import numpy as np
from ident import MUS, Multilevel, Test, certify, core, data, hierarchy
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
steps = bad = 0
widest = 0.
for name in ('par_partial', 'par_cyl', 'par_term_var'):
    ops, tr = hierarchy(name, N, 2)
    op = ops[-1]
    l, u = (v * op.sx for v in op.cfg['box'])
    for variant in ('plain', 'keep4', 'keep4,ml.5', 'ml.1', 'ml.1,alt', 'keep4,ml.5,alt'):
        ml = Multilevel(ops, tr, float(variant.split('ml')[1].split(',')[0])) if 'ml' in variant else None
        mem = core.Memory(op)
        for i in range(3):
            b, delta, _ = data(op, i, .05, op.cfg['box'][1])
            p = None
            for mu in MUS[::3]:
                r = core.spancut(op, b, mu, l, u, tols=(1e-12,))
                rh = op.G(r.x) - b
                ref, F = np.sqrt(rh @ op.M(rh)), .5 * rh @ op.M(rh) + .5 * mu * r.x @ r.x
                te = Test(1.02 * delta)
                w = certify(op, b, mu, l, u, mem, te, 1e-8, start=(p['x'], p['r']) if p else None, c0=p['c'] if p else None, early=False, ml=ml, L_=1, alt='alt' in variant,
                            kmax=8 if 'keep' in variant else 0, keep=4)
                p = w
                eps = 2e-6 * ref                                      # accuracy of the comparison value: sqrt(2 * 1e-12 F)
                for rel, lo, hi in w['hist']:
                    steps += 1
                    bad += not lo - eps <= ref <= hi + eps
                bad += not w['L'] - 1e-11 * F <= F <= w['U'] + 1e-11 * F
                bad += te.dec is not None and (te.dec == 'accept') != (ref <= te.T)
                widest = max(widest, (w['hist'][-1][2] - w['hist'][-1][1]) / ref)
                if w['rel'] > 1e-8:
                    print('  %s, %s, mu %.0e, data %d: relative gap 1e-8 not reached in %d steps (%.1e)' % (name, variant, mu, i, w['steps'], w['rel']))
print('%d steps, %d violations; widest final enclosure %.1e (relative)' % (steps, bad, widest))
