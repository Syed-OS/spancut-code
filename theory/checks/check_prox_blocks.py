"""Theorem prox for all k (block argument).  Numbers game for the proof: given sigma_t in [0,1] with sum m_t <= 2k+1/2, m_t = 1-(sigma_t+sigma_{t-1})/2,
blocks with sum m <= vk/32, u_t backwards from 1/16 in every block.  Checks: 0<=u_t<=1/8; M-1 <= 32(4k+1)/vk; second bracket >= 0 (exact minimization over d_{t-1}, d_t); first bracket <= 0;
sum beta_t - (M-1) log 2 >= (N(1-17/sqrt(vk))-131k-2)/vk - 1/11."""
import sys, numpy as np
g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); w = dict(u=np.inf, M=np.inf, first=np.inf, second=np.inf, final=np.inf)
for T in range(int(sys.argv[2]) if len(sys.argv) > 2 else 40):
    vk = 10 ** g.uniform(5.2, 5.8); P = 4 * vk ** 2; nu = vk ** -.5; N = int(vk * g.uniform(.2, 6)); k = int(vk * 10 ** g.uniform(-3, .3)) * int(g.random() < .9)
    s = np.ones(N + 1); mode = g.integers(3); q = min(k, N) if k else 0                                                          # sigma_t = 1-a_{t+1}-a_{t+2}, sum of a <= k
    a = np.zeros(N + 2)
    if q:
        if mode == 0: a[g.choice(N + 2, q, replace=False)] = 1.
        elif mode == 1: i = g.integers(0, max(1, N - 2 * q)); a[i:i + 2 * q] = .5
        else: a = np.minimum(1, g.random(N + 2) * 2 * q / (N + 2)); a *= min(1, k / a.sum())
    s = np.maximum(0, 1 - a[:-1] - a[1:])[:N]; sp = np.r_[0., s[:-1]]; m = 1 - .5 * (s + sp); assert m.sum() <= 2 * k + .5 + 1e-6
    G = .5 * (s + sp) * (1 - 1 / vk) * (1 - nu); R = 6 * nu + .5 * (1 - G) ** 2; cap = vk / 32; u = np.empty(N); up = np.empty(N); M = 0; t = 0; cs = np.r_[0., np.cumsum(m)]
    while t < N:
        e = max(t + 1, min(N, int(np.searchsorted(cs, cs[t] + cap, side="right")) - 1)); M += 1; x = 1 / 16
        for i in range(e - 1, t - 1, -1): up[i] = x; x = ((vk - 1.75) * x + R[i]) / (vk - 17 / 16); u[i] = x
        t = e
    b = G * (1 - u); be = b / vk; w["u"] = min(w["u"], 1 / 8 - u.max(), u.min()); w["M"] = min(w["M"], (32 * (4 * k + 1) / vk if k else 0) - (M - 1) + 1e-9)
    w["first"] = min(w["first"], np.min(2 / P * (1 - nu) * (1 - be) * (1 - u) * (s + (1 - be) * sp) - be ** 2) * vk ** 2)
    c1 = (1 - be) * vk / 2 - vk ** .5; c2 = vk / 2 + 1 - vk ** .5 - up
    w["second"] = min(w["second"], np.min(vk * (be + (1 - be) * u - up - b ** 2 / (4 * c1) - (1 - 2 * up) ** 2 / (4 * c2))))
    w["final"] = min(w["final"], be.sum() - (M - 1) * np.log(2) - ((N * (1 - 17 * nu) - 131 * k - 2) / vk - 1 / 11))
print("smallest slacks (>= 0 passes):", {a: float("%.3g" % b) for a, b in w.items()})
