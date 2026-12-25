"""Tests that led to the rule for the proximal steps (separate implementation, dense algebra; the package has only the final rule).
A rule is 0 (no proximal steps), d C (dual proximal term, weight C sqrt(p)), p C or P C (primal proximal term, weight mu C sqrt(p) or
mu C p in every step; with the suffix a in every second step), or L_C_LO_UP_DN[_M]: first weight mu C sqrt(p), multiplied by UP if the
exact step length was below LO and by DN if it was above 1, and a step without the term in every M-th iteration.
usage: prox_rules.py OUT I:RULE [I:RULE ...]      (I = number of the problem in compare.py)"""

import os, sys, json, numpy as np, scipy.linalg as sla

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
from spancut import core
from compare import problem


def newton(P, gb, c0, kap, mu, eta, xh, l, u, c, tol):
    m = mu + eta

    def ev(c):
        q = c @ P
        if eta:
            q = q - eta * xh
        x = np.clip(-q / m, l, u)
        v = 0.5 * (1 + kap) * c @ c + c @ (gb - kap * c0) - (q @ x + 0.5 * m * x @ x)
        return v, (1 + kap) * c + gb - kap * c0 - P @ x, x

    v, g, x = ev(c)
    n = 0
    for _ in range(60):
        if np.linalg.norm(g) <= tol:
            break
        a = (x > l) & (x < u)
        Pa = P[:, a]
        H = (1 + kap) * np.eye(len(c)) + Pa @ Pa.T / m
        d = -sla.solve(H, g, assume_a="pos")
        s = 1.0
        n += 1
        while True:
            w = ev(c + s * d)
            if w[0] <= v + 1e-4 * s * (g @ d) or s < 1e-10:
                break
            s /= 2
        c = c + s * d
        v, g, x = w
    return c, x, g


def run(op, b, mu, l, u, Fs, rule, tol=1e-6, cap=600, T=(1e-2, 1e-4, 1e-6)):
    kind = rule[0]
    q = rule.split("_")
    cc = float(q[1]) if kind in "LM" else float(rule.strip("a")[1:] or 0)
    alt = rule.endswith("a")
    mm = int(q[5]) if len(q) > 5 else 0
    et = None
    E = []
    erp = 0.8
    M = getattr(op, "M", lambda v: v)
    mem = core.Memory(op)
    x = np.clip(np.zeros(op.n), l, u)
    r = (op.G(x) if x.any() else 0) - b
    xh, rh = x, r
    mem.add(r)
    cnt = 1
    U = 0.5 * r @ M(r) + 0.5 * mu * x @ x
    L = -np.inf
    w = np.zeros(1)
    cl = np.zeros(1)
    hist = []
    K = np.zeros((0, 0))
    t = 0
    while cnt < cap:
        t += 1
        P = mem.P[: mem.k]
        gb = mem.coef(b)
        gap = U - L if np.isfinite(L) else 0.01 * U
        tl = max(0.03 * np.sqrt(2 * max(gap, 1e-16)), 1e-13)
        pad = lambda c: np.r_[c, np.zeros(mem.k - len(c))]
        K = P @ P.T / mu if K.size == 0 else np.block([[K, (P[:-1] @ P[-1] / mu)[:, None]], [P[-1] @ P[:-1].T / mu, P[-1] @ P[-1] / mu]])
        cl, xl, g = newton(P, gb, 0 * gb, 0.0, mu, 0.0, None, l, u, pad(cl), tl)
        Lt = -(0.5 * cl @ cl + cl @ gb - ((cl @ P) @ xl + 0.5 * mu * xl @ xl))
        L = max(L, Lt)
        p = np.linalg.cholesky(np.eye(mem.k) + K)[-1, -1] ** 2 if mem.k > 1 else 1.0
        plain = kind == "0" or mem.k == 1 or (alt and t % 2 == 1) or (mm and t % mm == 1)
        if plain:
            x = xl
            w = cl
        elif kind == "d":
            w, x, g = newton(P, gb, pad(w), cc * np.sqrt(p), mu, 0.0, None, l, u, pad(w), tl)
        elif kind in "LM":
            if et is None:
                et = mu * cc * np.sqrt(p)
            else:
                lo, up, dn = map(float, q[2:5])
                et = et * up if er < lo else (et * dn if er > 1 else et)
            et = min(max(et, 1e-3 * mu), mu * p)
            if kind == "M" and et < 0.05 * mu:
                x = xl
            else:
                w, x, g = newton(P, gb, 0 * gb, 0.0, mu, et, xh, l, u, pad(cl), tl)
        else:
            w, x, g = newton(P, gb, 0 * gb, 0.0, mu, mu * cc * (np.sqrt(p) if kind == "p" else p), xh, l, u, pad(cl), tl)
        hist.append((cnt, U, L))
        if (U - L) / U <= tol:
            break
        rn = op.G(x) - b
        cnt += 1
        dx, dr = x - xh, rn - rh
        Md = M(dr)
        den = dr @ Md + mu * dx @ dx
        er = -(rh @ Md + mu * xh @ dx) / den if den > 0 else 0
        e = min(1, max(0, er))
        er = er if not plain or et is None else erp
        erp = er
        E.append((round(float(er), 2), float("%.2g" % ((et or 0) / mu))))
        run.E = E
        xh = xh + e * dx
        rh = rh + e * dr
        U = min(U, 0.5 * rh @ M(rh) + 0.5 * mu * xh @ xh)
        hist.append((cnt, U, L))
        if (U - L) / U <= tol:
            break
        if mem.add(rn) == 0:
            break
        cnt += 1
    f = lambda e: [next((h[0] for h in hist if e(h) <= t), None) for t in T]
    return dict(true=f(lambda h: (h[1] - Fs) / Fs), gap=f(lambda h: (h[1] - h[2]) / h[1]))


if __name__ == "__main__":
    out = sys.argv[1]
    for a in sys.argv[2:]:
        i, k = a.split(":")
        name, (op, b, mu, l, u) = problem(int(i))
        d = json.load(open(HERE + "/../../results/rivals/" + name.replace(" ", "_") + ".json"))
        Fs = d["Fstar"]
        z = run(op, b, mu, l, u, Fs, k)
        open(out, "a").write(json.dumps(dict(problem=name, rule=k, **z, E=run.E[:3] + run.E[3::8])) + "\n")
