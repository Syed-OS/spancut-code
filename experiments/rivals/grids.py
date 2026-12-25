"""Number of products under grid refinement: the methods of the paper and the competitors that are best in compare.py, settings fixed there.
Discontinuous target without noise, so that the problems on the different grids discretize the same continuous problem; and smooth target with 1 % white
noise, which has no limit if the grid is refined.
usage: grids.py run I [METHOD ...]   (I = index into PROBLEMS)   |   grids.py table"""
import glob
import json
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
import compare                                                                                  # noqa: E402
from spancut import fem                                                                         # noqa: E402

OUT = os.path.join(HERE, "../../results/rivals/grids")
TYPES, GRIDS, MUS = ("par_cyl", "par_term", "par_partial", "par_bdry"), (16, 32, 64, 128), (1e-3, 1e-5)
PROBLEMS = [(t, mu, N, "rough") for N in GRIDS for t in TYPES for mu in MUS] + [(t, mu, N, "smooth") for N in GRIDS for t in TYPES for mu in MUS]
OURS = ["SpanCut full", "SpanCut prox", "SpanCut prox w5 t10"]
RIVALS = ["L-BFGS-B m=100 unscaled", "L-BFGS-B m30 unscaled", "L-BFGS dual full bb scaled", "L-BFGS dual m30 bb scaled", "FC-GCG", "Nystroem-APG q20 bt0.97"]


def problem(i):
    t, mu, N, k = PROBLEMS[i]
    return "%s %s %.0e N%d" % (t, k, mu, N), fem.make_problem(t, N, N, mu, k, noise=0.01 if k == "smooth" else 0.0, solver="lu")


def table():
    D = {d["problem"]: d for d in (json.load(open(f)) for f in glob.glob(os.path.join(OUT, "*.json")))}
    s = lambda v: "/".join("-" if x is None else "%d" % x for x in v)                           # noqa: E731
    print("products until the certified gap (in brackets the true error) is 1e-2/1e-4/1e-6; best competitor = minimum over %s, for every tolerance" % ", ".join(RIVALS))
    for w in ("rough", "smooth"):
        for t in TYPES:
            for mu in MUS:
                for N in GRIDS:
                    d = D.get("%s %s %.0e N%d" % (t, w, mu, N))
                    if not d or not all(k in d["methods"] for k in OURS + RIVALS):
                        continue
                    best = [[min((d["methods"][k][m][j] or np.inf for k in RIVALS)) for j in range(3)] for m in ("gap", "true")]
                    best = [[None if np.isinf(x) else x for x in v] for v in best]
                    print("%-12s %-6s mu %.0e N %3d n %8d  F* %.0e %.0e " % (t, w, mu, N, d["n"], d["cert"], d["check"]), "  ".join("%s %s (%s)" % (k[8:], s(d["methods"][k]["gap"]), s(d["methods"][k]["true"])) for k in OURS), "  best competitor %s (%s)" % (s(best[0]), s(best[1])))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    else:
        os.makedirs(OUT, exist_ok=True); compare.problem = problem
        compare.main(OUT, int(sys.argv[2]), sys.argv[3:] or OURS + RIVALS)
