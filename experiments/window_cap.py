"""Storage limit K with a retained fraction of Ritz vectors, against fixed windows with the same storage.  The variant is not part of the package
(no gain); it is made here by two replacements in the source of core.py.   usage: python window_cap.py problem N mu target"""
import os
import sys
import types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import spancut.core as core
import spancut.fem as fem

src = open(core.__file__).read()
for a, b in (("window=0, thick=0, x0=None", "window=0, thick=0, maxvec=0, keep=0.5, x0=None"),
             ("        reset = window and regular and (t - 1) // (2 if prox or direction is not None else 1) % window == 0\n",
              "        reset = window and regular and (t - 1) // (2 if prox or direction is not None else 1) % window == 0\n        if maxvec and mem.k + 1 >= maxvec: reset, thick = True, max(int(keep * (maxvec - 3)), 0)\n")):
    assert src.count(a) == 1
    src = src.replace(a, b)
var = types.ModuleType('spancut.core_cap'); var.__package__ = 'spancut'; sys.modules[var.__name__] = var; exec(compile(src, 'core_cap', 'exec'), var.__dict__)

name, N, mu, tk = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
op, b, mu, l, u = fem.make_problem(name, N, N, mu, tk, solver='lu', mass='lumped')
run = lambda f=core.spancut, **kw: f(op, b, mu, l, u, tols=(1e-6,), maxsteps=300, **kw)
show = lambda R: '%d' % R.steps if R.gap <= 1e-6 * R.U else '>300'
print('%s %d^3 mu=%g %s: iterations for relative gap 1e-6; full memory %s' % (name, N, mu, tk, show(run())))
for K in (10, 16, 24, 32):
    w = K - 4; cap = [show(run(var.spancut, maxvec=K, keep=kp)) for kp in (.3, .5, .7, .85)]
    fix = ['%s (q=%d)' % (show(run(thick=q, window=K - 3 - q)), q) for q in (w // 3, w // 2, 2 * w // 3)]
    print('  K=%d  retained fraction .3/.5/.7/.85: %s   fixed window: %s' % (K, ' / '.join(cap), ', '.join(fix)), flush=True)
