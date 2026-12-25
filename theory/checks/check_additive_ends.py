"""End indices of the chain in proposition additive (a=alpha_i, b=alpha_{N+1}, r=rho to the neighbour in the chain, w=rho'^2/(1-b) with rho'=rho_{M,N+1}).
Largest value of loss minus budget on fine grids (each loss is convex and increasing in r and w, so the extreme values of r and w are used, and a grid in rho'):
first index  c0 = max 1-sqrt((1-a-r)/2) - 1.1a - r/4,            0<=r<=min(sqrt(a(1-a)),1-a)
last index   c1 = max 1-sqrt(1-a-(r+w)/2) - 1.1a - r/4 - 1.6b,   r^2+rho'^2<=a(1-a), rho'^2<=min(ab,(1-a)(1-b)), 2(1-a)-r-w>=0
single index c2 = max 1-sqrt((1-a-w)/2) - 1.6a - 1.6b ."""
import numpy as np
S = lambda x: np.sqrt(np.maximum(x, 0))
a = np.unique(np.r_[np.linspace(0, .625, 200001), np.logspace(-9, -1, 20001), .5]); r = np.minimum(S(a * (1 - a)), 1 - a); f = lambda a, r: 1 - S((1 - a - r) / 2) - 1.1 * a - r / 4
v = np.maximum(f(a, r), f(a, 0)); print("c0 = %.5f at a=%.4f; without a in [.45,.55]: %.5f" % (v.max(), a[v.argmax()], v[abs(a - .5) > .05].max()))
A = np.unique(np.r_[np.linspace(0, .625, 301), np.logspace(-8, -1, 120), .5]); B = np.unique(np.r_[np.linspace(0, .625, 301), np.logspace(-8, -1, 120)]); m1 = m2 = (-9,)
for x in np.linspace(0, 1, 101):
    a, b = np.meshgrid(A, B, indexing='ij'); q = x * np.minimum(a * b, (1 - a) * (1 - b)); q = np.minimum(q, a * (1 - a)); w = q / (1 - b); r = S(a * (1 - a) - q); r = np.minimum(r, np.maximum(0, 2 * (1 - a) - w))
    for rr in (r, 0 * r):
        g = 1 - S(1 - a - (rr + w) / 2) - 1.1 * a - rr / 4 - 1.6 * b; i = np.unravel_index(g.argmax(), g.shape); m1 = max(m1, (g[i], a[i], b[i], rr[i], w[i]))
    g = 1 - S((1 - a - w) / 2) - 1.6 * a - 1.6 * b; i = np.unravel_index(g.argmax(), g.shape); m2 = max(m2, (g[i], a[i], b[i], w[i]))
print("c1 = %.5f at a=%.4f b=%.4f r=%.4f w=%.4f" % m1); print("c2 = %.5f at a=%.4f b=%.4f w=%.4f" % m2)
