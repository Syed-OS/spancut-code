"""Share of the components of x(y_t) that are at their bounds during the iteration (full memory, certified gap 1e-6), for problems with few and with many active bounds at the solution.
usage: clipped.py > results/rivals/clipped.txt"""

import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
from spancut import spancut
from compare import problem

for i in (29, 30, 13, 14, 6):
    name, (op, b, mu, l, u) = problem(i)
    G = op.G
    rec = []

    def g(x):
        rec.append(float(np.mean((x <= l) | (x >= u))))
        return G(x)

    op.G = g
    r = spancut(op, b, mu, l, u, tols=(1e-6,))
    print(name, "share of x(y_t) at the bounds, t=1,2,3,5,10,20,40,last", [round(rec[min(j, len(rec) - 1)], 2) for j in (0, 1, 2, 4, 9, 19, 39, 10**6)])
