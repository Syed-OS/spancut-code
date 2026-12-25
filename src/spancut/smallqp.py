"""Small dense quadratic program on the unit simplex (interior point), used only by hull averaging."""
import numpy as np
import scipy.linalg as sla


def simplex_qp(Q, q, tol=1e-15, maxit=200):
    n = len(q)
    if n == 1:
        return np.ones(1)
    sc = np.abs(Q).max() + np.abs(q).max() + 1e-300
    Q, q = Q / sc, q / sc
    a, z, y = np.full(n, 1 / n), np.ones(n), 0.0
    step = lambda v, d: min(1.0, (-v[d < 0] / d[d < 0]).min()) if (d < 0).any() else 1.0
    for _ in range(maxit):
        rd, rp, m = -(Q @ a + q - z - y), 1 - a.sum(), a @ z / n
        if m < tol and np.abs(rd).max() < 1e-13:
            break
        try:
            c = sla.cho_factor(Q + np.diag(z / a) + 1e-16 * np.eye(n), check_finite=False)
        except sla.LinAlgError:
            break

        def direction(cz):
            h = sla.cho_solve(c, np.c_[rd + cz / a, np.ones(n)], check_finite=False)
            dy = (rp - h[:, 0].sum()) / h[:, 1].sum()
            da = h[:, 0] + dy * h[:, 1]
            return da, dy, (cz - z * da) / a
        da, dy, dz = direction(-a * z)
        al = min(step(a, da), step(z, dz))
        sg = ((a + al * da) @ (z + al * dz) / n / m) ** 3
        da, dy, dz = direction(sg * m - a * z - da * dz)
        al = min(1, .99 * step(a, da), .99 * step(z, dz))
        a, y, z = a + al * da, y + al * dy, z + al * dz
    a = np.maximum(a, 0)
    return a / a.sum()
