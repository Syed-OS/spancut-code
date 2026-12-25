"""Regularized logistic regression with random Fourier features of real data; the spectrum is the one of the data, nothing is enlarged.
f(w) = lam/2 |w|^2 + sum_i log(1+exp(-s_i <a_i,w>)), scaled to f(y) = 1/2|y|^2 + sum_i log(1+exp(-s_i <c_i,y>)) with c_i = a_i/sqrt(lam).
Data: the files digits.csv.gz (even against odd digits) and breast_cancer.csv that are part of the package scikit-learn (directory sklearn/datasets/data).
usage: logistic_real.py DATADIR      counts pairs of products with C and C' until f - min f <= 1e-8 (f(0) - min f), see logistic.py"""
import gzip, json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logistic import subspace, competitors


def data(d, name):
    if name == "digits": M = np.loadtxt(gzip.open(os.path.join(d, "digits.csv.gz"), "rt"), delimiter=","); X = M[:, :-1] / 16; s = np.where(M[:, -1] % 2 == 0, 1., -1.)
    else: M = np.loadtxt(os.path.join(d, "breast_cancer.csv"), delimiter=",", skiprows=1); X = M[:, :-1]; X = (X - X.mean(0)) / X.std(0); s = np.where(M[:, -1] > 0, 1., -1.)
    return X, s


if __name__ == "__main__":
    out = []
    for name in ("digits", "breast cancer"):
        X, s = data(sys.argv[1], name)
        for lam in (1e-1, 1e-2, 1e-3):
            rows = []
            for seed in range(3):
                g = np.random.default_rng(seed); n = 2000; W = g.standard_normal((X.shape[1], n)) * np.sqrt(2 / (X.shape[1] * X.var())); Z = np.sqrt(2 / n) * np.cos(X @ W + 2 * np.pi * g.random(n))
                C = Z * s[:, None] / np.sqrt(lam); f = lambda y, z: .5 * y @ y + np.sum(np.logaddexp(0, -z)); tol = 1e-8
                ev = 1 + np.linalg.svd(C, compute_uv=False) ** 2 / 4; fs, _ = subspace(C, f, 0, None, 400); row = {}
                row["subspace"], row["inner"] = subspace(C, f, tol, fs); row.update(competitors(C, f, tol, fs)); K = np.arange(len(ev))
                b = 2 * K + .5 + (1 + np.sqrt(1 + 8 * ev)) / 4 * np.log(2 / tol); row["bound"] = float(b.min()); row["k"] = int(b.argmin()); row["lam1"], row["lam11"], row["Pk"] = float(ev[0]), float(ev[10]), float(ev[row["k"]]); rows.append(row)
            med = {q: (float(np.median([r[q] for r in rows])) if all(r[q] is not None for r in rows) else None) for q in rows[0]}; out.append(dict(data=name, m=len(s), n=n, lam=lam, **med)); print(out[-1], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../results/logistic_real.json"), "w"), indent=1)
