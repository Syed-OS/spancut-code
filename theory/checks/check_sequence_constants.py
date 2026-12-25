"""Corollary seq with the constants 5/2 and Theta: sequences of random box problems with one G, memory passed on.  Prints the smallest slack over all k of
2k + sum_i Theta_k^(i) log_+(g_1^(i)/eps_i) - sum_i max(0, N_i - 5/2), and the same for Theorem zero (stages nu -> nu/4, 2k + 5J + 3 sigma_{k+1}/sqrt(nu_J))."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, Memory
g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); worst = [np.inf, np.inf]; tot = 0


class Op:
    def __init__(s, A): s.A = A; s.m, s.n = A.shape; s.cnt = 0
    def G(s, x): s.cnt += 1; return s.A @ x
    def Gt(s, y): s.cnt += 1; return s.A.T @ y


for T in range(60):
    n = int(g.integers(15, 70)); s = (1 + np.arange(n)) ** (-g.choice([0, .5, 1, 2]) / 2.); kk = int(g.integers(0, 6)); s[:kk] *= 10 ** g.uniform(0, 3, kk); s = np.sort(s)[::-1]; K = np.arange(n)
    A = np.linalg.qr(g.standard_normal((n, n)))[0] * s @ np.linalg.qr(g.standard_normal((n, n)))[0].T; op = Op(A); mem = Memory(op); left, right = 0., 2. * K
    for i in range(6):
        mu = 10 ** g.uniform(-4, 0); w = 10 ** g.uniform(-1, 1); l, u = -w * g.random(n), w * g.random(n); b = A @ (g.standard_normal(n) * w) + .1 * g.standard_normal(n); x0 = np.clip(np.zeros(n), l, u)
        r = spancut(op, b, mu, l, u, tols=(1e-7,), mem=mem, x0=x0, inner=1e-8, maxsteps=300); F1 = .5 * np.sum((A @ x0 - b) ** 2) + .5 * mu * x0 @ x0; g1 = F1 - r.hist[0][3]; N = len(r.hist); eps = r.hist[-1][2] - r.hist[-1][3] if N < 2 else 1e-7 * r.hist[-1][2]
        left += max(0, N - 2.5); right = right + (1 + np.sqrt(9 + 8 * s ** 2 / mu)) / 4 * max(0, np.log(g1 / eps)); tot += N
    worst[0] = min(worst[0], np.min(right) - left)
    w = 1.; l, u = -np.ones(n), np.ones(n); R2 = float(n); b = A @ np.sign(g.standard_normal(n)) + .3 * g.standard_normal(n) * s[-1]; F0 = lambda x: .5 * np.sum((A @ x - b) ** 2); x = np.zeros(n); mem = Memory(op); nu = 2 * F0(x) / (3.5 * R2); cnt = 0
    for J in range(1, 13):
        r = spancut(op, b, nu, l, u, tols=(.5 * nu * R2,), relative=False, mem=mem, x0=x, inner=1e-8, maxsteps=500); x = r.x; cnt += len(r.hist); worst[1] = min(worst[1], np.min(2 * K + 5 * J + 3 * s / np.sqrt(nu)) - cnt); nu /= 4
print("iterations", tot, "smallest slack: sequences %.2f, stages %.2f (>= 0 passes)" % tuple(worst))
