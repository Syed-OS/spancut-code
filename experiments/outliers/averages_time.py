"""Running times for the problems of averages.py with w = 1e4 on 64^2 cells with 64 time steps, one thread, one process at a time.
Competitors: the five settings of results/averages/fine (strong for 32^2 cells) and two dual L-BFGS methods with few stored pairs, whose
iterations are cheap.  The slowest method (FC-GCG) runs once (three times in the first problem).  Runs that are already in OUT.jsonl are not repeated.  As in ../rivals/timing.py every method stops at its own certified
gap of 1e-6, the evaluation of the gap is a part of its time, and the factorization is not.
usage: averages_time.py run OUT.jsonl REPETITIONS   |   averages_time.py table OUT.jsonl"""
import json
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../rivals"), os.path.join(HERE, "../../src"), HERE]
import averages                                                                                 # noqa: E402
import compare                                                                                  # noqa: E402
import timing                                                                                   # noqa: E402
from spancut import rivals as rv, spancut                                                       # noqa: E402

OURS = ["SpanCut prox", "SpanCut prox w5 t10"]
NAMES = OURS + ["L-BFGS dual full one", "Nystroem-APG q20 bt1", "Nystroem-APG q20 bt0.97", "Nystroem-APG q40 bt0.97", "FC-GCG", "L-BFGS dual m30 bb", "L-BFGS dual m10 bb scaled"]


def run(out, rep, N=64, w=1e4):
    done = {(z["problem"], z["mu"], z["method"], z["rep"]) for z in map(json.loads, open(out.name))}
    for nm in averages.TYPES:
        for mu in averages.MUS:
            op, b, _, l, u = averages.problem(nm, mu, w, N); op.Gt(op.G(np.zeros(op.n)))         # factorization before the clock starts
            for r in range(rep):
                for k in NAMES[r % len(NAMES):] + NAMES[:r % len(NAMES)]:
                    if (nm, mu, k, r) in done or (k == "FC-GCG" and r):
                        continue
                    c = timing.Clock(op); t = time.perf_counter()
                    if k in compare.SPAN:
                        q = spancut(c, b, mu, l, u, tols=(1e-6,), **compare.SPAN[k]); g = (q.U - q.L) / q.U
                    else:
                        fun, kw = compare.METHODS[k]; R = timing.Bare(c, b, mu, l, u, 1.0, cap=timing.CAP)
                        try:
                            fun(R, **kw)
                        except rv.Done:
                            pass
                        g = R.gap[-1][1] if R.gap else np.inf
                    t = time.perf_counter() - t
                    json.dump(dict(gap=float("%.3g" % g), problem=nm, mu=mu, N=N, w=w, method=k, rep=r, sec=t, products=len(c.stamp), inside=sum(c.inside)), out); out.write("\n"); out.flush()


def table(f):
    D = [json.loads(z) for z in open(f)]; Q = []
    print("medians: seconds until the own certified gap is 1e-6 (products; share of the time spent in products); w = 1e4, N = 64; a dash: not reached")
    for nm in averages.TYPES:
        for mu in averages.MUS:
            row = {}
            for k in NAMES:
                d = [z for z in D if (z["problem"], z["mu"], z["method"]) == (nm, mu, k)]; s = sorted(z["sec"] for z in d); assert len({z["products"] for z in d}) == 1
                row[k] = (np.median(s) if d[0]["gap"] <= 1e-6 else np.inf, d[0]["products"], np.median([z["inside"] / z["sec"] for z in d]), s[-1] / s[0], len(d))
            print("%s mu %.0e (%d runs)" % (nm, mu, row[OURS[0]][4])); Q.append(row)
            for k in NAMES:
                print("   %-28s %6s s (%d; %.0f %%)" % (k, "-" if np.isinf(row[k][0]) else "%.2f" % row[k][0], row[k][1], 100 * row[k][2]))
    for o in OURS:
        q = np.array([[r[k][0] / r[o][0] for k in NAMES if k not in OURS] for r in Q]); b = q.min(1)
        print("%s: time of the fastest competitor / own time: %s, geometric mean %.2f" % (o, " ".join("%.2f" % v for v in b), np.exp(np.mean(np.log(b)))))
        for i, k in enumerate([k for k in NAMES if k not in OURS]):
            print("      %-26s %s, geometric mean %.2f" % (k, " ".join("%.2f" % v for v in q[:, i]), np.exp(np.mean(np.log(q[:, i])))))
    s = [r[k][3] for r in Q for k in NAMES]; print("largest / smallest time of the repeated runs: median %.2f, largest %.2f" % (np.median(s), max(s)))


if __name__ == "__main__":
    table(sys.argv[2]) if sys.argv[1] == "table" else run(open(sys.argv[2], "a"), int(sys.argv[3]))
