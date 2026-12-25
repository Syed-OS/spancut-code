"""Spread of the quotients behind the averages: products of the best fixed setting divided by those of the version with proximal steps, for each problem.
A setting that does not reach the tolerance enters with 2000 products.   usage: spread.py > ../../results/rivals/spread.txt"""
import glob
import json
import math
import os
import statistics as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/rivals")
load = lambda p: [json.load(open(f)) for f in sorted(glob.glob(os.path.join(R, p)))]              # noqa: E731
for name, D in (("35 problems", [d for d in load("*_*e-*.json") if "Fstar" in d and "methods" in d]), ("32 problems of the validation", [d for d in load("validation/*.json") if "methods" in d])):
    rivals = [k for k in set.intersection(*[set(d["methods"]) for d in D]) if "SpanCut" not in k]
    for w in ("true", "gap"):
        for i in range(3):
            q = lambda k: sorted((d["methods"][k][w][i] or 2000) / d["methods"]["SpanCut prox"][w][i] for d in D)      # noqa: E731
            gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))                                 # noqa: E731
            b = min(rivals, key=lambda k: gm(q(k))); v = q(b)
            print("%-30s %-4s 1e-%d  %-28s mean %.2f  smallest %.2f  quartiles %.2f %.2f %.2f  largest %.2f  below 1: %d of %d" % (
                name, w, 2 * i + 2, b, gm(v), v[0], v[len(v) // 4], st.median(v), v[3 * len(v) // 4], v[-1], sum(x < 1 for x in v), len(v)))
