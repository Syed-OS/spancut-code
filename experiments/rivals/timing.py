"""Running times of the matrix-free methods, one thread: where does the time go, and does the smaller number of products pay?
Problems and settings of grids.py (discontinuous target).  Every method stops at its own certified gap of 1e-6; the evaluation of the gap is part of
its time, the true error is not computed.  In three dimensions the systems are solved by conjugate gradients with incomplete Cholesky factors
(relative residual 1e-10).
usage: timing.py run OUT.jsonl N REPETITIONS [TYPE MU [NUMBER OF THE FIRST REPETITION]]   |   timing.py table OUT.jsonl"""
import json
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
import compare                                                                                  # noqa: E402
import grids                                                                                    # noqa: E402
from spancut import fem, spancut, rivals as rv                                                  # noqa: E402

# competitors: the four quasi-Newton settings that need the fewest products, and the fixed settings of three methods with inexpensive iterations, which can be faster although they need more products
OURS = ["SpanCut prox", "SpanCut prox w5 t10"]
NAMES = OURS + ["L-BFGS-B m=100 unscaled", "L-BFGS-B m30 unscaled", "L-BFGS dual full bb scaled", "L-BFGS dual m30 bb scaled", "L-BFGS dual m10 bb scaled", "NCG dual pr scaled", "FISTA-free bt.97 grad"]
CAP = 1000


class Clock:
    """operator that records the time after every product and the time spent in products"""
    def __init__(self, op):
        self.op = op; self.t0 = time.perf_counter(); self.stamp, self.inside = [], []

    def __getattr__(self, k):
        return getattr(self.op, k)

    def _run(self, f, v):
        a = time.perf_counter(); z = f(v); e = time.perf_counter()
        self.stamp.append(e - self.t0); self.inside.append(e - a)
        return z

    def G(self, x): return self._run(self.op.G, x)
    def Gt(self, y): return self._run(self.op.Gt, y)


class Bare(rv.Run):
    """the harness of the comparison without the free evaluation of the true error; stops at the certified gap"""
    def point(self, x):
        pass

    def _halt(self):
        if self.gap and self.gap[-1][1] <= self.tol:
            raise rv.Done


def run(out, N, rep, types=grids.TYPES, mus=grids.MUS, first=0):
    for nm in types:
        for mu in mus:
            op, b, mu, l, u = fem.make_problem(nm, N, N, mu, "rough", solver="icc" if "3d" in nm else "lu"); op.Gt(op.G(np.zeros(op.n)))     # factorization before the clock starts
            for r in range(first, first + rep):
                for k in NAMES[r % len(NAMES):] + NAMES[:r % len(NAMES)]:
                    c = Clock(op); t = time.perf_counter()
                    if k in compare.SPAN:
                        q = spancut(c, b, mu, l, u, tols=(1e-6,), **compare.SPAN[k]); g = (q.U - q.L) / q.U
                    else:
                        fun, kw = compare.METHODS[k]; R = Bare(c, b, mu, l, u, 1.0, cap=CAP)
                        try:
                            fun(R, **kw)
                        except rv.Done:
                            pass
                        g = R.gap[-1][1] if R.gap else np.inf
                    t = time.perf_counter() - t
                    json.dump(dict(gap=float("%.3g" % g), problem=nm, mu=mu, N=N, method=k, rep=r, sec=t, products=len(c.stamp), inside=sum(c.inside), stamp=[float("%.4g" % s) for s in c.stamp]), out); out.write("\n"); out.flush()


def table(f):
    D = [json.loads(z) for z in open(f)]; quot = {}
    print("medians: seconds until the own certified gap is 1e-6 (products; share of the time spent in products); a dash: not reached with %d products" % CAP)
    for N in sorted({d["N"] for d in D}):
        for nm in grids.TYPES + ("ell3d_smoothcoef", "par3d_cyl_unit", "par3d_cyl"):
            for mu in grids.MUS:
                row = {}
                for k in NAMES:
                    d = [z for z in D if (z["problem"], z["mu"], z["N"], z["method"]) == (nm, mu, N, k)]
                    if d:
                        assert len({z["products"] for z in d}) == 1
                        s = sorted(z["sec"] for z in d); ok = d[0]["gap"] <= 1e-6
                        row[k] = (np.median(s) if ok else np.inf, d[0]["products"], np.median([z["inside"] / z["sec"] for z in d]), s[-1] / s[0], len(d))
                if len(row) == len(NAMES):
                    print("%-16s mu %.0e N %3d (%d runs)  " % (nm, mu, N, row[OURS[0]][4]), "  ".join("%s %s (%d; %.0f %%)" % (k.replace("SpanCut ", "").replace(" unscaled", "").replace(" scaled", ""),
                          "-" if np.isinf(row[k][0]) else "%.2f" % row[k][0], row[k][1], 100 * row[k][2]) for k in NAMES))
                    quot.setdefault("%d%s" % (N, "" if nm in grids.TYPES else ", three dimensions"), []).append(row)
    for g, rows in quot.items():
        for o in OURS:
            q = np.array([[r[k][0] / r[o][0] for k in NAMES if k not in OURS] for r in rows]); b = q.min(1); names = [k for k in NAMES if k not in OURS]
            print("N %s, %d problems, %s: time of the fastest competitor / own time: geometric mean %.2f, range %.2f-%.2f, own method slower in %d; fastest: %s" % (g, len(rows), o, np.exp(np.mean(np.log(b))), b.min(), b.max(), (b < 1).sum(), ", ".join(names[i] for i in q.argmin(1))))
            print("      one competitor for all: ", "; ".join("%s %.2f%s" % (k, np.exp(np.mean(np.log(q[np.isfinite(q[:, i]), i]))), "" if np.isfinite(q[:, i]).all() else " (%d not solved)" % np.isinf(q[:, i]).sum()) for i, k in enumerate(names)))
            print("      share of products in the own time %.0f-%.0f %%" % (100 * min(r[o][2] for r in rows), 100 * max(r[o][2] for r in rows)))
        s = [r[k][3] for r in rows for k in NAMES]
        print("      largest / smallest time of the repeated runs: median %.2f, 90 %% below %.2f, largest %.2f" % (np.median(s), np.quantile(s, .9), max(s)))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2])
    else:
        run(open(sys.argv[2], "a"), int(sys.argv[3]), int(sys.argv[4]), *([(sys.argv[5],), (float(sys.argv[6]),)] if len(sys.argv) > 5 else []), first=int(sys.argv[7]) if len(sys.argv) > 7 else 0)
