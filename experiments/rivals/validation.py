"""Validation of the rule for the proximal steps on problems that were used neither for the choice of the rule nor for the
comparison in compare.py: eight other types of problems, two values of mu, both targets.  The settings of all methods are fixed:
for the competitors the best ones for the 35 problems of compare.py (for each family the setting in summary.json, and the
settings that are best for one of the six measures there).
usage: validation.py run I [METHOD ...]   (problem I = 0..31)   |   validation.py table"""
import glob
import json
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
import compare                                                                                  # noqa: E402
from spancut import fem                                                                         # noqa: E402

OUT = os.path.join(HERE, "../../results/rivals/validation")
TYPES = {"ell2d_smoothcoef": 64, "ell2d_jump": 64, "ell2d_partial": 64, "ell3d": 16, "par_cyl_unit": 32, "par_term_var": 32, "par_adv": 32, "par_bdry_term": 32}
PROBLEMS = [(t, mu, k) for t in TYPES for mu in (1e-3, 1e-5) for k in ("smooth", "rough")]
OURS = ["SpanCut full", "SpanCut prox", "SpanCut prox w5 t10", "SpanCut w5 t10"]
RIVALS = ["L-BFGS-B m=100 unscaled", "L-BFGS-B m=100", "L-BFGS-B m30 unscaled", "L-BFGS-B m10 unscaled", "L-BFGS dual full bb scaled", "L-BFGS dual full one", "L-BFGS dual m30 bb scaled",
          "L-BFGS dual m10 bb scaled", "L-BFGS dual m10 one", "FC-GCG", "Lanczos-APG q10 bt0.97", "Nystroem-APG q20 bt0.97", "MPRGP cg power0", "FISTA-free bt.97 grad", "SSN-CG eta0.7 path.5 recycle30"] + ["NCG dual %s%s" % (h, s) for h in ("pr", "fr", "hybrid") for s in ("", " scaled")]


def problem(i):
    t, mu, k = PROBLEMS[i]
    return "%s %s %.0e" % (t, k, mu), fem.make_problem(t, TYPES[t], TYPES[t], mu, k, noise=0.01 if k == "smooth" else 0.0, solver="lu")


def table():
    D = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, "*.json")))]
    D = [d for d in D if all(k in d["methods"] for k in OURS + RIVALS)]                          # finished problems
    val = {(w, k): np.array([[x or 2000 for x in d["methods"][k][w]] for d in D], float) for w in ("true", "gap") for k in OURS + RIVALS}
    gm = lambda a: np.exp(np.mean(np.log(a), 0))                                                # noqa: E731
    print("%d problems; products relative to `SpanCut prox`, geometric means for the true errors and the certified gaps 1e-2, 1e-4, 1e-6; problems on which the method needs fewer products; problems without the certified gap 1e-6 after 1000 products" % len(D))
    for k in OURS + RIVALS:
        a, b = (val[w, k] / val[w, "SpanCut prox"] for w in ("true", "gap"))
        print("%-30s" % k, *("%5.2f" % x for x in np.r_[gm(a), gm(b)]), "  fewer", *(int((q < 1).sum()) for q in np.c_[a, b].T), "  failures", int((val["gap", k][:, 2] >= 2000).sum()))
    a, b = (np.min([val[w, k] for k in RIVALS], 0) / val[w, "SpanCut prox"] for w in ("true", "gap"))
    print("%-30s" % "best of these competitors", *("%5.2f" % x for x in np.r_[gm(a), gm(b)]), "  fewer", *(int((q < 1).sum()) for q in np.c_[a, b].T))
    for i, d in enumerate(D):
        print("%-28s F* certified to %.0e, second method %.0e; at bounds %.2f;" % (d["problem"], d["cert"], d["check"], d["at_lower"] + d["at_upper"]),
              "gap: full %s, prox %s, best competitor %s" % tuple("/".join("%d" % x for x in v) for v in (val["gap", "SpanCut full"][i], val["gap", "SpanCut prox"][i], np.min([val["gap", k][i] for k in RIVALS], 0))))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    else:
        os.makedirs(OUT, exist_ok=True); compare.problem = problem
        compare.main(OUT, int(sys.argv[2]), sys.argv[3:] or OURS + RIVALS)
