"""Bang-bang control (mu = 0): certified gap of F against the number of iterations for the continuation scheme nu -> nu/4.
Under meas{|p*|<=s} <= C s the theory gives linear convergence.  Stops at a certified relative gap of 1e-8.  P1 elements.
usage: bangbang.py PROBLEM N TARGET [NT]      for example  ell2d_smoothcoef 64 rough  or  par_cyl 32 rough 32"""
import os, sys, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
from spancut import spancut, fem, Memory
name, N, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]; nt = int(sys.argv[4]) if len(sys.argv) > 4 else None; T0 = time.time()
op, b, _, l, u = fem.make_problem(name, N, nt, 1., kind, solver="lu")[:5]; w = (u - l) / 2; c = (u + l) / 2
b = b - op.G(c); l, u = -w, w; R2 = float(w @ w)                       # centred box
F0 = lambda x: .5 * (lambda r: r @ op.M(r))(op.G(x) - b)
x = np.zeros(op.n); mem = Memory(op); nu = 2 * F0(x) / (3.5 * R2) * 4; tot = 0; out = []
for J in range(24):
    r = spancut(op, b, nu, l, u, tols=(.5 * nu * R2,), relative=False, mem=mem, x0=x, maxsteps=500, inner=1e-3); x = r.x; tot += r.steps
    p = op.Gt(r.y); gap = F0(x) - (-.5 * r.y @ op.M(r.y) - r.y @ op.M(b) - w @ abs(p))        # D(y) for mu=0: support function of the box
    und = float(np.mean(abs(p) <= 2 * np.sqrt(2 * gap) * abs(p).max() / np.sqrt(r.y @ op.M(r.y)) + nu * w.max()))
    out.append(dict(nu=nu, steps=tot, stage=r.steps, gap=float(gap / F0(x)), bound=float(nu * R2 / F0(x)), undecided=und, bang=float(np.mean(abs(x) >= w * (1 - 1e-6)))))
    print(name, N, kind, "stage", J, "nu %.1e" % nu, "iterations", tot, "(+%d)" % r.steps, "gap %.2e bound %.2e undecided %.4f at bounds %.3f" % (out[-1]["gap"], out[-1]["bound"], und, out[-1]["bang"]), flush=True)
    d = os.path.join(os.path.dirname(__file__), "../../results/bangbang"); os.makedirs(d, exist_ok=True)      # written after every stage
    meas = {"%g" % t: float(np.mean(abs(p) <= t * abs(p).max())) for t in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5)}
    json.dump(dict(measure=meas, problem=name, N=N, target=kind, stages=out), open(os.path.join(d, "%s_%d_%s.json" % (name, N, kind)), "w"), indent=1)
    nu /= 4
    if time.time() - T0 > 60 or out[-1]["gap"] <= 1e-8: break
print("measure of |p*| <= s max|p*|:", meas)
