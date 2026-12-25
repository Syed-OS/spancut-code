"""Compiled time stepping: all time steps of one forward or adjoint sweep, each solved by conjugate gradients with a DILU
preconditioner (the splitting that the Newton solvers in newton.py use inside their sweeps).  The matrix may differ from step to
step.  Symmetric positive definite matrices and a diagonal (lumped) mass matrix in the time derivative only."""
import numpy as np
import numba as nb
from .newton import _dinv


@nb.njit(cache=True)                        # no fastmath: see newton.py
def _all_steps(nt, ip, ix, a, dg, dinv, e, F, last, tol, back, maxit):
    """A_k x_k = F_k + e x_{k-1} (k+1 if back); F has one row only if `last` (right-hand side of the first solved step).
    Returns the states and the number of iterations, negative if a step did not converge."""
    N = dinv.shape[1]
    X = np.empty((nt, N))
    f, r, z, p, h = np.empty(N), np.empty(N), np.empty(N), np.empty(N), np.empty(N)
    its = 0
    for s in range(nt):
        k = nt - 1 - s if back else s
        d = -1 if back else 1
        ak, di = a[k if a.shape[0] > 1 else 0], dinv[k if a.shape[0] > 1 else 0]
        x = X[k]
        for i in range(N):
            t = 0.0
            if not last:
                t = F[k, i]
            elif s == 0:
                t = F[0, i]
            if s > 0:
                t += e[i] * X[k - d, i]
            f[i] = t
            x[i] = 0.0 if s == 0 else X[k - d, i] if s == 1 else 2 * X[k - d, i] - X[k - 2 * d, i]
        nf = rr = 0.0
        for i in range(N):
            t = f[i]
            for q in range(ip[i], ip[i + 1]):
                t -= ak[q] * x[ix[q]]
            r[i] = t
            nf += f[i] * f[i]
            rr += t * t
        if nf < 1e-280:                                                # zero right-hand side (squares below this value underflow)
            for i in range(N):
                x[i] = 0.0
            continue
        goal = tol * tol * nf
        rz = 0.0
        it = 0
        while rr > goal and it < maxit:
            for i in range(N):
                t = r[i]
                for q in range(ip[i], dg[i]):
                    t -= ak[q] * z[ix[q]]
                z[i] = t * di[i]
            rn = 0.0
            for i in range(N - 1, -1, -1):
                t = 0.0
                for q in range(dg[i] + 1, ip[i + 1]):
                    t += ak[q] * z[ix[q]]
                z[i] -= di[i] * t
                rn += r[i] * z[i]
            if it == 0:
                for i in range(N):
                    p[i] = z[i]
            else:
                be = rn / rz
                for i in range(N):
                    p[i] = z[i] + be * p[i]
            rz = rn
            ph = 0.0
            for i in range(N):
                t = 0.0
                for q in range(ip[i], ip[i + 1]):
                    t += ak[q] * p[ix[q]]
                h[i] = t
                ph += t * p[i]
            al = rz / ph
            rr = 0.0
            for i in range(N):
                x[i] += al * p[i]
                r[i] -= al * h[i]
                rr += r[i] * r[i]
            it += 1
        its += it
        if rr > goal:
            return X, -1
    return X, its


class Steps:
    """solver object of ControlOp for solver='dilu': data[k] are the entries of A_k on the pattern of A (one row: constant matrix)"""

    def __init__(s, A, data, e, nt, tol):
        s.tol, s.cycles, s.nt, s.e, s.data = tol, 0, nt, np.ascontiguousarray(e), data
        s.ip, s.ix = A.indptr, A.indices.astype(np.uint32)              # unsigned: no test for negative indices
        s.dg = np.array([A.indptr[i] + np.searchsorted(A.indices[A.indptr[i]:A.indptr[i + 1]], i) for i in range(A.shape[0])], np.int32)
        z = np.zeros((1, A.shape[0]))
        s.dinv = np.vstack([_dinv(s.ip, A.indices, data[k:k + 1], s.dg, z, 1) for k in range(len(data))])

    def sweep(s, F, back):
        X, its = _all_steps(s.nt, s.ip, s.ix, s.data, s.dg, s.dinv, s.e, F if F.ndim == 2 else F[None], F.ndim == 1, s.tol, back, 1000)
        if its < 0:
            raise RuntimeError('a time step did not converge')
        s.cycles += its
        return X
