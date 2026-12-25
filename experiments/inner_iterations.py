"""Newton iterations in the model step (Section 'The model step').   usage: python inner_iterations.py problem mu target"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import spancut.core as core
import spancut.fem as fem

name, mu, tk = sys.argv[1], float(sys.argv[2]), sys.argv[3]
op, b, mu, l, u = fem.make_problem(name, 32, 32, mu, tk, solver='lu', mass='lumped')
per, solve = [], core.Model.solve


def counted(self, *a, **k):
    n = self.newton
    r = solve(self, *a, **k)
    per.append(self.newton - n)
    return r


core.Model.solve = counted
for kw in ({}, dict(thick=10, window=5)):
    per.clear()
    R = core.spancut(op, b, mu, l, u, tols=(1e-6,), maxsteps=300, **kw)
    print('%-13s mu=%g %-6s %-14s steps %3d  inner iterations per step %5.2f, largest %2d%s' % (
        name, mu, tk, 'full memory' if not kw else 'q=10, m=5', R.steps, R.newton / R.steps, max(per), '' if R.gap <= 1e-6 * R.U else '  (not converged)'), flush=True)
