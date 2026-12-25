"""Constant 16 in Corollary `opt`.  Lower bound for any deterministic method with N adjoint products:
eps >= sup_tau tau/(1+tau) T_N((kappa+1+tau)/(kappa-1-tau))^-2.  Algorithm 1 needs N' with  N' >= 2N + 1/2 + (1 + sqrt(1 + 8 kappa))/4 log 1/eps   or
N' >= N + log(1/eps)/log(kappa/(kappa-1)).  Prints the largest N'/N over a grid of kappa and N (claim: at most 16)."""
import numpy as np
worst = (0,)
for N in [1, 2, 3, 4, 5, 7, 10, 20, 50, 100, 1000, 10000]:
    for kap in 1 + np.logspace(-8, 12, 801):
        t = (kap - 1) * np.r_[np.logspace(-14, 0, 600, endpoint=False), 1 - np.logspace(-6, -.3, 60)]; s = np.sqrt((1 + t) / kap); a = 2 * np.arctanh(np.minimum(s, 1 - 1e-16)); lc = N * a + np.log1p(np.exp(-2 * N * a)) - np.log(2)
        le = np.min(np.log1p(t) - np.log(t) + 2 * lc)
        n1 = np.ceil(2 * N + .5 + (1 + np.sqrt(1 + 8 * kap)) / 4 * le); n2 = N + np.ceil(le / -np.log1p(-1 / kap)); r = min(n1, n2) / N
        if r > worst[0]: worst = (r, N, kap, n1, n2)
print("largest N'/N = %.3f at N=%d kappa=%.4g (counts %d, %d)" % worst)
