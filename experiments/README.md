# Experiments

Every script starts with a description and its usage. The results are stored in `../results`, so the tables and figures can be made without running the experiments again:

    python experiments/tables.py                                              # Tables 3-6, SM1-SM11
    python experiments/figures.py                                             # Figures 1, SM1, SM2
    python experiments/cluster/summarise.py results/cluster paper             # Tables 7, 9, 10, SM12-SM14
    python experiments/cluster/fixed_settings.py results/cluster paper        # Table 8
    python experiments/application/figure.py results/cluster/application      # Figure 2

## Tables and figures

| in the paper | scripts | results |
|---|---|---|
| Table 3, Figure 1 (outliers) | `outliers/outliers.py`, `rivals_outliers.py`, `proximal_steps.py`, `ncg_control.py` | `outliers*.json` |
| Tables 4, SM9, Figure SM2 (methods that use only products) | `rivals/compare.py`, `averaging.py`, `validation.py`, `summary.py` | `rivals`, `rivals/validation` |
| Table 5 (prescribed mean values) | `outliers/averages.py` | `averages` |
| Table 6 (running times) | `rivals/timing.py` | `rivals/timing.jsonl` |
| Tables 7-9, SM12-SM14 (Newton methods, three dimensions) | `cluster/drive.py` with `fem_newton/headtohead.py`, `fem_newton/twolevel.py`, `cluster/large3d.py` | `cluster` |
| Table 10, Figure 2 (choice of mu) | `cluster/drive.py` with `application/run_path.py` | `cluster/application` |
| Table SM1 (linear systems) | `linear/linear.py` | `linear.json` |
| Table SM2 (integral equations) | `linear/integral.py` | `integral.json` |
| Table SM3 (logistic regression) | `smooth/logistic.py`, `logistic_real.py` | `logistic*.json` |
| Table SM4, Figure SM1 (memory) | `memory/memory.py` | `memory`, `histories.json` |
| Table SM5 (sequences) | `sequences/sequences.py` | `sequences` |
| Table SM6 (guarantees) | `bounds/bounds.py` | `bounds` |
| Tables SM7, SM8 (bang-bang control) | `bangbang/bangbang.py`, `condgrad.py`, `exponents.py` | `bangbang` |
| Table SM10 (refinement of the grid) | `rivals/grids.py` | `rivals/grids` |
| Table SM11 (directions from a coarser grid) | `local_rate.py` | `local_rate.jsonl` |

## Numbers in the text

| subject | script | result |
|---|---|---|
| inner iterations, stopping rule of the model step (Section SM7) | `inner_iterations.py`, `inner_rule.py`, `inner_accuracy.py`, `inner_accuracy_prox.py` | files of the same names |
| random directions, l1 term (SM14) | `outliers/random_directions.py`, `rivals_outliers.py c` | `random_directions.txt`, `outliers_rivals_c.json` |
| split of the storage (SM17) | `window_cap.py` | `window_cap.txt` |
| running time for a sequence with fast solves (SM19) | `fem_newton/sequence.py`, `run_sequences.sh` | `fem_newton/sequence.jsonl` |
| spectral projected gradient method (Section 4.3) | `rivals/spectral.py` | `rivals/spectral.txt`, `spectral_*.json` |
| step lengths, share of active bounds, choice of the rule for the weight (SM22) | `rivals/steps.py`, `clipped.py`, `prox_rules.py` | `rivals/steps.txt`, `clipped.txt`, `prox_rules.jsonl` |
| spread of the quotients, certificate for L-BFGS-B (Section 4.3, SM22) | `rivals/spread.py`, `span_certificate.py` | `rivals/spread.txt`, `span_certificate_*.json` |
| mean values as equality constraints, running times (SM24) | `outliers/multipliers.py`, `averages_time.py` | `multipliers.txt`, `averages_time.txt`, `averages/timing.jsonl` |
| preconditioned directions with approximate sweeps (SM26) | `fem_newton/precond_span.py` | `fem_newton/precond_span.txt` |
| fixed tolerance for the choice of mu (Section 5, SM27) | `application/loose.py` | `application/loose_32.json` |
| undiscretized problem (SM13) | `certificate/continuous.py` | `continuous_certificate.*` |
| tuning and certificate of Newton's methods (Section 4.4) | `fem_newton/precond_tuning.py`, `newton_certificate.py` | `fem_newton/*.txt` |
| proximal term for general functions (SM5) | `smooth/proximal.py` | `smooth` |

`finite_differences` contains the three finite difference problems of Section 4.3, `application/ident.py` the building blocks for hierarchies of grids, `application/check.py` a test of the certified
quantities of Section 5. The finite element problems are in `src/spancut/fem.py`.

Most scripts need dolfinx, petsc4py and pyamg; `cluster/environment.lock` lists all versions. Use one thread (`OMP_NUM_THREADS=1`) to measure times. `logistic_real.py` needs two data files that are part of scikit-learn.
