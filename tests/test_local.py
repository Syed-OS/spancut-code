"""Proposition `local`: near the solution an additional direction reduces the dual error like an inexact Newton step of the same quality."""
import numpy as np
import pytest


def clip_problem(rng, m, n, mu, kinks):
    """box problem with known dual solution y*; `kinks` components of -G'y*/mu are equal to a bound"""
    G = rng.standard_normal((m, n)) * np.geomspace(1, .1, n)
    y = rng.standard_normal(m)
    q = -G.T @ y / mu
    l, u = np.full(n, -np.quantile(abs(q), .6)), np.full(n, np.quantile(abs(q), .6))
    u[:kinks], l[:kinks] = np.where(q[:kinks] > 0, q[:kinks], u[:kinks]), np.where(q[:kinks] > 0, l[:kinks], q[:kinks])
    b = G @ np.clip(q, l, u) - y                                         # gradient G x(y) - b - y vanishes at y
    return G, b, l, u, y, q


@pytest.mark.parametrize('kinks', [0, 3])
@pytest.mark.parametrize('seed', range(4))
def test_local_rate(seed, kinks):
    rng = np.random.default_rng(seed)
    m, n, mu = 12, 20, .3
    G, b, l, u, ys, q = clip_problem(rng, m, n, mu, kinks)
    x = lambda y: np.clip(-G.T @ y / mu, l, u)                           # noqa: E731
    A = lambda chi: np.eye(m) + (G * chi) @ G.T / mu                     # noqa: E731
    strict = (q > l + 1e-12) & (q < u - 1e-12)
    A0, A1 = A(strict), A((q >= l - 1e-12) & (q <= u + 1e-12))
    omega = np.linalg.eigvals(np.linalg.solve(A0, A1)).real.max()
    assert 1 - 1e-12 <= omega <= 1 + np.linalg.norm(G, 2) ** 2 / mu
    away = np.concatenate([abs(q - l), abs(q - u)])
    r0 = .5 * away[away > 1e-9].min() * mu / np.linalg.norm(G, axis=0).max()
    radius = r0 / np.sqrt(np.linalg.norm(A1, 2))
    D = lambda y: -.5 * y @ y - y @ b + .5 * mu * x(y) @ x(y) + (G.T @ y) @ x(y)          # noqa: E731
    for _ in range(20):
        e = rng.standard_normal(m)
        e *= radius / np.linalg.norm(e)
        yt = ys + e
        At = A((x(yt) > l) & (x(yt) < u))
        g = G @ x(yt) - b - yt
        nt = np.linalg.solve(At, g)
        assert np.allclose(nt, -e, atol=1e-9 * max(1, np.linalg.norm(e)))                   # Newton's method finds y* in one step
        assert abs(D(ys) - D(yt) - .5 * e @ At @ e) <= 1e-9 * abs(D(ys)) + 1e-12
        S = np.linalg.qr(np.c_[yt, nt + .3 * np.linalg.norm(nt) * rng.standard_normal(m) / np.sqrt(m), rng.standard_normal((m, 2))])[0]
        c = np.linalg.solve(S.T @ At @ S, S.T @ At @ nt)
        eta2 = (S @ c - nt) @ At @ (S @ c - nt) / (nt @ At @ nt)
        d = np.zeros(S.shape[1]) + S.T @ yt                              # maximize D over S by semismooth Newton steps with step control
        for _ in range(100):
            y = S @ d
            gr = S.T @ (G @ x(y) - b - y)
            if np.linalg.norm(gr) < 1e-13:
                break
            H = S.T @ A((x(y) > l) & (x(y) < u)) @ S
            p, a = np.linalg.solve(H, gr), 1.
            while D(S @ (d + a * p)) < D(y) and a > 1e-10:
                a /= 2
            d = d + a * p
        left, right = D(ys) - D(S @ d), eta2 * .5 * e @ At @ e
        noise = 1e-13 * (1 + abs(D(ys)))
        assert left <= omega * right + noise
        if not kinks:
            assert abs(left - right) <= 1e-6 * right + noise


@pytest.mark.parametrize('seed', range(5))
def test_quality_of_coarse_direction(seed):
    """eta <= |A(y) - C^{-1}| for a direction C s, and the formula of the two-level operator for an isometry Q"""
    rng = np.random.default_rng(seed)
    m, k, n, mu = 15, 6, 18, .2
    for _ in range(50):
        G, Gc = rng.standard_normal((m, n)), rng.standard_normal((k, 7))
        A = np.eye(m) + (G * rng.integers(0, 2, n)) @ G.T / mu
        Kc = (Gc * rng.random(7)) @ Gc.T / mu
        Q = np.linalg.qr(rng.standard_normal((m, k)))[0]
        C = np.eye(m) + Q @ (np.linalg.inv(np.eye(k) + Kc) - np.eye(k)) @ Q.T
        assert np.allclose(np.linalg.inv(C), np.eye(m) + Q @ Kc @ Q.T)
        s = rng.standard_normal(m)
        nt = np.linalg.solve(A, s)
        d = C @ s - nt
        assert np.sqrt(d @ A @ d / (nt @ A @ nt)) <= np.linalg.norm(A - np.linalg.inv(C), 2) * (1 + 1e-10)
