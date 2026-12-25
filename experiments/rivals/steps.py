"""Step lengths of the line search on the eight problems with boundary control, without and with proximal steps, and the weights eta of the proximal steps
divided by e_t^2 = ||(I - Pi_t) G||^2, the smallest weight for which Proposition proxstep holds (certified gap 1e-6, full memory).
usage: steps.py PART PARTS        prints one line for each problem; all parts together: results/rivals/steps.txt"""
import os
import sys
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../src")]
from compare import PROBLEMS, problem  # noqa: E402
from spancut import core  # noqa: E402

step, weight = [], []
seg0, damp0, model0 = core.Box.segment, core.Box.damped, core.Model.__init__


def segment(s, *a):
    e = seg0(s, *a); step.append(min(1., max(0., e))); return e


def damped(s, eta, z):
    weight.append([eta, None]); return damp0(s, eta, z)


def model(s, mem, r, *a, **k):
    if weight and weight[-1][1] is None:
        weight[-1][1] = mem.k
    model0(s, mem, r, *a, **k)


core.Box.segment, core.Box.damped, core.Model.__init__ = segment, damped, model


def e2(op, mem, k):
    """largest eigenvalue of (I - Pi) G G* (I - Pi), Pi the projector onto the first k directions; symmetric in the inner product with the lumped mass, whose square root is used"""
    m = mem.mass(np.ones(op.m)) if mem.mass is not None else np.ones(op.m)
    d, V = np.sqrt(m), mem.V[:k]
    assert mem.mass is None or np.allclose(mem.mass(np.arange(op.m) * 1.), m * np.arange(op.m))      # diagonal
    P = lambda y: y - (V @ (m * y)) @ V
    f = lambda z: d * P(op.G(op.Gt(P(z / d))))
    return eigsh(LinearOperator((op.m, op.m), matvec=f, dtype=float), k=1, which="LA", tol=1e-3, return_eigenvectors=False)[0]


if __name__ == "__main__":
    part, parts = int(sys.argv[1]), int(sys.argv[2])
    ids = [i for i, p in enumerate(PROBLEMS) if p[0] == "par_bdry"]; assert len(ids) == 8
    for i in ids[part::parts]:
        name, (op, b, mu, l, u) = problem(i)
        step.clear(); r = core.spancut(op, b, mu, l, u, tols=(1e-6,)); a = np.array(step)
        step.clear(); weight.clear(); q = core.spancut(op, b, mu, l, u, tols=(1e-6,), prox=True); c = np.array(step)
        w = [weight[j] for j in sorted({0, len(weight) // 4, len(weight) // 2, 3 * len(weight) // 4, len(weight) - 1})]
        print("%-22s plain: %3d iterations, step < 0.2 in %.2f of them | proximal: %3d iterations, median step %.2f in proximal, %.2f in regular iterations | eta/mu %s, eta/e_t^2 %s"
              % (name, r.steps, np.mean(a < .2), q.steps, np.median(c[1::2]), np.median(c[::2]), ["%.3g" % (h / mu) for h, _ in w], ["%.2g" % (h / e2(op, q.mem, k)) for h, k in w]), flush=True)
