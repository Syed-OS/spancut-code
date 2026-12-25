"""Control problems whose outliers are not made by scaling singular values: nine mean values of the state are prescribed by a penalty term,

    1/2 |S u - z|^2 + w/2 sum_j (mean of the state over the subsquare j at the final time - c_j)^2 + mu/2 |u|^2,   l <= u <= upper bound.

The subsquares form a 3 x 3 partition of the unit square.  c_j are the mean values that belong to the constant control l + 3/4 (upper bound - l), so that
the prescribed values can be attained and the optimal value stays bounded for w to infinity.  A product with G or G* is still one solution of the
state or adjoint equation.  Discontinuous target without noise, 32^2 cells, 32 time steps, as in ../rivals/grids.py; the settings are fixed there and
in ../rivals/summary.py (best setting of every family on the 35 problems).
usage: averages.py run TYPE MU W   |   averages.py all TYPE MU W (all settings of ../rivals/compare.py)   |   averages.py fine TYPE MU W [METHOD ...] (64^2 cells, 64 steps)   |   averages.py table   |   averages.py singular"""
import json
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../rivals"), os.path.join(HERE, "../../src")]
import compare                                                                                  # noqa: E402
from spancut import fem                                                                         # noqa: E402

OUT = os.path.join(HERE, "../../results/averages")
TYPES, MUS, WS = ("par_cyl", "par_bdry"), (1e-3, 1e-5), (0., 1., 1e2, 1e4, 1e6)
OURS = ["SpanCut full", "SpanCut prox", "SpanCut w5 t10", "SpanCut prox w5 t10"]
RIVALS = ["L-BFGS-B m=100 unscaled", "L-BFGS-B m30 unscaled", "L-BFGS dual full bb scaled", "L-BFGS dual m30 bb scaled", "NCG dual pr scaled", "SSN-CG eta0.7 path.5 recycle30", "FC-GCG",
          "Nystroem-APG q10 bt0.97", "Nystroem-APG q20 bt0.97", "Nystroem-APG q40 bt0.97", "FISTA-free bt.97 grad"]


class Averages:
    """G = (S, sqrt(w) C S), C = the mean values; the data space has the inner product of the observation in the first and the usual one in the last components"""

    def __init__(s, op, w, k=3):
        s.op, s.rw, s.n, s.m0 = op, np.sqrt(w), op.n, op.m
        X = op.geo["X"] if op.io is None else op.geo["X"][op.io]
        cell = np.minimum((X * k).astype(int), k - 1) @ np.array([1, k])
        D = np.array([(cell == j) * op.mo_diag for j in range(k * k)]); D /= D.sum(1)[:, None]
        s.C = np.zeros((k * k, op.m)); s.C[:, -op.mo:] = D                                       # final time
        s.CM = s.C / op.wM                                                                       # adjoint with respect to the inner product of the observation
        s.m = op.m + k * k; s.wM = np.r_[op.wM, np.ones(k * k)]

    cnt = property(lambda s: s.op.cnt)

    def G(s, x):
        y = s.op.G(x); return np.r_[y, s.rw * (s.C @ y)]

    def Gt(s, y):
        return s.op.Gt(y[:s.m0] + s.rw * (y[s.m0:] @ s.CM))

    def M(s, y):
        return s.wM * y if y.ndim == 1 else s.wM[:, None] * y


def problem(nm, mu, w, N=32):
    op, b, mu, l, u = fem.make_problem(nm, N, N, mu, "rough", solver="lu")
    if w == 0:
        return op, b, mu, l, u
    a = Averages(op, w); c = a.C @ op.G(l + .75 * (u - l))
    return a, np.r_[b, a.rw * c], mu, l, u


def table():
    s = lambda v: "-" if v is None else "%d" % v                                                # noqa: E731
    print("products until the certified gap (in brackets: the true error) is 1e-6; a dash: not reached with 1000 products")
    for nm in TYPES:
        for mu in MUS:
            D = [json.load(open(os.path.join(OUT, "%s_%.0e_w%.0e.json" % (nm, mu, w)))) for w in WS]
            print("%s mu %.0e   F* %s   active %s" % (nm, mu, " ".join("%.4e" % d["Fstar"] for d in D), " ".join("%.2f" % (d["at_lower"] + d["at_upper"]) for d in D)))
            for k in OURS + RIVALS:
                print("   %-32s" % k, "  ".join("%12s" % ("%s (%s)" % (s(d["methods"][k]["gap"][2]), s(d["methods"][k]["true"][2]))) for d in D))


def singular():
    from scipy.sparse.linalg import LinearOperator, eigsh
    for nm in TYPES:
        for w in (0., 1., 1e4):
            op = problem(nm, 1e-3, w)[0]; A = LinearOperator((op.n, op.n), matvec=lambda x: op.Gt(op.G(x.ravel())), dtype=float)
            print("%-9s w %g  thirteen largest singular values: %s" % (nm, w, " ".join("%.4g" % s for s in np.sqrt(eigsh(A, k=13, tol=1e-8, return_eigenvectors=False)[::-1]))))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    elif sys.argv[1] == "singular":
        singular()
    else:
        nm, mu, w, every, N = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[1] == "all", 64 if sys.argv[1] == "fine" else 32
        if sys.argv[1] in ("all", "fine"):
            OUT = os.path.join(OUT, sys.argv[1])
        os.makedirs(OUT, exist_ok=True)
        compare.problem = lambda i: ("%s %.0e w%.0e" % (nm, mu, w), problem(nm, mu, w, N))
        compare.main(OUT, 0, () if every else sys.argv[5:] or OURS + RIVALS)
