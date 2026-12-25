"""Does the condition of Proposition `inexact` hold in the runs, and what does it cost to enforce it?
usage: python inner_accuracy.py problem mu target
For three tolerances of the model step: steps and inner iterations to a certified gap of 1e-6, and the largest quotient |s_t| / min(delta_{t-1} p_{t-1}^{-1/2}, delta_t p_t^{-1/2})
(the proposition needs a value below 1/7)."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import spancut.core as core
import spancut.fem as fem

name, mu, tk = sys.argv[1], float(sys.argv[2]), sys.argv[3]
op, b, mu, l, u = fem.make_problem(name, 32, 32, mu, tk, solver='lu', mass='lumped')
res, last, solve, G = [], [None], core.Model.solve, op.G              # a step may call the model solver several times; the product with G follows the last call


def recorded(self, *a, **k):
    r = solve(self, *a, **k)
    last[0] = float(np.linalg.norm(r[3]))
    return r


def product(x):
    res.append(last[0])
    return G(x)


core.Model.solve, op.G = recorded, product
for inner in (3e-2, 3e-3, 3e-4):
    res.clear()
    R = core.spancut(op, b, mu, l, u, tols=(1e-6,), maxsteps=300, inner=inner, track=True)
    tau = np.array([q[2] / np.sqrt(q[1]) for q in R.log])
    s = np.array(res)
    if len(s) != R.steps or len(tau) != R.steps - 1:
        raise SystemExit('unexpected number of model steps: %d %d %d' % (len(s), len(tau), R.steps))
    s = s[:-1]
    m = np.minimum(tau, np.r_[np.inf, tau[:-1]])
    print('%-13s mu=%g %-6s tolerance %g: steps %3d, inner iterations %4d, largest quotient %.3f, condition holds in %d of %d steps' % (
        name, mu, tk, inner, R.steps, R.newton, (s / m).max(), (s / m <= 1 / 7).sum(), len(tau)), flush=True)
