# Formal proofs and numerical checks

`formal` contains the Coq proofs, with their own [README](formal/README.md). `checks` contains numerical tests: scripts that evaluate the statements and the steps of the proofs on random, constructed or
searched worst-case examples. They are no proofs, with one exception: `check_prox_constants.py` proves the positivity of the polynomials in Theorem `prox`(a) in rational arithmetic.
Every script starts with a description. Most of them take less than two minutes, for example

    python theory/checks/check_ratefree.py

| statement | scripts in `checks` |
|---|---|
| Theorem `main`, Corollaries `pen`, `extra`, Theorem `hdet` | `check_main_and_memory`, `check_ratefree`, `check_rates_search`, `check_skipping`, `check_penalty`, `check_extra`, `check_superlinear` |
| Theorem `mem`, Remark `memrem`, Corollary `seq` | `check_main_and_memory`, `check_ratefree_memory`, `check_sequence_constants`, `check_sequence_extra` |
| Proposition `additive` | `check_additive`, `check_additive_ends`, `check_additive_recursion`, `check_additive_count` |
| the additive term 2k for one and two outliers (Section SM4) | `pep_outliers`, `pep_outliers_loss` |
| Corollary `gen` | `check_general_functions`, `check_transfer_ppr` |
| Theorems `conj`, `sharp`, Corollary `DT`, Proposition `output` | `check_conjecture`, `check_exact_rate`, `check_exact_rate_independent`, `extremal_function`, `pep_exact_rate`, `pep_no_outliers` |
| Theorem `prox` | `check_prox_constants`, `check_prox_constants_independent`, `check_prox_blocks`, `check_prox_extremal`, `pep_prox` |
| Proposition `inexact` | `check_inexact_rule` |
| Theorem `memlow` | `check_memlow`, `check_memory_limit` |
| Theorems `nolog`, `bang` | `check_nolog`, `check_bang`, `check_bang_stages` |
| Theorems `lower`, `lowerzero`, Corollaries `nofix`, `opt` | `check_lower_adversary`, `check_lower_oracle`, `check_lower_bound`, `check_lowerzero`, `check_optimality_constant` |
| constant in Section SM13, Table SM2 | `check_interpolation_constant`, `check_integral_cg` |

`common.py` is a small dense implementation of the method that does not use the package. The `pep_*` scripts need cvxpy or scipy; `pep_no_outliers`, `pep_outliers` and `pep_outliers_loss` write to `results/worst_case`, `check_prox_extremal` to `results/smooth`.

## Names of the statements

The code and the Coq files use the short names on the left.

| name | number |
|---|---|
| `alg` | Algorithm 1 |
| `algprox` | Algorithm 2 |
| `coc` | Lemma 3.1 |
| `gain` | Lemma 3.2 |
| `step` | Lemma 3.3 |
| `tau` | Lemma 3.4 |
| `rec` | Lemma 3.5 |
| `main` | Theorem 3.6 |
| `pen` | Corollary 3.7 |
| `extra` | Corollary 3.8 |
| `hdet` | Theorem 3.9 |
| `local` | Proposition 3.10 |
| `mem` | Theorem 3.11 |
| `seq` | Corollary 3.12 |
| `additive` | Proposition SM4.2 |
| `gen` | Corollary SM5.1 |
| `formal` | Remark SM5.2 |
| `conj` | Theorem SM5.3 |
| `sharp` | Theorem SM5.4 |
| `DT` | Corollary SM5.5 |
| `output` | Proposition SM5.6 |
| `prox` | Theorem SM5.7 |
| `proxgap` | Corollary SM5.8 |
| `inexact` | Proposition SM6.1 |
| `proxstep` | Proposition SM8.1 |
| `memrem` | Remark SM9.1 |
| `warm` | Proposition SM9.2 |
| `memlow` | Theorem SM10.1 |
| `loc` | Theorem SM11.1 |
| `zero` | Theorem SM11.2 |
| `nolog` | Theorem SM11.3 |
| `sobolev` | Lemma SM11.4 |
| `bang` | Theorem SM11.5 |
| `lower` | Theorem SM12.1 |
| `weights` | Lemma SM12.2 |
| `chain` | Lemma SM12.3 |
| `nofix` | Corollary SM12.4 |
| `opt` | Corollary SM12.5 |
| `dims` | Remark SM12.7 |
| `lowerzero` | Theorem SM12.8 |
| `fixed` | Theorem SM12.9 |
| `cert` | Theorem SM13.1 |
| `interp` | Lemma SM29.1 |
| `pxineq` | Lemma SM32.1 |
| `pxloss` | Lemma SM32.2 |
| `pxstep` | Lemma SM32.3 |
| `pxcert` | Lemma SM32.4 |
