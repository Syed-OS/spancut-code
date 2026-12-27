# Formal proofs and numerical checks

`formal` contains the Coq proofs, with their own [README](formal/README.md). `checks` contains numerical tests: scripts that evaluate the statements and the steps of the proofs on random, constructed or
searched worst-case examples. They are no proofs.
Every script starts with a description. Most of them take less than two minutes, for example

    python theory/checks/check_ratefree.py

| statement | scripts in `checks` |
|---|---|
| Theorem `main`, Corollaries `pen`, `extra`, Theorem `hdet` | `check_main_and_memory`, `check_ratefree`, `check_rates_search`, `check_skipping`, `check_penalty`, `check_extra`, `check_superlinear` |
| Theorem `mem`, Remark `memrem`, Corollary `seq` | `check_main_and_memory`, `check_ratefree_memory`, `check_sequence_constants`, `check_sequence_extra` |
| Proposition `additive` | `check_additive`, `check_additive_ends`, `check_additive_recursion`, `check_additive_count` |
| the additive term 2k for one and two outliers (Section SM3) | `pep_outliers`, `pep_outliers_loss` |
| Corollary `gen` | `check_general_functions`, `check_transfer_ppr` |
| Theorems `conj`, `sharp`, Corollary `DT` | `check_conjecture`, `check_exact_rate`, `check_exact_rate_independent`, `extremal_function`, `pep_exact_rate`, `pep_no_outliers` |
| Proposition `inexact` | `check_inexact_rule` |
| Theorem `memlow` | `check_memlow`, `check_memory_limit` |
| Theorem `lower`, Corollaries `nofix`, `opt` | `check_lower_adversary`, `check_lower_oracle`, `check_lower_bound`, `check_optimality_constant` |
| constant in Section SM12, Table SM2 | `check_interpolation_constant`, `check_integral_cg` |

`common.py` is a small dense implementation of the method that does not use the package. The `pep_*` scripts need cvxpy or scipy; `pep_no_outliers`, `pep_outliers` and `pep_outliers_loss` write to `results/worst_case`.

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
| `mem` | Theorem 3.10 |
| `seq` | Corollary 3.11 |
| `local` | Proposition SM2.1 |
| `additive` | Proposition SM3.2 |
| `gen` | Corollary SM4.1 |
| `formal` | Remark SM4.2 |
| `conj` | Theorem SM4.3 |
| `sharp` | Theorem SM4.4 |
| `DT` | Corollary SM4.5 |
| `inexact` | Proposition SM5.1 |
| `proxstep` | Proposition SM7.1 |
| `memrem` | Remark SM8.1 |
| `warm` | Proposition SM8.2 |
| `memlow` | Theorem SM9.1 |
| `loc` | Theorem SM10.1 |
| `lower` | Theorem SM11.1 |
| `weights` | Lemma SM11.2 |
| `chain` | Lemma SM11.3 |
| `nofix` | Corollary SM11.4 |
| `opt` | Corollary SM11.5 |
| `budget` | Remark SM11.7 |
| `dims` | Remark SM11.8 |
| `fixed` | Theorem SM11.9 |
| `cert` | Theorem SM12.1 |
| `interp` | Lemma SM29.1 |
