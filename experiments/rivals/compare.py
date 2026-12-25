"""Products (PDE solves) needed by SpanCut and by its matrix-free rivals.
usage: compare.py OUTDIR PROBLEM [METHOD ...]       PROBLEM: index into `PROBLEMS`; METHOD: keys of METHODS (default: all)
Writes OUTDIR/<problem>.json; methods already in the file are kept unless they are named."""
import json
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../src"), os.path.join(HERE, "../finite_differences")]
import numpy as np  # noqa: E402
from spancut import spancut, fem, rivals as rv  # noqa: E402
from problems import PILOTS  # noqa: E402

TOLS = (1e-2, 1e-4, 1e-6)
MUS = (1e-2, 1e-3, 1e-4, 1e-5)
PROBLEMS = [("pilot", k) for k in PILOTS] + [(nm, mu, t) for nm in ("par_cyl", "par_term", "par_partial") for t in ("smooth", "rough") for mu in MUS] + [("par_bdry", mu, t) for t in ("smooth", "rough") for mu in MUS]          # boundary control was added later
SPAN = {"SpanCut full": {}, "SpanCut w10": dict(window=10), "SpanCut w5 t10": dict(window=5, thick=10), "SpanCut w1 t10": dict(window=1, thick=10),
        # a proximal term in every other iteration; a window counts pairs of iterations then
        "SpanCut prox": dict(prox=True), "SpanCut prox w5 t10": dict(prox=True, window=5, thick=10), "SpanCut prox w2 t10": dict(prox=True, window=2, thick=10), "SpanCut prox w1 t10": dict(prox=True, window=1, thick=10)}
METHODS = {
    # FISTA
    "FISTA-SC bt.9 grad": (rv.fista, {}),
    "FISTA-SC bt.8 grad": (rv.fista, dict(down=0.8)),
    "FISTA-SC bt.95 grad": (rv.fista, dict(down=0.95)),
    "FISTA-SC bt1 grad": (rv.fista, dict(down=1.0)),
    "FISTA-SC bt.9 none": (rv.fista, dict(restart=None)),
    "FISTA-SC bt.9 fun": (rv.fista, dict(restart="fun")),
    "FISTA-free bt.9 grad": (rv.fista, dict(strong=False)),
    "FISTA-free bt1 grad": (rv.fista, dict(strong=False, down=1.0)),
    "FISTA-free bt.9 fun": (rv.fista, dict(strong=False, restart="fun")),
    # L-BFGS on the dual
    **{"L-BFGS dual m%d %s%s" % (m, h, " scaled" * s): (rv.lbfgs_dual, dict(memory=m, h0=h, scaled=s)) for m in (10, 30) for h in ("one", "bb") for s in (False, True)},
    # L-BFGS-B
    **{"L-BFGS-B m%d" % m: (rv.lbfgsb, dict(memory=m)) for m in (10, 30)},
    **{"L-BFGS-B m%d unscaled" % m: (rv.lbfgsb, dict(memory=m, scale=1.0)) for m in (10, 30)},
    # the same with (nearly) unlimited memory, for the comparison with SpanCut full
    **{"L-BFGS dual full %s%s" % (h, " scaled" * s): (rv.lbfgs_dual, dict(memory=1000, h0=h, scaled=s)) for h in ("one", "bb") for s in (False, True)},
    **{"L-BFGS-B m=100%s" % (" unscaled" if s else ""): (rv.lbfgsb, dict(memory=100, scale=s)) for s in (None, 1.0)},
    # nonlinear conjugate gradients on the dual
    **{"NCG dual %s%s" % (h, " scaled" * s): (rv.ncg_dual, dict(beta=h, scaled=s)) for h in ("pr", "fr", "hybrid") for s in (False, True)},
    # Nystroem
    **{"Nystroem-APG q%d" % q: (rv.fista, dict(sketch=q)) for q in (5, 10, 20, 40)},
    **{"Lanczos-APG q%d" % q: (rv.fista, dict(sketch=q, krylov=True)) for q in (5, 10, 20)},
    **{"Nystroem-APG q%d bt%g" % (q, d): (rv.fista, dict(sketch=q, down=d)) for d in (1.0, 0.97) for q in (5, 10, 20, 40)},
    **{"Lanczos-APG q%d bt%g" % (q, d): (rv.fista, dict(sketch=q, krylov=True, down=d)) for d in (1.0, 0.97) for q in (5, 10, 20)},
    "FISTA-SC bt.97 grad": (rv.fista, dict(down=0.97)),
    "FISTA-free bt.97 grad": (rv.fista, dict(strong=False, down=0.97)),
    # Newton
    **{"SSN-CG eta%g" % e: (rv.ssn, dict(eta=e)) for e in (0.7, 0.5, 0.3, 0.1, 0.01)},
    **{"SSN-CG eta%g scaled" % e: (rv.ssn, dict(eta=e, scaled=True)) for e in (0.7, 0.3)},
    "SSN-CG eta0.3 fixed": (rv.ssn, dict(eta=0.3, ew=False)),
    "SSN-CG eta0.1 fixed": (rv.ssn, dict(eta=0.1, ew=False)),
    "SSN-CG eta0.3 recycle10": (rv.ssn, dict(eta=0.3, recycle=10)),
    "SSN-CG eta0.3 recycle30": (rv.ssn, dict(eta=0.3, recycle=30)),
    "SSN-CG eta0.3 path": (rv.ssn, dict(eta=0.3, mus="path")),
    "SSN-CG eta0.5 path.5": (rv.ssn, dict(eta=0.5, mus="path", ptol=0.5)),
    "SSN-CG eta0.5 path.5 recycle30": (rv.ssn, dict(eta=0.5, mus="path", ptol=0.5, recycle=30)),
    "SSN-CG eta0.7 path.5 recycle30": (rv.ssn, dict(eta=0.7, mus="path", ptol=0.5, recycle=30)),
    "SSN-CG eta0.5 path.5 recycle30 scaled": (rv.ssn, dict(eta=0.5, mus="path", ptol=0.5, recycle=30, scaled=True)),
    **{"SSN-CG eta%g warm%d%s" % (e, w, " recycle30" * (j > 0)): (rv.ssn, dict(eta=e, warm=w, recycle=j)) for e in (0.5, 0.3) for w in (20, 40) for j in (0, 30)},
    "SSN-CG eta0.5 recycle30": (rv.ssn, dict(eta=0.5, recycle=30)),
    "SSN-CG eta0.7 recycle30": (rv.ssn, dict(eta=0.7, recycle=30)),
    "PDAS-CG eta0.1 path": (rv.pdas, dict(eta=0.1, mus="path")),
    "PDAS-CG eta0.3 path": (rv.pdas, dict(eta=0.3, mus="path")),
    **{"PDAS-CG eta%g" % e: (rv.pdas, dict(eta=e)) for e in (0.5, 0.3, 0.1, 0.01)},
    "MPRGP step": (rv.mprgp, {}),
    "MPRGP cg": (rv.mprgp, dict(expansion="cg")),
    "MPRGP cg power0": (rv.mprgp, dict(expansion="cg", power=0)),
    "FC-GCG": (rv.fcgcg, {}),
    "FC-GCG keep10": (rv.fcgcg, dict(keep=10)),
}


def problem(i):
    p = PROBLEMS[i]
    if p[0] == "pilot":
        return p[1], PILOTS[p[1]]()
    nm, mu, t = p
    return "%s %s %.0e" % (nm, t, mu), fem.make_problem(nm, 32, 32, mu, t, noise=0.01 if t == "smooth" else 0.0, solver="lu")


def short(h):
    """history for the file: an entry for every reduction by the factor 0.8"""
    out = []
    for c, e in h:
        if not out or e <= 0.8 * out[-1][1]:
            out.append((int(c), float("%.3g" % e)))
    return out


def first(rec):
    return [next((int(c) for c, e in rec if e <= t), None) for t in TOLS]


def main(out, i, names=(), cap=1000):
    name, (op, b, mu, l, u) = problem(i)
    f = os.path.join(out, name.replace(" ", "_") + ".json")
    D = json.load(open(f)) if os.path.exists(f) else dict(problem=name, n=op.n, m=op.m, mu=mu, methods={})
    if "Fstar" not in D:
        R = spancut(op, b, mu, l, u, tols=(1e-11,), maxsteps=2000)
        for by, fun, kw in (("SSN-CG", rv.ssn, dict(eta=0.1)), ("L-BFGS dual", rv.lbfgs_dual, dict(memory=30, h0="bb", scaled=True))):
            chk = rv.Run(op, b, mu, l, u, R.U, cap=6000, tol=1e-10)      # cross-check of F* by another method
            try:
                fun(chk, **kw)
            except rv.Done:
                pass
            if chk.best < 1e-9:
                break
        x = np.clip(-op.Gt(R.y) / mu, l, u)
        D.update(Fstar=R.U, check_by=by, cert=R.gap / R.U, check=chk.best, check_gap=chk.gap[-1][1], at_lower=float(np.mean(x <= l)), at_upper=float(np.mean(x >= u)))
    Fs = D["Fstar"]
    print("== %s  F* %.6e cert %.1e, second method: (F-F*)/F* %.1e gap %.1e; active %.2f %.2f" % (name, Fs, D["cert"], D["check"], D["check_gap"], D["at_lower"], D["at_upper"]), flush=True)
    for k, kw in SPAN.items():
        if k in D["methods"] and k not in names or names and k not in names and "SpanCut" not in names:
            continue
        t = time.perf_counter(); r = spancut(op, b, mu, l, u, tols=TOLS, maxsteps=cap // 2, **kw)
        h = [(c, (U - Fs) / Fs) for c, _, U, _ in r.hist]; g = [(c, (U - L) / U) for c, _, U, L in r.hist]
        D["methods"][k] = dict(true=first(h), gap=first(g), sec=time.perf_counter() - t, best=h[-1][1], err=short(h), cert=short(g))
    for k, (fun, kw) in METHODS.items():
        if k in D["methods"] and k not in names or names and k not in names:
            continue
        kw = dict(kw)
        if kw.get("mus") == "path":
            kw["mus"] = [m for m in 10.0 ** -np.arange(0, 8) if m > 1.01 * mu]
        R = rv.Run(op, b, mu, l, u, Fs, cap=cap); t = time.perf_counter(); note = ""
        try:
            with np.errstate(all="raise", under="ignore"):
                fun(R, **kw)
        except rv.Done:
            pass
        except (FloatingPointError, np.linalg.LinAlgError, ValueError) as e:
            note = repr(e)
        D["methods"][k] = dict(true=first(R.err), gap=first(R.gap), sec=time.perf_counter() - t, best=R.best, used=R.cnt, note=note, err=short(R.err), cert=short(R.gap))
        json.dump(D, open(f, "w"))
    for k, d in D["methods"].items():
        if not names or k in names:
            print("%-26s true %-20s gap %-20s best %.0e %5.1f s %s" % (k, d["true"], d["gap"], d["best"], d["sec"], d.get("note", "")), flush=True)
    json.dump(D, open(f, "w"))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
