"""Hard instance for thick restarts (theorem `memlow`): X = H = R^{q+4}, G = sigma I, q retained directions, a reset in every iteration.
1. builds h_0..h_N with h_n _|_ h_{n-1},...,h_{n-q-1}, h_n _|_ y*+Y_n (Newton's method, start: self-similar sequence),
2. checks all interpolation inequalities of the function r,
3. verifies the given trajectory in floating point arithmetic: the spaces are built from the residuals at the prescribed points, and the optimality conditions
   of every model step and every line search are checked there (the iterates are not computed; check_memlow.py runs the method itself with 110 digits).
   Small cone terms rho_i |x-x_i| are added to the pieces of r, so that rounding errors do not move the optimal points: a neighbour of the problem of the theorem.
Coordinates: x' = Gx, s^2 = mu/sigma^2 = 1/(P-1)."""
import numpy as np


def selfsimilar(q, s, h0, N):
    m, r, e = q + 2, 1 - 4 * s, 2 * s; g = np.sqrt(1 - m * h0 ** 2); I = np.eye(m + 1); f = np.r_[np.full(m, h0), g]
    Q = np.zeros((m + 1, m + 1)); Q[:, :m - 1] = I[:, 1:m]
    n2 = h0 ** 2 + g ** 2; Q[0, m - 1] = -1 + 2 * h0 ** 2 / n2; Q[m, m - 1] = 2 * h0 * g / n2
    Q[:, m] = (f - h0 * Q[:, :m].sum(1)) / g
    assert np.allclose(Q.T @ Q, I) and np.allclose(Q @ f, f)
    H = [I[0]]
    for _ in range(N): H.append(r * Q @ H[-1])
    tail = e * np.linalg.solve(I - r * Q, r * Q @ H[-1])                       # Y_{N+1}
    pad = lambda A: np.c_[np.atleast_2d(A), np.zeros(len(np.atleast_2d(A)))]     # last coordinate: direction of y*
    return pad(np.array(H)), pad(tail)[0], pad(f)[0], e, r


def solve_h(H, tail, e, M, q):
    N, d = len(H) - 1, H.shape[1]; yh = np.eye(d)[-1]
    for it in range(30):
        Y = tail + e * np.cumsum(H[::-1], 0)[::-1]; R, J = [], []
        for n in range(N + 1):
            for j in range(1, min(n, q + 1) + 1):
                R.append(H[n] @ H[n - j]); row = np.zeros((N + 1, d)); row[n] += H[n - j]; row[n - j] += H[n]; J.append(row.ravel())
            R.append(H[n] @ yh + H[n] @ Y[n] / M); row = np.zeros((N + 1, d)); row[n] += yh + Y[n] / M; row[n:] += e * H[n] / M; J.append(row.ravel())
        R = np.array(R)
        if np.abs(R).max() < 1e-16: break
        H = H - np.linalg.lstsq(np.array(J), R, rcond=1e-14)[0].reshape(H.shape)
    Y = tail + e * np.cumsum(H[::-1], 0)[::-1]
    return H, Y, np.abs(R).max()


def main(q, P, N, M, h0=None):
    s = 1 / np.sqrt(P - 1); h0 = h0 or 0.3 * s; H, tail, f, e, r = selfsimilar(q, s, h0, N); d = H.shape[1]
    H, Y, res = solve_h(H, tail, e, M, q); X = Y - H; ys = M * np.eye(d)[-1]
    z = np.array([-(1 + s ** 2) * (Y[n] @ H[n - 1]) / (f @ H[n - 1]) for n in range(1, N + 1)]); z = np.r_[z[0] / r, z]
    # points, slopes and values of phi = r - tilt - s^2/2|x|^2
    pts = np.r_[X, Y]; sl = np.r_[-Y - s ** 2 * X, z[:, None] * f]; val = .5 * (pts * sl).sum(1)
    D = val[:, None] - (val[None] + pts @ sl.T - (pts * sl).sum(1)[None]); off = D[~np.eye(len(D), dtype=bool)]
    rel = D / (np.sqrt(np.outer(np.r_[r ** np.arange(N + 1), r ** np.arange(N + 1)] ** 2, np.r_[r ** np.arange(N + 1), r ** np.arange(N + 1)] ** 2)))
    print('q=%d P=%g N=%d M=%g: equations %.1e, values > 0: %s, smallest interpolation margin %.2e (relative %.2e s^2)'
          % (q, P, N, M, res, bool(val.min() > 0), off.min(), rel[~np.eye(len(D), dtype=bool)].min() / s ** 2))
    assert val.min() > 0 and off.min() > 0
    # phi(x) = max(0, max_i val_i + <sl_i, x-pts_i> + rho_i |x-pts_i|): cone points, so that rounding errors do not move the iterates
    dist = np.linalg.norm(pts[:, None] - pts[None], axis=2) + np.eye(len(pts)); rho = .5 * np.where(np.eye(len(pts)) > 0, np.inf, D / dist).min(0)
    rho = np.minimum(rho, .5 * val / np.linalg.norm(pts, axis=1))
    # run of the algorithm in floating point arithmetic with bases from its own residuals.  y_t, G xh_{t+1}-b, v_{t+1} are linearly dependent in this
    # instance; directions at rounding level are dropped (with them, that is for perturbed G or b, the method leaves the slow trajectory)
    res_ = lambda x: x + ys                                              # Gx - b
    xh = Y[0]; basis, vs, gaps, wm, wl = [res_(xh)], [], [], 0., 0.
    for t in range(N + 1):
        B = np.linalg.qr(np.array([u / np.linalg.norm(u) for u in basis]).T)[0]; k = B.shape[1]
        w = res_(X[t]); y = B @ (B.T @ w)
        # X_t minimizes 1/2|P_S(Gx-b)|^2 + r(x) iff the vector -G'y + y* - s^2 X_t - sl_t has norm <= rho_t
        wm = max(wm, np.linalg.norm(-y + ys - s ** 2 * X[t] - sl[t]) / rho[t])
        rx = lambda x, v_: -ys @ x + .5 * s ** 2 * x @ x + v_
        gaps.append(.5 * res_(xh) @ res_(xh) + rx(xh, val[N + 1 + t]) - .5 * y @ y - rx(X[t], val[t]))
        v = w - y; v -= B @ (B.T @ v)
        if t == N: break
        # line search from xh = Y_t to X_t: the minimizer is Y_{t+1} iff both one-sided derivatives of F there are >= 0
        k1 = N + 2 + t; xn = Y[t + 1]
        for dx in (X[t] - Y[t], Y[t] - X[t]):
            der = res_(xn) @ dx - ys @ dx + s ** 2 * xn @ dx; wl = max(wl, (-der - sl[k1] @ dx) / (rho[k1] * np.linalg.norm(dx)))
        xh = xn; vs.append(v / np.linalg.norm(v)); basis = [y, res_(xh), vs[-1]] + vs[-1 - q:-1]
        U, S_, _ = np.linalg.svd(np.array([u / np.linalg.norm(u) for u in basis]).T, full_matrices=False); basis = list((U[:, S_ > 1e-7]).T); dim = len(basis)
    print('   optimality of the prescribed iterates (has to be <= 1): model step %.1e, line search %.1e; dim S <= %d of %d; g_{N+1}/g_1 = %.4e, (1-4s)^{2N} = %.4e'
          % (wm, wl, dim, d, gaps[-1] / gaps[0], r ** (2 * N)))
    assert wm <= 1 and wl <= 1 and gaps[-1] / gaps[0] >= .99 * r ** (2 * N)
    return gaps


if __name__ == '__main__':
    for q in (0, 1, 2, 5, 10): main(q, 1 + 400 * (q + 2) ** 2, 40, 100.)
    main(0, 1e4, 150, 100.); main(3, 1e6, 100, 100.)
