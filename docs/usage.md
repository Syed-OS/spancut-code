# Using the package

    pip install .            # needs numpy and scipy only
    python examples/quickstart.py

## The problem

`spancut` solves `min F(x) = 1/2 |Gx - b|^2 + r(x)` with `r(x) = mu/2 |x|^2 + <lin, x> + beta |x|_1` on the box `l <= x <= u`, `mu > 0`.

## The operator

Any object with

| attribute | meaning |
|---|---|
| `n`, `m` | dimensions of `x` and `b` |
| `G(x)`, `Gt(y)` | the product and the adjoint product (one forward, one adjoint solve) |
| `cnt` | number of products so far; increase it in `G` and `Gt` |
| `M(y)` | optional: mass matrix of the observation space, `<Gx, y>_M = x . Gt(y)` |

The Euclidean product of `x` has to be the inner product of the control space; scale the unknowns with the square root of the (lumped) mass matrix.
`Gt` has to be the adjoint of the discrete `G` (discretize, then transpose). The certificate is only as good as the two products; Theorem `cert` of the paper has a bound for inexact ones.

## The call

    R = spancut(op, b, mu, l, u, tols=(1e-6,), window=0, thick=0, x0=None, mem=None, r=None)

| argument | meaning |
|---|---|
| `tols` | relative gaps `(U - L)/U` at which products and time are recorded; the solver stops at the smallest |
| `window=m`, `thick=q` | every `m` iterations the memory is cut to three vectors and `q` Ritz vectors; default: keep everything |
| `x0` | starting point inside the bounds |
| `mem` | a `Memory` from an earlier problem with the same `op`; `b`, `mu`, `l`, `u` may differ |
| `r` | a `Box(mu, l, u, lin, beta)` instead of `mu, l, u` |
| `maxsteps` | limit for the number of iterations |
| `prox` | `True`: a proximal term in every other iteration, with a weight controlled by the line search. Recommended: it needs up to three times fewer products if the unconverged controls sit at their bounds (boundary control), and about the same number otherwise. The guarantee holds with half the number of iterations (Corollary `extra`). `window` then counts pairs of iterations |
| `direction` | function `(g, x) -> vector of length m`, for example a preconditioner applied to the dual gradient `g`; used in every other iteration in place of the residual. The certificate stays valid and the guarantee holds with half the number of iterations, whatever the function returns (Corollary `extra`) |

Result: `R.x`; `R.U = F(x)` and the lower bound `R.L`; `R.gap`; `R.y`, the dual vector which proves `R.L`; `R.solves`, the number of products; `R.hist`, a list of
`(products, seconds, U, L)`; `R.marks`, a list of `(tol, products, seconds)`; `R.mem`, the memory for the next problem.

## Choosing the memory

Full memory needs one vector of length `m` and one of length `n` per iteration (three if there is a mass matrix) and the fewest products. If the memory is limited, take `thick` at least as large as the number of large singular values
that one expects. On three parabolic problems with a fixed storage of K vectors the best split was about two thirds for `thick` and one third for `window` (`results/window_cap.txt`). The bound for `q` Ritz vectors contains `sigma_{q+1}`, not `sigma_1`. With `thick=0` there is no protection against large singular values other than the vectors of the current window.

## Limits

- `mu > 0` is needed by the solver. For `mu = 0` use the regularized sequence of Theorem `zero`.
- The model step solves a dense problem of the size of the memory by a semismooth Newton method; for cheap products (small dense matrices) it dominates the time.
- `fem.py`, `newton.py` and `rivals.py` are the test problems and the methods for comparison of the paper. They need dolfinx, petsc4py, pyamg or numba and are not a supported interface.
