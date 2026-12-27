# SpanCut

Code, results and formal proofs for the paper

> Syed Mahir Ahamed, *Certified subspace minimization for control-constrained problems: outlying singular values cost at most two iterations each*, 2026.

SpanCut solves

    min  1/2 |G x - b|^2 + r(x),      for example  r(x) = mu/2 |x|^2  with bounds  l <= x <= u,

when a product with `G` or its adjoint is expensive, for example the solution of a partial differential equation.

- **Certified.** Every iteration gives an upper and a lower bound for the optimal value. The solver stops when their gap is small enough, so no tolerance has to be guessed.
- **Insensitive to large singular values.** With `P_k = 1 + sigma_{k+1}^2 / mu`, full memory and exact model steps, the gap falls by the factor `eps` within `2k + 1/2 + (sqrt(P_k/2) + 1/2) log(1/eps)`
  iterations, for every `k`. So `k` very large singular values cost at most `2k` iterations, whatever their size. Neither `k` nor the spectrum has to be known.
- **No parameters to tune**, and an optional limit for the memory.

One iteration uses one product with `G` and one with its adjoint. The method pays if products are expensive. If the matrices of the discretization or a hierarchy of grids are available,
Newton methods are often faster (Table 5 of the paper, Table SM11 of the supplement).

## Install

    git clone https://github.com/Syed-OS/spancut-code
    cd spancut-code
    pip install .
    python examples/quickstart.py

The package needs Python 3.10 or later, numpy and scipy.

## Example

```python
import numpy as np
from spancut import spancut

class Matrix:                                  # any object with n, m, cnt, G and Gt
    def __init__(self, A):
        self.A, self.cnt = A, 0
        self.m, self.n = A.shape
    def G(self, x):                            # forward solve
        self.cnt += 1
        return self.A @ x
    def Gt(self, y):                           # adjoint solve
        self.cnt += 1
        return self.A.T @ y

rng = np.random.default_rng(0)
A, b = rng.normal(size=(200, 300)), rng.normal(size=200)
R = spancut(Matrix(A), b, 1e-2, -0.05, 0.05, tols=(1e-6,), prox=True)     # mu = 1e-2, |x_i| <= 0.05

print(R.U, R.L)        # F(x) and a lower bound for the minimum
print(R.solves)        # number of products
```

`prox=True` selects the recommended version (Algorithm 2 of the paper), the default is Algorithm 1. All options are described in [docs/usage.md](docs/usage.md).

## Content

| folder | content |
|---|---|
| `src/spancut` | the package: `core.py` Algorithms 1 and 2, `fem.py` finite element problems, `newton.py` and `rivals.py` the methods used for comparison |
| `examples`, `docs` | a first example, description of all options |
| `tests` | tests of the package and of the theorems on small problems |
| `experiments` | the scripts of all experiments; [experiments/README.md](experiments/README.md) lists the script and the data of every table and figure |
| `results` | results behind all tables and figures; for the random test problems with outliers and the logistic regression the medians and the values of the single runs |
| `theory/formal` | Coq proofs of the main theorems, see [theory/formal/README.md](theory/formal/README.md) |
| `theory/checks` | numerical tests of the theorems, see [theory/README.md](theory/README.md) |

## Reproduce the paper

The tables and figures are made from the stored results in a few seconds; numpy, scipy and matplotlib are sufficient. The files are written to `paper`.

    python experiments/tables.py
    python experiments/figures.py
    python experiments/cluster/summarise.py results/cluster paper
    python experiments/cluster/fixed_settings.py results/cluster paper
    python experiments/application/figure.py results/cluster/application

To repeat the runs themselves, see [experiments/README.md](experiments/README.md) and, for the running times of Newton's methods, [experiments/cluster/README.md](experiments/cluster/README.md).

## Tests

    pip install ".[test]"
    python -m pytest -q tests

The finite element tests need dolfinx, petsc4py and pyamg and are skipped without dolfinx. `experiments/cluster/environment.lock` lists the exact versions of all programs that we used (conda, Linux).

## Citation

Please cite the paper; `CITATION.cff` contains the data.

## License

MIT, see [LICENSE](LICENSE).
