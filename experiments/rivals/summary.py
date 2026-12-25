"""Collect results/rivals/<problem>.json: tuning, table.md, summary.json and the performance profile profile.pdf.
One setting per family is chosen for all problems (smallest geometric mean of the products to 1e-4 and 1e-6 true error, a
failure counts as twice the cap); `best` columns take the best setting of the family for every single problem."""
import glob
import json
import os
import sys
import numpy as np

TOLS, CAP = ("1e-2", "1e-4", "1e-6"), 1000
FAM = [("SpanCut full",) * 2, ("SpanCut w10",) * 2, ("SpanCut w5 t10",) * 2, ("SpanCut w1 t10",) * 2, ("SpanCut prox",) * 2, ("SpanCut prox w5 t10",) * 2, ("SpanCut prox w2 t10",) * 2, ("SpanCut prox w1 t10",) * 2, ("L-BFGS dual, mem 10", "L-BFGS dual m10"),
       ("L-BFGS dual, mem 30", "L-BFGS dual m30"), ("L-BFGS-B, mem 10", "L-BFGS-B m10"), ("L-BFGS-B, mem 30", "L-BFGS-B m30"), ("FC-GCG", "FC-GCG"),
       ("L-BFGS dual, full memory", "L-BFGS dual full"), ("L-BFGS-B, mem 100", "L-BFGS-B m=100"),
       ("FISTA strongly convex", "FISTA-SC"), ("FISTA parameter free", "FISTA-free"), ("Nystroem-APG", "Nystroem-APG"), ("Lanczos-APG", "Lanczos-APG"),
       ("NCG dual", "NCG dual"), ("SSN-CG", "SSN-CG"), ("MPRGP", "MPRGP"), ("PDAS-CG", "PDAS-CG")]


def order(D):
    k = ["elliptic", "terminal", "cylinder", "par_cyl", "par_term", "par_partial", "par_bdry"]
    p = D["problem"].split()
    return next(i for i, a in reversed(list(enumerate(k))) if p[0] == a), p[1] == "rough", -D["mu"]


def main(out):
    P = sorted((json.load(open(f)) for f in glob.glob(os.path.join(out, "*_*e-*.json"))), key=order)
    names = [k for k in P[0]["methods"] if all(k in D["methods"] for D in P)]
    A = {w: {k: np.array([[v or 2 * CAP for v in D["methods"][k][w]] for D in P], float) for k in names} for w in ("true", "gap")}
    gm = lambda a: float(np.exp(np.mean(np.log(a))))
    pick, tune = {}, {}
    for f, pre in FAM:
        c = [k for k in names if k == pre or (k.startswith(pre) and not pre.startswith("SpanCut"))]
        tune[f] = {k: [round(gm(A["true"][k][:, j]), 1) for j in range(3)] + [int((A["true"][k][:, 2] >= 2 * CAP).sum())] for k in c}
        pick[f] = min(c, key=lambda k: gm(A["true"][k][:, 1:]))
        A["true"]["best " + f] = np.min([A["true"][k] for k in c], 0); A["gap"]["best " + f] = np.min([A["gap"][k] for k in c], 0)
    fams = [f for f, _ in FAM]; T = []
    q20 = "Nystroem-APG q20"
    cols = fams + (["Nystroem-APG q=20"] if pick["Nystroem-APG"] != q20 else [])
    pick["Nystroem-APG q=20"] = q20
    ref = {w: A[w]["SpanCut full"] for w in A}; allbest = np.min([A["true"][k] for k in names], 0); ours = [f for f in fams if f.startswith("SpanCut")]
    rivals = [k for k in names if not k.startswith("SpanCut")]; bestr = np.min([A["true"][k] for k in rivals], 0)
    T.append("# SpanCut against matrix-free rivals\n\nProducts with G or G* (PDE solves).  %d problems, cap %d products.  Ratios are geometric means over the problems, relative to SpanCut with full memory; a failure enters with %d products.\n" % (len(P), CAP, 2 * CAP))
    T.append("## Summary: true relative error (F(x)-F*)/F*\n\n| method | setting (one for all problems) | ratio 1e-2 | ratio 1e-4 | ratio 1e-6 | failures 1e-2/1e-4/1e-6 | ratio 1e-6, best setting per problem | certificate: ratio 1e-6 | certificate: failures 1e-6 |\n|---|---|---|---|---|---|---|---|---|")
    S = {}
    for f in cols:
        a, g, k = A["true"][pick[f]], A["gap"][pick[f]], pick[f]
        o = A["true"].get("best " + f, a)
        S[f] = dict(setting=k, ratio=[gm(a[:, j] / ref["true"][:, j]) for j in range(3)], fail=[int((a[:, j] >= 2 * CAP).sum()) for j in range(3)], oracle=[gm(o[:, j] / ref["true"][:, j]) for j in range(3)],
                    gapratio=[gm(g[:, j] / ref["gap"][:, j]) for j in range(3)], gapfail=[int((g[:, j] >= 2 * CAP).sum()) for j in range(3)],
                    faster=[int((a[:, j] < ref["true"][:, j]).sum()) for j in range(3)], equal=[int((a[:, j] == ref["true"][:, j]).sum()) for j in range(3)])
        s = S[f]
        T.append("| %s | %s | %.2f | %.2f | %.2f | %d/%d/%d | %.2f | %.2f | %d |" % (f, k, *s["ratio"], *s["fail"], s["oracle"][2], s["gapratio"][2], s["gapfail"][2]))
    T.append("\nProblems (of %d) on which the method (setting of the table above) needs fewer products than SpanCut full / than SpanCut w5 t10:\n\n| method | 1e-2 | 1e-4 | 1e-6 |\n|---|---|---|---|" % len(P))
    lim = A["true"]["SpanCut w5 t10"]
    for f in cols:
        a = A["true"][pick[f]]
        T.append("| %s | %s |" % (f, " | ".join("%d / %d" % ((a[:, j] < ref["true"][:, j]).sum(), (a[:, j] < lim[:, j]).sum()) for j in range(3))))
    for w, title in (("true", "Products to true relative error 1e-2 / 1e-4 / 1e-6"), ("gap", "Products to certified relative gap 1e-2 / 1e-4 / 1e-6 (rivals: gap from bounds they get without extra products)")):
        T.append("\n## %s\n\n| problem | %s |%s" % (title, " | ".join(cols), "\n|" + "---|" * (len(cols) + 1)))
        for i, D in enumerate(P):
            T.append("| %s | %s |" % (D["problem"], " | ".join(" / ".join("-" if v >= 2 * CAP else "%d" % v for v in A[w][pick[f]][i]) for f in cols)))
    T.append("\n## Best single rival setting per problem against SpanCut (true error)\n\n| problem | SpanCut full | SpanCut w5 t10 | best rival 1e-4 | best rival 1e-6 |\n|---|---|---|---|---|")
    for i, D in enumerate(P):
        b = [min(rivals, key=lambda k: A["true"][k][i, j]) for j in (1, 2)]
        T.append("| %s | %s | %s | %s |" % (D["problem"], *(" / ".join("%d" % v for v in A["true"][k][i]) for k in ("SpanCut full", "SpanCut w5 t10")), " | ".join("%d (%s)" % (A["true"][k][i, j], k) for j, k in zip((1, 2), b))))
    T.append("\n## Tuning: geometric mean of the products to 1e-2, 1e-4, 1e-6 true error and failures at 1e-6, all settings\n\n| setting | 1e-2 | 1e-4 | 1e-6 | failures |\n|---|---|---|---|---|")
    for f, _ in FAM:
        T += ["| %s%s | %.1f | %.1f | %.1f | %d |" % (k, " **(chosen)**" if k == pick[f] and len(tune[f]) > 1 else "", *v) for k, v in tune[f].items()]
    T.append("\n## Reference values\n\n| problem | n | m | F* | certified gap of F* | (F-F*)/F* of a second method | its gap | at lower / upper bound |\n|---|---|---|---|---|---|---|---|")
    T += ["| %s | %d | %d | %.10e | %.1e | %.1e (%s) | %.1e | %.2f / %.2f |" % (D["problem"], D["n"], D["m"], D["Fstar"], D["cert"], D["check"], D.get("check_by", "SSN-CG"), D["check_gap"], D["at_lower"], D["at_upper"]) for D in P]
    open(os.path.join(out, "table.md"), "w").write("\n".join(T) + "\n")
    json.dump(dict(problems=[D["problem"] for D in P], summary=S, tuning=tune), open(os.path.join(out, "summary.json"), "w"), indent=1)
    print("\n".join(T[:2 + len(cols) + 3 + len(cols)]))
    profile(out, A["true"], pick, len(P))


def profile(out, A, pick, n):
    import matplotlib
    matplotlib.use("pdf")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42, "font.family": "sans-serif"})
    show = [("SpanCut full", "#257de0", "-"), ("SpanCut w5 t10", "#f47230", "-"), ("L-BFGS dual, mem 30", "#00b894", (0, (5, 1.5))), ("L-BFGS-B, mem 30", "#f2a600", (0, (5, 1.5))),
            ("FC-GCG", "#ee7fac", (0, (1, 1))), ("FISTA strongly convex", "#008a17", (0, (3, 1, 1, 1))), ("Nystroem-APG", "#6a4ce2", (0, (3, 1, 1, 1))), ("SSN-CG", "#ec4647", (0, (1, 1)))]
    B = {f: A[pick[f]] for f in pick}; best = np.min(list(B.values()), 0)
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True, layout="constrained")
    for a, j, t in zip(ax, (1, 2), ("$10^{-4}$", "$10^{-6}$")):
        for f, c, ls in show:
            r = np.where(B[f][:, j] >= 2 * CAP, np.inf, B[f][:, j] / best[:, j]); x = np.unique(np.r_[1, r[np.isfinite(r)], 32]); x = x[x <= 32]
            a.step(x, [(r <= v * (1 + 1e-12)).mean() for v in x], where="post", color=c, ls=ls, lw=1.8 if f.startswith("SpanCut") else 1.4, label=f.replace("Nystroem", "Nyström").replace(" w5 t10", ", window 5, thick 10").replace("t full", "t, full memory"))
        a.set_xscale("log", base=2); a.set_xlim(1, 32); a.set_ylim(0, 1.02); a.set_xticks([1, 2, 4, 8, 16, 32], ["1", "2", "4", "8", "16", "32"])
        a.set_title("true relative error " + t, fontsize=8); a.set_xlabel("products / fewest products of all methods"); a.grid(color="#e4e4e4", lw=0.5); a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    ax[0].set_ylabel("fraction of the %d problems" % n)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4, frameon=False, fontsize=7)
    fig.savefig(os.path.join(out, "profile.pdf"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/rivals"))
