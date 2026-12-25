"""Nine mean values of the final state as equality constraints: augmented Lagrangian method with a fixed weight w.  From one multiplier update to the next only b changes.
Products until the certified gap of each subproblem is 1e-6: every subproblem solved from the beginning / start at the last control /
the computed space passed on as well.   usage: multipliers.py > ../../results/multipliers.txt"""
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../src"), HERE]
from averages import problem                                                                    # noqa: E402
from spancut import spancut                                                                     # noqa: E402

for nm in ("par_cyl", "par_bdry"):
    for mu in (1e-3, 1e-5):
        for w in (1e1, 1e3):
            op, b0, _, l, u = problem(nm, mu, w); C = {}; err = {}
            for mode in ("cold", "start", "space"):
                lam, x, mem, C[mode], err[mode] = np.zeros(9), None, None, [], []
                for i in range(6):
                    b = b0.copy(); b[-9:] -= lam / np.sqrt(w)
                    r = spancut(op, b, mu, l, u, tols=(1e-6,), maxsteps=1000, prox=True, x0=x if mode != "cold" else None, mem=mem if mode == "space" else None)
                    d = (op.G(r.x) - b0)[-9:] / np.sqrt(w); lam = lam + w * d; x, mem = r.x, r.mem       # d: violation of the constraints
                    C[mode].append(r.solves); err[mode].append(np.max(np.abs(d)))
            print("%-9s mu %.0e w %.0e  %s   largest violation %s" % (nm, mu, w, "   ".join("%s %s = %d" % (m, " ".join("%d" % c for c in C[m]), sum(C[m])) for m in C), " ".join("%.1e" % e for e in err["space"])), flush=True)
