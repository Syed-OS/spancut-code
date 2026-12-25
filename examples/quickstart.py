"""Quick start: deblurring with bounds.  Shows a plain solve, limited memory, an l1 term and a sequence of problems with one memory."""
import numpy as np
from spancut import spancut, Box, Memory


class Matrix:
    """The operator interface: n, m, a counter and the two products.  Replace the two products by a forward and an adjoint solve."""

    def __init__(self, A):
        self.A, self.cnt = A, 0
        self.m, self.n = A.shape

    def G(self, x):
        self.cnt += 1
        return self.A @ x

    def Gt(self, y):
        self.cnt += 1
        return self.A.T @ y


n = 400; t = np.linspace(0, 1, n)
A = np.exp(-(t[:, None] - t) ** 2 / (2 * 0.03 ** 2)); A /= A.sum(1, keepdims=True)
x_true = np.where((t > .2) & (t < .45), 1.0, 0.0) + np.where((t > .6) & (t < .8), 0.5, 0.0)
rng = np.random.default_rng(0); b = A @ x_true + 1e-3 * rng.normal(size=n); mu = 1e-5

# 1. bounds 0 <= x <= 1.  U >= F(x) and L <= min F are certified, whatever the spectrum of A is
op = Matrix(A); R = spancut(op, b, mu, 0.0, 1.0, tols=(1e-2, 1e-4, 1e-6))
print('full memory      : %3d products, F(x) = %.8e, relative gap %.1e, error %.3f' % (R.solves, R.U, R.gap / R.U, np.linalg.norm(R.x - x_true) / np.linalg.norm(x_true)))
for tol, products, seconds in R.marks:
    print('   gap %.0e after %d products' % (tol, products))

# 2. at most 6 + 6 + 4 stored vectors: a reset every 6 iterations, 6 Ritz vectors are kept
op = Matrix(A); R = spancut(op, b, mu, 0.0, 1.0, window=6, thick=6)
print('6 Ritz vectors   : %3d products, relative gap %.1e, vectors at the end %d' % (R.solves, R.gap / R.U, R.mem.k))

# 3. an additional term beta |x|_1
op = Matrix(A); R = spancut(op, b, mu, r=Box(mu, 0.0, 1.0, beta=1e-4))
print('with an l1 term  : %3d products, relative gap %.1e, %d zeros' % (R.solves, R.gap / R.U, int((R.x == 0).sum())))

# 4. several values of mu: the memory belongs to the operator only, so it is passed on
op = Matrix(A); mem = Memory(op); used = []
for mu_i in (1e-3, 1e-4, 1e-5, 1e-6):
    used.append(spancut(op, b, mu_i, 0.0, 1.0, mem=mem).solves)
alone = [spancut(Matrix(A), b, mu_i, 0.0, 1.0).solves for mu_i in (1e-3, 1e-4, 1e-5, 1e-6)]
print('four values of mu: products with common memory', used, ', separately', alone)
