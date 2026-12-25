"""LaTeX tables of the paper from the stored results."""
import os, json, glob, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../results"); P = os.path.join(R, "../paper"); os.makedirs(P, exist_ok=True)
NAME = {"par_cyl": "distributed", "par_term": "terminal obs.", "par_bdry": "boundary", "ell2d_partial": "elliptic, partial obs."}
def fmt(x): e = int(np.floor(np.log10(x) + 1e-9)); return "$10^{%d}$" % e if abs(x / 10 ** e - 1) < 1e-6 else "$%g$" % x
def med(rows, i=2): return "%d" % np.median([r[i] for r in rows]) if all(r[i] for r in rows) else "--"

C = [("full", "full"), ("window 10", "window 10"), ("window 20", "window 20"), ("ritz 10, every 1", "10, 1"), ("ritz 10, every 10", "10, 10"), ("ritz 20, every 1", "20, 1"), ("ritz 20, every 10", "20, 10")]
L = [r"\begin{table}[t]\centering\caption{Solves to a certified relative gap of $10^{-6}$ (median of three targets with noise). Last columns: number $q$ of Ritz vectors, reset interval $m$. A dash means more than 800 solves for at least one target}\label{tab:mem}\small",
     r"\begin{tabular}{llrrrrrrrr}\toprule problem&$\mu$&full&\multicolumn{2}{c}{window}&\multicolumn{4}{c}{Ritz, $(q,m)$}\\\cmidrule(lr){4-5}\cmidrule(lr){6-9}&&&10&20&10,\,1&10,\,10&20,\,1&20,\,10\\\midrule"]
for n in ("par_cyl", "par_term", "par_bdry"):
    for f in sorted(glob.glob(os.path.join(R, "memory", n + "_32_*.json")), key=lambda f: -json.load(open(f))["mu"]):
        d = json.load(open(f)); L.append("&".join([NAME[n], fmt(d["mu"])] + [med(d["solves"][c]) for c, _ in C]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_memory.tex"), "w").write("\n".join(L).replace("{llrrrrrrrr}", "{llrrrrrrr}"))

K = ["cold", "passed on, full", "passed on, 10 Ritz", "passed on, 20 Ritz", "passed on, 40 Ritz"]
L = [r"\begin{table}[t]\centering\caption{Fifteen problems with one operator: total number of solves to a certified relative gap of $10^{-4}$. With Ritz vectors the memory is reset every ten iterations}\label{tab:seq}\small",
     r"\begin{tabular}{llrrrrr}\toprule problem&$\mu$&no transfer&\multicolumn{4}{c}{memory passed on}\\\cmidrule(lr){4-7}&&&full&40 Ritz&20 Ritz&10 Ritz\\\midrule"]
for n in ("par_cyl", "par_term", "par_bdry"):
    for f in glob.glob(os.path.join(R, "sequences", n + "_*.json")):
        d = json.load(open(f)); s = d["solves"]; m = d["mu"]; L.append("&".join([NAME[n], r"$[%s,%s]$" % (fmt(m / 10).strip("$"), fmt(m * 10).strip("$"))] + ["%d" % sum(s[k]) for k in ("cold", "passed on, full", "passed on, 40 Ritz", "passed on, 20 Ritz", "passed on, 10 Ritz")]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_seq.tex"), "w").write("\n".join(L))

L = [r"\begin{table}[t]\centering\caption{Iterations to a certified relative gap of $10^{-6}$: observed, guaranteed by \cref{main} (best $k$, first and second bound), by \cref{hdet} (a dash: more than 300), and by the first bound of \cref{main} with $k=0$}\label{tab:bounds}\small",
     r"\begin{tabular}{llrrrrr}\toprule problem&$\mu$&observed&first&second&\cref{hdet}&$k=0$\\\midrule"]
for n in ("par_cyl", "par_term", "par_bdry", "ell2d_partial"):
    for d in json.load(open(os.path.join(R, "bounds", n + ".json"))): t = d["1e-06"]; L.append("&".join([NAME[n], fmt(d["mu"]), "%d" % d["observed"][-1], "%d" % t["new"], "%d" % t["half"], "%d" % t["super"] if t["super"] and t["super"] <= 300 else "--", "%d" % t["no_deflation"]]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_bounds.tex"), "w").write("\n".join(L))

L = [r"\begin{table}[t]\centering\caption{Bang-bang control ($\mu=0$): iterations (one forward and one adjoint solve each) until the certified gap relative to the value of $F$ is below the tolerance, for the continuation scheme (read off at the end of a stage) and for the conditional gradient method with exact line search; fraction of variables that the scheme leaves undecided at the end; disc.: discontinuous target. A dash means that the tolerance was not reached within about one minute or, for the conditional gradient method, 20\,000 iterations}\label{tab:bang}\small\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{llrrrrrrrrrr}\toprule &&&\multicolumn{4}{c}{continuation scheme}&\multicolumn{4}{c}{conditional gradient}\\ problem&target&unknowns&$10^{-2}$&$10^{-4}$&$10^{-6}$&$10^{-8}$&$10^{-2}$&$10^{-4}$&$10^{-6}$&$10^{-8}$&undec.\\\midrule"]
for n, N, k, t, dof in (("ell2d_smoothcoef", 64, "rough", "elliptic", 63 ** 2), ("ell2d_smoothcoef", 128, "rough", "elliptic", 127 ** 2), ("ell2d_smoothcoef", 256, "rough", "elliptic", 255 ** 2), ("ell2d_smoothcoef", 128, "smooth", "elliptic", 127 ** 2), ("par_term", 32, "rough", "terminal obs.", 31 ** 2 * 32), ("par_cyl", 32, "rough", "distributed", 31 ** 2 * 32)):
    d = json.load(open(os.path.join(R, "bangbang", "%s_%d_%s.json" % (n, N, k))))["stages"]; g = json.load(open(os.path.join(R, "bangbang", "condgrad_%s_%d_%s.json" % (n, N, k))))["iterations"]
    L.append("&".join([t, {"rough": "disc."}.get(k, k), "%d" % dof] + [next(("%d" % a["steps"] for a in d if a["gap"] <= tol), "--") for tol in (1e-2, 1e-4, 1e-6, 1e-8)] + [str(g.get("%g" % tol, "--")) for tol in (1e-2, 1e-4, 1e-6, 1e-8)] + ["%.4f" % d[-1]["undecided"]]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_bang.tex"), "w").write("\n".join(L))

L = [r"\begin{table}[t]\centering\caption{Model problem with prescribed exponent $\kappa$ in \cref{str}, 20\,000 variables: iterations until the certified gap relative to $F(0)$ is below the tolerance}\label{tab:exponents}\small",
     r"\begin{tabular}{lrrrrrrrr}\toprule &\multicolumn{4}{c}{continuation scheme}&\multicolumn{4}{c}{conditional gradient}\\ $\kappa$&$10^{-3}$&$10^{-5}$&$10^{-7}$&$10^{-9}$&$10^{-3}$&$10^{-5}$&$10^{-7}$&$10^{-9}$\\\midrule"]
for k, lab in (("1", "$1$"), ("0.5", "$1/2$"), ("0.3333", "$1/3$")):
    d = json.load(open(os.path.join(R, "bangbang", "exponents_%s.json" % k)))["tol"]
    L.append("&".join([lab] + [str(d[q][i]) for i in (0, 1) for q in ("0.001", "1e-05", "1e-07", "1e-09")]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_exponents.tex"), "w").write("\n".join(L))

d = json.load(open(os.path.join(R, "linear.json"))); f = lambda x: "$1$" if x == 1 else "$10^{%d}$" % round(np.log10(x))
L = [r"\begin{table}[t]\centering\caption{Linear systems $(\mu I+GG^*)y=-\mu b$ with ten outliers of size up to $s$ relative to the other eigenvalues: iterations until the squared energy norm of the error is reduced by $10^{-8}$, in double precision}\label{tab:linear}\small",
     r"\begin{tabular}{l" + "r" * len(d) + r"}\toprule $s$&" + "&".join(f(a["outliers"]) for a in d) + r"\\\midrule"]
for k, t in (("cg", "conjugate gradients"), ("full", r"\cref{alg}, full memory"), ("ritz", r"\cref{alg}, 10 Ritz vectors, reset every iteration")): L.append(t + "&" + "&".join("%d" % a[k] for a in d) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_linear.tex"), "w").write("\n".join(L))

d = json.load(open(os.path.join(R, "integral.json")))
L = [r"\begin{table}[t]\centering\caption{Tikhonov regularization of discretized integral equations of the first kind, $n=1000$, $\nrm G=1$: iterations until the squared energy norm of the error is reduced by $10^{-8}$, in double precision. Resets to $q$ Ritz vectors take place in every iteration. A dash means more than 1500. Last columns: guarantees of \cref{main} and of \cref{mem} for $q=20$}\label{tab:integral}\small",
     r"\begin{tabular}{llrrrrrrrr}\toprule &&conj.&full&\multicolumn{4}{c}{$q$ Ritz vectors}&\multicolumn{2}{c}{guarantee}\\ problem&$\mu$&grad.&memory&20&10&5&0&full&20\\\midrule"]
for a in d: L.append("&".join([a["problem"], fmt(a["mu"])] + ["%d" % a[k] if a[k] else "--" for k in ("cg", "full", "q20", "q10", "q5", "q0")] + ["%d" % np.ceil(a["main"]), "%d" % np.ceil(a["mem20"])]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_integral.tex"), "w").write("\n".join(L))

d = json.load(open(os.path.join(R, "logistic.json"))); e = json.load(open(os.path.join(R, "logistic_real.json")))
k0 = lambda l1: .5 + (1 + np.sqrt(1 + 8 * l1)) / 4 * np.log(2 / 1e-8)                    # guarantee for k = 0
for a in d: a["lam1"] = 1 + 99 * a["factor"]
for a in d + e: a["bound0"] = k0(a["lam1"])
def sci(x):
    m, e10 = ("%.0e" % x).split("e")
    return "10^{%d}" % int(e10) if m == "1" else r"%s\cdot10^{%d}" % (m, int(e10))
L = [r"\begin{table}[t]\centering\caption{Regularized logistic regression: number of gradients (for Newton--CG: gradients and Hessian--vector products) until $f-\min f\le10^{-8}(f(0)-\min f)$, median of three instances. Left: random data, ten large eigenvalues enlarged by the factor $s$. Right: 2000 random features of two data sets, regularization parameter $\mu$, nothing enlarged}\label{tab:logistic}\footnotesize\setlength{\tabcolsep}{3.5pt}",
     r"\begin{tabular}{l" + "r" * len(d) + "@{\\quad}rrr@{\\quad}rrr" + r"}\toprule &\multicolumn{4}{c}{random, $s=$}&\multicolumn{3}{c}{digits, $\mu=$}&\multicolumn{3}{c}{breast cancer, $\mu=$}\\\cmidrule(lr){2-5}\cmidrule(lr){6-8}\cmidrule(l){9-11}",
     "&" + "&".join([f(a["factor"]) for a in d] + ["$10^{%d}$" % round(np.log10(a["lam"])) for a in e]) + r"\\\midrule",
     r"$\lambda_1(A)$&" + "&".join("$%s$" % sci(a["lam1"]) for a in d + e) + r"\\\midrule"]
for k, t in (("subspace", r"span of all gradients"), ("lbfgs50", "L-BFGS, 50 pairs"), ("lbfgs10", "L-BFGS, 10 pairs"), ("cg", "nonlinear conj.\\ gradients"), ("newton_cg", "Newton--CG, best of 4"), (None, None), ("bound", r"guarantee, best $k$"), ("bound0", "guarantee, $k=0$")):
    L.append(r"\midrule" if k is None else t + "&" + "&".join("%d" % np.ceil(a[k]) for a in d + e) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_logistic.tex"), "w").write("\n".join(L))

d = json.load(open(os.path.join(R, "rivals/summary.json")))["summary"]
L = [r"\begin{table}[t]\centering\caption{Methods that use only products with $G$ and $G^*$ and the simple structure of $r$, one setting for all problems: number of products relative to \cref{alg} with full memory, geometric mean over 35 problems, until the true relative error or the certified relative gap is below the tolerance. Last column: problems without a certified gap of $10^{-6}$ after 1000 products (they enter with 2000). The low-rank metrics use 10 (Lanczos) and 20 vectors (Nystr\"om); FISTA uses restarts and a line search; MPRGP: modified proportioning with reduced gradient projections. Averaging: \cref{alg} with full memory, and the best point in the convex hull of $\xh_t$ and the last ten points $x_i$ in place of $\xh_{t+1}$}\label{tab:rivals}\small",
     r"\begin{tabular}{lrrrrrrr}\toprule &\multicolumn{3}{c}{true error}&\multicolumn{3}{c}{certified gap}&\\\cmidrule(lr){2-4}\cmidrule(lr){5-7} method&$10^{-2}$&$10^{-4}$&$10^{-6}$&$10^{-2}$&$10^{-4}$&$10^{-6}$&failures\\\midrule"]
for k, t in (("SpanCut full", r"\cref{alg}, full memory"), ("SpanCut prox", r"\cref{algprox}, full memory"), ("SpanCut prox w5 t10", r"\cref{algprox}, 10 Ritz vectors, reset every 10 iterations"), ("SpanCut prox w1 t10", r"\cref{algprox}, 10 Ritz vectors, reset every 2 iterations"), ("SpanCut w5 t10", r"\cref{alg}, 10 Ritz vectors, reset every 5 iterations"), ("SpanCut w1 t10", r"\cref{alg}, 10 Ritz vectors, reset every iteration"), ("SpanCut w10", r"\cref{alg}, window 10, no Ritz vectors"), (None, None),
             ("L-BFGS dual, full memory", "dual BFGS, all pairs"), ("L-BFGS dual, mem 30", "dual L-BFGS, 30 pairs"), ("L-BFGS dual, mem 10", "dual L-BFGS, 10 pairs"), ("L-BFGS-B, mem 100", r"L-BFGS-B, 100 pairs \cite{ZhuEtAl1997}"), ("NCG dual", "nonlinear conjugate gradients (dual)"),
             ("FC-GCG", "fully corrective conditional gradients"), ("FISTA parameter free", r"FISTA \cite{BeckTeboulle2009,ODonoghueCandes2015}"), ("Lanczos-APG", "accel.\\ prox.\\ gradient, Lanczos metric"), ("Nystroem-APG", r"accel.\ prox.\ gradient, Nystr\"om metric"),
             ("SSN-CG", "semismooth Newton--CG"), ("MPRGP", r"MPRGP \cite{DostalSchoeberl2005}"), ("PDAS-CG", r"active set--CG \cite{HintermuellerItoKunisch2002}")):
    if k is None: L.append(r"\midrule"); continue
    if k == "SpanCut w5 t10":                                    # full memory with averaging, from averaging.py
        import glob
        A = {}; [A.update(json.load(open(g))) for g in glob.glob(os.path.join(R, "rivals/averaging_[0-9]*.json"))]; assert len(A) == 35
        q = [np.exp(np.mean([np.log(A[p]["full, hull 10"][w][i] / A[p]["full, hull 0"][w][i]) for p in A])) for w in ("true", "gap") for i in range(3)]
        L.append(r"\cref{alg}, averaging over 10 iterates&" + "&".join("%.2f" % x for x in q) + r"&0\\")
    a = d[k]; L.append(t + "&" + "&".join("%.2f" % x if x < 10 else "%.1f" % x for x in a["ratio"] + a["gapratio"]) + "&%d" % a["gapfail"][2] + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_rivals.tex"), "w").write("\n".join(L))

# best competing settings against Algorithm 1 with proximal steps for groups of problems
import glob
val = lambda D, k: np.array([[v or 2000 for w in ("true", "gap") for v in d["methods"][k][w]] for d in D], float)
load = lambda q: [json.load(open(f)) for f in sorted(glob.glob(os.path.join(R, "rivals", q)))]
D, W = load("*_*e-*.json"), load("validation/*.json"); assert (len(D), len(W)) == (35, 32)
riv = lambda D: [k for k in D[0]["methods"] if not k.startswith("SpanCut")]
gm = lambda a: np.exp(np.mean(np.log(a), 0))
row = lambda t, a: t + "&" + "&".join("%.2f" % x for x in a) + r"\\"
assert (len(riv(D)), len(riv(W))) == (93, 21); bd = [d for d in D if "bdry" in d["problem"]]; di = [d for d in D if "bdry" not in d["problem"]]
L = [r"\begin{table}[t]\centering\caption{Number of products of the competing methods divided by that of \cref{algprox}, geometric means. Best fixed setting: the one setting (of 93, in the validation of 21) that is best for the group and the accuracy. Best setting: selected for each problem. Last rows: \cref{algprox} with ten Ritz vectors and a reset in every second iteration (at most 15 pairs of vectors) in the denominator, limited-memory quasi-Newton methods in the numerator}\label{tab:groups}\small",
     r"\begin{tabular}{lrrrrrr}\toprule &\multicolumn{3}{c}{true error}&\multicolumn{3}{c}{certified gap}\\\cmidrule(lr){2-4}\cmidrule(l){5-7} &$10^{-2}$&$10^{-4}$&$10^{-6}$&$10^{-2}$&$10^{-4}$&$10^{-6}$\\\midrule"]
for t, Q in (("all 35 problems", D), ("distributed controls, 27 problems", di), ("boundary control, 8 problems", bd), ("validation, 32 problems", W)):
    o = val(Q, "SpanCut prox")
    L += [r"\emph{%s}&&&&&&\\" % t, row("best fixed setting", np.min([gm(val(Q, k) / o) for k in riv(Q)], 0)), row("best setting", gm(np.min([val(Q, k) for k in riv(Q)], 0) / o))]
L += [r"\midrule\emph{limited memory, all 35 problems}&&&&&&\\"]
for m in (10, 30):
    L.append(row("best fixed quasi-Newton setting, %d pairs" % m, np.min([gm(val(D, k) / val(D, "SpanCut prox w1 t10")) for k in riv(D) if "BFGS" in k and "m%d" % m in k.replace("m=100", "")], 0)))
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_groups.tex"), "w").write("\n".join(L))

# products on different grids, results/rivals/grids (experiments/rivals/grids.py): proximal steps, full memory / best of six competing settings
TY = [("par_cyl", "distributed"), ("par_term", "terminal obs."), ("par_partial", "partial obs."), ("par_bdry", "boundary")]
def grid(ty, tg, mu, N):
    d = json.load(open(os.path.join(R, "rivals", "grids", "%s_%s_%.0e_N%d.json" % (ty, tg, mu, N))))["methods"]
    assert sum(not k.startswith("SpanCut") for k in d) == 6; return d["SpanCut prox"]["gap"][2], min(v["gap"][2] or 9999 for k, v in d.items() if not k.startswith("SpanCut"))
L = [r"\begin{table}[t]\centering\caption{Refinement of the grid: products until the certified relative gap is $10^{-6}$ for \cref{algprox} with full memory and for the best of six competing settings (L-BFGS-B with 100 and with 30 pairs, the dual L-BFGS method with all pairs and with 30 pairs, fully corrective conditional gradients, Nystr\"om metric with 20 vectors), selected for each entry. $N_h=16,32,64$ with $N_h$ time steps. The noise is white with the same relative size on every grid}\label{tab:mesh}\small\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{llrrrrrr@{\quad}rrrrrr}\toprule &&\multicolumn{6}{c}{discontinuous target, no noise}&\multicolumn{6}{c}{smooth target, 1\,\% noise}\\\cmidrule(lr){3-8}\cmidrule(l){9-14}&&\multicolumn{3}{c}{\cref{algprox}}&\multicolumn{3}{c}{best other}&\multicolumn{3}{c}{\cref{algprox}}&\multicolumn{3}{c}{best other}\\\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}\cmidrule(l){12-14} problem&$\mu$" + r"&16&32&64" * 4 + r"\\\midrule"]
for ty, nm in TY:
    for mu in (1e-3, 1e-5):
        v = [grid(ty, tg, mu, N) for tg in ("rough", "smooth") for N in (16, 32, 64)]
        L.append("&".join([nm, fmt(mu)] + ["%d" % x if x < 9999 else "--" for i in (0, 3) for j in (0, 1) for x in [w[j] for w in v[i:i + 3]]]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_mesh.tex"), "w").write("\n".join(L))

# running times of the matrix-free methods, results/rivals/timing.jsonl (experiments/rivals/timing.py)
D = {}
for z in open(os.path.join(R, "rivals", "timing.jsonl")):
    z = json.loads(z); D.setdefault((z["problem"], z["mu"], z["N"]), {}).setdefault(z["method"], []).append(z)
sec = lambda x: "%.2f" % x if x < 10 else "%.1f" % x
L = [r"\begin{table}[t]\centering\caption{Running times of methods that use only products, one thread, medians of three runs: seconds until the certified relative gap is $10^{-6}$, number of products, and share of the time that \cref{algprox} spends in products. Discontinuous target. Each column shows the fastest of its settings: L-BFGS-B with 30 and with 100 pairs; the dual L-BFGS method with 10, 30 and all pairs; nonlinear conjugate gradients and parameter-free FISTA for the dual problem. 10 Ritz vectors: \cref{algprox} with a reset every ten iterations. A dash: not reached within 1000 products. Two dimensions: a sparse factorization, $N_h=64$. Three dimensions: conjugate gradients with incomplete Cholesky factors, $N_h=32$ (elliptic) and 24; the problem with $\alpha=1$ has the bounds $0\le u\le9$}\label{tab:time}\small\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{llrrrrrrrrrrr}\toprule &&\multicolumn{3}{c}{\cref{algprox}, full}&\multicolumn{2}{c}{10 Ritz vectors}&\multicolumn{2}{c}{L-BFGS-B}&\multicolumn{2}{c}{dual L-BFGS}&\multicolumn{2}{c}{CG, FISTA}\\\cmidrule(lr){3-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}\cmidrule(lr){10-11}\cmidrule(l){12-13} problem&$\mu$&s&prod.&share&s&prod.&s&prod.&s&prod.&s&prod.\\\midrule"]
for (ty, N), nm in [((ty, 64), nm) for ty, nm in TY] + [(("ell3d_smoothcoef", 32), "elliptic, 3D"), (("par3d_cyl", 24), r"distributed, 3D"), (("par3d_cyl_unit", 24), r"the same, $\alpha=1$")]:
    for mu in (1e-3, 1e-5):
        d = D.get((ty, mu, N))
        if d:
            m = lambda *K: min((np.median([z["sec"] for z in d[k]]) if d[k][0]["gap"] <= 1e-6 else np.inf, d[k][0]["products"]) for k in K)               # noqa: E731
            q = [m("SpanCut prox"), m("SpanCut prox w5 t10"), m("L-BFGS-B m=100 unscaled", "L-BFGS-B m30 unscaled"), m("L-BFGS dual full bb scaled", "L-BFGS dual m30 bb scaled", "L-BFGS dual m10 bb scaled"), m("NCG dual pr scaled", "FISTA-free bt.97 grad")]
            c = [sec(q[0][0]), "%d" % q[0][1], r"%.0f\,\%%" % (100 * np.median([z["inside"] / z["sec"] for z in d["SpanCut prox"]]))] + [x for a in q[1:] for x in ((sec(a[0]), "%d" % a[1]) if np.isfinite(a[0]) else ("--", "--"))]
            L.append("&".join([nm, fmt(mu)] + c) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_time.tex"), "w").write("\n".join(L))

# the tables with running times of Newton's methods and of the application: experiments/cluster/summarise.py and fixed_settings.py
d = json.load(open(os.path.join(R, "outliers_rivals_a.json"))); e = json.load(open(os.path.join(R, "outliers_rivals_b.json"))); e = [a for a in e if a["k"] != 10]; al = d + e
for part, S in (("a", d), ("b", e)):                                          # nonlinear conjugate gradients, computed later (rivals_outliers.py a|b ncg)
    for q in json.load(open(os.path.join(R, "outliers_rivals_%s_ncg.json" % part))):
        for a in S:
            if (a["k"], a["factor"]) == (q["k"], q["factor"]):
                assert a["Algorithm 1, full memory"] == q["Algorithm 1, full memory"]; a["nonlinear CG"] = q["nonlinear CG"]
for q in json.load(open(os.path.join(R, "outliers_proximal.json"))):          # proximal steps: two products for each iteration, median
    a = next(a for a in (e if q["k"] != 10 else d) if (a["k"], a["factor"]) == (q["k"], q["s"]))
    a[q["method"]] = 2 * float(np.median(q["steps"])) if None not in q["steps"] else None
num = lambda a, k: "--" if a.get(k) is None or a[k] > 3000 else "%d" % a[k]
L = [r"\begin{table}[t]\centering\caption{Influence of outliers on the methods: number of products until the true relative error is $10^{-8}$ (\cref{alg,algprox}: until the certified relative gap is $10^{-8}$), median of three instances, for $k$ singular values enlarged by the factor $s$. For every competing method and every column the best of its settings was chosen afterwards. A dash means more than 3000}\label{tab:outl}\small",
     r"\begin{tabular}{l" + "r" * len(d) + "@{\\quad}" + "r" * len(e) + r"}\toprule &\multicolumn{%d}{c}{$k=10$, $s=$}&\multicolumn{%d}{c}{$s=10^3$, $k=$}\\\cmidrule(lr){2-%d}\cmidrule(l){%d-%d}" % (len(d), len(e), len(d) + 1, len(d) + 2, len(al) + 1),
     "&" + "&".join(f(a["factor"]) if a["factor"] > 10 else "%d" % a["factor"] for a in d) + "&" + "&".join("%d" % a["k"] for a in e) + r"\\\midrule"]
for k, t in (("Algorithm 1, full memory", r"\cref{alg}, full memory"), ("full, proximal", r"\cref{algprox}, full memory"), ("Algorithm 1, 10 Ritz vectors", r"\cref{alg}, 10 Ritz vectors"), ("10 Ritz, reset 1 pair, proximal", r"\cref{algprox}, 10 Ritz vectors"), (None, None),
             ("sketch, rank 5", r"accel.\ gradients, Nystr\"om metric, rank 5"), ("sketch, rank 12", "the same, rank 12"), ("sketch, rank 20", "the same, rank 20"), ("sketch, rank 40", "the same, rank 40"),
             ("BFGS, all pairs", "BFGS (dual), all pairs"), ("L-BFGS, 30 pairs", "L-BFGS (dual), 30 pairs"), ("L-BFGS-B, 30 pairs", "L-BFGS-B, 30 pairs"), ("nonlinear CG", "nonlinear conjugate gradients (dual)"), ("Newton-CG", "semismooth Newton--CG"), ("FISTA", "FISTA with restart")):
    L.append(r"\midrule" if k is None else t + "&" + "&".join(num(a, k) for a in al) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_outliers.tex"), "w").write("\n".join(L))

# single steps with the residual and with the two-level direction near the solution: results/local_rate.jsonl (made by experiments/local_rate.py)
D = {(d["problem"], d["mu"], d["N"]): d["runs"]["alternating"] for d in map(json.loads, open(os.path.join(R, "local_rate.jsonl")))}
L = [r"\begin{table}[t]\centering\caption{Alternating variant with full memory, started without a coarser grid: factor by which $F^*-L_t$ is reduced in one step with the direction \cref{two} and in one step with the residual, geometric mean over the 2 to 35 steps with $10^{-7}\le(F^*-L_t)/F^*\le10^{-3}$, and number of iterations to a certified relative gap of $10^{-6}$; $N_h\times N_h$ cells, $N_h$ time steps, smooth target, inner tolerance $\varrho=10^{-3}$}\label{tab:local}\small",
     r"\begin{tabular}{llrrrrrrrrr}\toprule &&\multicolumn{3}{c}{two-level, $N_h=$}&\multicolumn{3}{c}{residual, $N_h=$}&\multicolumn{3}{c}{iterations, $N_h=$}\\\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(l){9-11} problem&$\mu$&32&64&128&32&64&128&32&64&128\\\midrule"]
for n, t in (("par_cyl", "distributed"), ("par_partial", "partial obs."), ("par_term_var", "terminal obs."), ("par_bdry", "boundary")):
    for mu in (1e-3, 1e-4):
        q = [D[n, mu, N] for N in (32, 64, 128)]
        L.append("&".join([t, fmt(mu)] + ["%.2f" % r["factors"][k][0] for k in ("two-level", "residual") for r in q] + ["%d" % r["to6"] for r in q]) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_local.tex"), "w").write("\n".join(L))

# outliers from prescribed mean values: averages.py
A = lambda n, m, w, sub="": json.load(open(os.path.join(R, "averages", sub, "%s_%.0e_w%.0e.json" % (n, m, w))))["methods"]
L = [r"\begin{table}[t]\centering\caption{Control problems with a penalty term for nine mean values of the final state, weight $w$, $N_h=32$, discontinuous target: number of products until the certified gap is $10^{-6}$. A dash: not reached within 1000 products. The settings are the best fixed ones of \cref{tab:rivals} and a sketch of rank 40; with 10 Ritz vectors the memory is reset every ten iterations. The last row shows the best of all 93 settings, selected for each problem (computed only for $w=10^4$)}\label{tab:avg}\small\setlength{\tabcolsep}{4.5pt}",
     r"\begin{tabular}{lrrrrrrrrrrrr}\toprule &\multicolumn{6}{c}{distributed}&\multicolumn{6}{c}{boundary}\\\cmidrule(lr){2-7}\cmidrule(l){8-13} &\multicolumn{3}{c}{$\mu=10^{-3}$}&\multicolumn{3}{c}{$\mu=10^{-5}$}&\multicolumn{3}{c}{$\mu=10^{-3}$}&\multicolumn{3}{c}{$\mu=10^{-5}$}\\\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}\cmidrule(l){11-13} $w$" + r"&0&$10^2$&$10^4$" * 4 + r"\\\midrule"]
for k, t in (("SpanCut full", r"\cref{alg}"), ("SpanCut prox", r"\cref{algprox}"), ("SpanCut prox w5 t10", r"\cref{algprox}, 10 Ritz vectors"), ("L-BFGS-B m=100 unscaled", "L-BFGS-B, 100 pairs"), ("L-BFGS dual full bb scaled", "dual BFGS, all pairs"), ("NCG dual pr scaled", "dual nonlinear CG"),
             ("SSN-CG eta0.7 path.5 recycle30", "semismooth Newton--CG"), ("FC-GCG", "fully corrective cond.\\ grad."), ("Nystroem-APG q20 bt0.97", r"Nystr\"om metric, rank 20"), ("Nystroem-APG q40 bt0.97", r"Nystr\"om metric, rank 40"), ("FISTA-free bt.97 grad", "FISTA")):
    L.append(t + "".join("&" + (lambda v: "--" if v is None else "%d" % v)(A(n, m, w)[k]["gap"][2]) for n in ("par_cyl", "par_bdry") for m in (1e-3, 1e-5) for w in (0, 1e2, 1e4)) + r"\\")
L.append("best of 93 settings" + "".join("&&&%d" % min(v["gap"][2] for k, v in A(n, m, 1e4, "all").items() if "SpanCut" not in k and v["gap"][2]) for n in ("par_cyl", "par_bdry") for m in (1e-3, 1e-5)) + r"\\")
L.append(r"\bottomrule\end{tabular}\end{table}"); open(os.path.join(P, "tab_avg.tex"), "w").write("\n".join(L))
