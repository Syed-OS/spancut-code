"""Corollary `extra`: in every second iteration the space is enlarged by a random vector (independent of the problem) in place of the residual.  The guarantee
allows twice the number of iterations.  Test problem with ten outliers of outliers.py (three instances) and eight control problems of ../rivals/compare.py.
usage: random_directions.py > ../../results/random_directions.txt"""
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../rivals"), os.path.join(HERE, "../../src"), HERE]
import compare                                                                                  # noqa: E402
from outliers import Op, problem                                                                # noqa: E402
from spancut import spancut                                                                     # noqa: E402


def steps(op, b, mu, l, u, tols, seed, **kw):                                                    # noqa: E741
    g = np.random.default_rng(seed)
    r = [spancut(op, b, mu, l, u, tols=tols, maxsteps=2000, direction=d, **kw) for d in (None, lambda v, x: g.standard_normal(op.m))]
    return [[m[1] // 2 for m in a.marks] for a in r]


print("iterations until the certified gap is below the tolerance: residuals only / a random vector in every second iteration (quotient)")
Q = []
for e in range(5):
    R = [steps(Op(A), b, mu, l, u, (1e-2, 1e-4, 1e-8), 100 + s, inner=1e-3) for s in range(3) for A, b, mu, l, u, _ in [problem(s, 10, 10. ** e)]]
    a, c = np.median([r[0] for r in R], 0), np.median([r[1] for r in R], 0); Q += [r[1][i] / r[0][i] for r in R for i in range(3)]
    print("ten outliers of size 1e%d, gaps 1e-2, 1e-4, 1e-8:  %s" % (e, "  ".join("%d / %d (%.2f)" % (x, y, y / x) for x, y in zip(a, c))), flush=True)
print("largest quotient in the 15 instances: %.2f" % max(Q)); Q = []
for i in range(35):
    name, (op, b, mu, l, u) = compare.problem(i)
    if "smooth" not in name or not name.split()[-1] in ("1e-03", "1e-05", "1e-3", "1e-5"):
        continue
    a, c = steps(op, b, mu, l, u, (1e-2, 1e-4, 1e-6), i); Q += [y / x for x, y in zip(a, c)]
    print("%-26s gaps 1e-2, 1e-4, 1e-6:  %s" % (name, "  ".join("%d / %d (%.2f)" % (x, y, y / x) for x, y in zip(a, c))), flush=True)
print("largest quotient in the control problems: %.2f" % max(Q))
