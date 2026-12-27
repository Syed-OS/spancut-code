"""Figures of the paper from the stored results (Figure SM1 reruns two short finite element problems and stores the histories)."""
import os, sys, json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "../results"); F = os.path.join(H, "../paper/fig"); os.makedirs(F, exist_ok=True); sys.path.insert(0, os.path.join(H, "../src"))
INK, MUT, GRID = "#191919", "#595959", "#e4e4e4"                 # all figures are drawn in their final size, letters 8 pt (7 pt for legends)
plt.rcParams.update({"font.size": 8, "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"], "mathtext.fontset": "custom", "mathtext.rm": "sans", "mathtext.it": "sans:italic", "mathtext.bf": "sans:bold", "axes.edgecolor": MUT, "axes.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False,
                     "xtick.color": MUT, "ytick.color": MUT, "axes.labelcolor": INK, "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .5, "axes.axisbelow": True, "pdf.fonttype": 42})
S = {"full": ("#1f63c4", "o", "-", "full memory"), "ritz": ("#c04a00", "s", "-", "10 Ritz vectors, reset every step"), "win": ("#007a5e", "^", "--", "window 10, nothing kept"), "fista": ("#8a6100", "D", "-.", "FISTA with restart"), "ncg": ("#7038b8", "v", "-", "nonlinear CG (dual)")}


def png(fig, name):
    if os.environ.get("PNG_DIR"): fig.savefig(os.path.join(os.environ["PNG_DIR"], name + ".png"), dpi=130)


def panel(ax, s): ax.text(0, 1.02, s, transform=ax.transAxes, fontweight="bold", fontsize=9, ha="left", va="bottom")


def line(ax, x, y, k, ms=4.5, **kw):
    c, m, l, n = S[k]; ax.plot(x, y, l, color=c, marker=m, ms=ms, lw=1.6, mec="white", mew=.6, label=n, **kw)


def outliers():
    d = json.load(open(os.path.join(R, "outliers.json"))); x = [a["factor"] for a in d]
    fig, ax = plt.subplots(figsize=(4.4, 3.1)); C = json.load(open(os.path.join(R, "outliers_ncg_control.json")))     # products / 2
    line(ax, x, [a["ncg"] / 2 for a in C if a["bounds"]], "ncg")
    ax.plot(x, [a["ncg"] / 2 for a in C if not a["bounds"]], "--", color=S["ncg"][0], marker="v", ms=4.5, lw=1.2, mfc="white", mew=.9, label="the same without bounds")
    for k, q in (("fista", "fista"), ("win", "window 10"), ("ritz", "ritz 10+1"), ("full", "full")): line(ax, x, [a[q] if a[q] else np.nan for a in d], k)
    ax.plot(x, [a["guarantee"] for a in d], color=MUT, lw=1, ls=":"); ax.text(x[-1], d[-1]["guarantee"] * 1.1, "guarantee", ha="right", va="bottom", color=MUT, fontsize=7)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(8, 5e5); ax.set_xlabel(r"factor by which the ten largest $\sigma_i$ are enlarged"); ax.set_ylabel("iterations to relative gap $10^{-8}$")
    ax.legend(frameon=False, fontsize=7, loc="upper right", bbox_to_anchor=(1.02, 1.04), ncol=2, columnspacing=1.2, handlelength=2.6); fig.tight_layout(pad=.4); fig.savefig(os.path.join(F, "outliers.pdf")); png(fig, "f1")


def history():
    p = os.path.join(R, "histories.json")
    if not os.path.exists(p):
        from spancut import spancut, fem
        out = []
        for name, mu in (("par_cyl", 1e-5), ("par_bdry", 1e-3)):
            op, b, mu, l, u = fem.make_problem(name, 32, 32, mu, "smooth", noise=.01, solver="lu")[:5]; row = {}
            for k, kw in (("full", {}), ("ritz", dict(window=1, thick=10)), ("win", dict(window=10))):
                r = spancut(op, b, mu, l, u, tols=(1e-8,), maxsteps=300, **kw); row[k] = [[h[0], (h[2] - h[3]) / abs(h[2])] for h in r.hist]
            out.append(dict(problem=name, mu=mu, hist=row))
        json.dump(out, open(p, "w"))
    d = json.load(open(p)); fig, axs = plt.subplots(1, 2, figsize=(5.9, 2.6), sharey=True)
    for ax, a, s in zip(axs, d, "ab"):
        for k in ("win", "ritz", "full"):
            h = np.array(a["hist"][k]); line(ax, h[:, 0], h[:, 1], k, ms=0); i = np.unique(np.linspace(0, len(h) - 1, 7).astype(int)); c, m, _, _ = S[k]; ax.plot(h[i, 0], h[i, 1], m, color=c, ms=4.5, mec="white", mew=.6)
        ax.set_yscale("log"); ax.set_ylim(1e-8, 10); panel(ax, s); ax.set_xlabel("PDE solves")
    axs[0].set_ylabel("certified relative gap"); from matplotlib.lines import Line2D
    axs[1].legend(handles=[Line2D([], [], color=S[k][0], marker=S[k][1], ls=S[k][2], lw=1.6, ms=4.5, mec="white", label=S[k][3]) for k in ("full", "ritz", "win")], frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout(pad=.4); fig.savefig(os.path.join(F, "history.pdf")); png(fig, "f2")


def convergence():
    """products against the true error and the certified gap: one problem that is won and the one with the largest loss (stored runs of rivals/compare.py)"""
    fig, axs = plt.subplots(1, 2, figsize=(5.9, 2.8), sharey=True)
    for ax, f, s, xm in zip(axs, ("par_term_smooth_1e-04", "par_bdry_smooth_1e-05"), "ab", (300, 350)):
        m = json.load(open(os.path.join(R, "rivals", f + ".json")))["methods"]
        val = lambda q: [v if v else 1e9 for v in m[q]["true"]][::-1]
        best = lambda w: min((q for q in m if q.startswith(w)), key=val)
        for q, c, k in ((best("FISTA"), "#8a6100", "D"), (best("L-BFGS-B"), "#7038b8", "v"), ("SpanCut full", "#c04a00", "s"), ("SpanCut prox", "#1f63c4", "o")):
            h = np.array(m[q]["err"]); h = h[h[:, 0] <= 1.02 * xm]; ax.plot(h[:, 0], h[:, 1], color=c, lw=1.6); i = np.unique(np.linspace(0, len(h) - 1, 7).astype(int))
            ax.plot(h[i, 0], h[i, 1], k, color=c, ms=4.5, mec="white", mew=.6); print(f, q, m[q]["true"], m[q]["gap"])
        h = np.array(m["SpanCut prox"]["cert"]); ax.plot(h[:, 0], h[:, 1], color="#1f63c4", lw=1.1, ls=(0, (4, 2)))
        ax.set_yscale("log"); ax.set_ylim(5e-7, 3); ax.set_xlim(0, xm); ax.set_xticks([0, 100, 200, 300] if xm > 300 else [0, 100, 200]); panel(ax, s); ax.set_xlabel("products with $G$ and $G^*$")
    from matplotlib.lines import Line2D
    axs[0].set_ylabel("relative error of the objective"); lab = (("#1f63c4", "o", "-", "Algorithm 2, true error"), ("#1f63c4", "", (0, (4, 2)), "the same, certified gap"), ("#c04a00", "s", "-", "Algorithm 1, true error"), ("#7038b8", "v", "-", "L-BFGS-B, true error"), ("#8a6100", "D", "-", "FISTA, true error"))
    fig.legend(handles=[Line2D([], [], color=c, marker=k, ls=l, lw=1.6 if k else 1.1, ms=4.5, mec="white", label=n) for c, k, l, n in lab], frameon=False, fontsize=7, loc="lower center", ncol=3, columnspacing=1.2, handlelength=2.6)
    fig.tight_layout(pad=.4, rect=(0, .13, 1, 1)); fig.savefig(os.path.join(F, "convergence.pdf")); png(fig, "f3")


if __name__ == "__main__": outliers(); history(); convergence()
