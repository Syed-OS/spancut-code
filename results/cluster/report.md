# Results of the cluster jobs

Written by summarise.py.  `?` or open: not measured; `--`: gap not reached; quotient = time of the best Newton variant / time of our method.

## Summary

* Criterion for three dimensions, `par3d_term`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.79 slower, mu = 1e-04: 1.64 faster)
* Criterion for three dimensions, `par3d_term_time`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.90 tie, mu = 1e-04: 1.24 faster)
* Application, partial obs.: best Newton variant (`newton,delta,eta.3,ml.2,finest,ctol1e-1`) / our best variant with guarantee (`spancut,nest1,reuse,keep10,ml.5,alt`): 0.97 tie; / two-level direction in every step, no guarantee: 1.20 faster.
* Application, distributed: best Newton variant (`newton,delta,eta.3,ml.2,finest,ctol1e-1`) / our best variant with guarantee (`spancut,nest1,reuse,keep10,ml.5,alt`): 0.99 tie; / two-level direction in every step, no guarantee: 1.18 tie.
* Application, decisions of all variants in the plan: 0 undecided, 0 differ from the reference.

Rows where our method is faster / tie / slower than the best Newton variant (faster: quotient of medians above 1.2), and geometric means of the quotients for the three gaps.

| rows | our method | runs | 1e-2 | 1e-4 | 1e-6 | geometric means |
|---|---|---|---|---|---|---|
| Table of the paper | full memory (fixed) | all | 7 / 1 / 8 | 4 / 3 / 9 | 1 / 5 / 10 | 0.92 0.82 0.73 |
| Table of the paper | full memory (fixed) | without disturbed | 7 / 1 / 8 | 4 / 3 / 9 | 1 / 5 / 10 | 0.92 0.82 0.73 |
| Table of the paper | full memory, proximal steps | all | 6 / 3 / 7 | 5 / 5 / 6 | 4 / 2 / 10 | 1.04 1.01 0.80 |
| Table of the paper | full memory, proximal steps | without disturbed | 6 / 3 / 7 | 5 / 5 / 6 | 4 / 2 / 10 | 1.04 1.01 0.80 |
| Table of the paper | best without two-level directions | all | 8 / 1 / 7 | 6 / 7 / 3 | 4 / 5 / 7 | 1.45 1.33 0.98 |
| Table of the paper | best without two-level directions | without disturbed | 8 / 1 / 7 | 6 / 7 / 3 | 4 / 5 / 7 | 1.45 1.33 0.98 |
| Table of the paper | best variant with guarantee | all | 9 / 4 / 3 | 9 / 5 / 2 | 8 / 3 / 5 | 1.80 1.46 1.12 |
| Table of the paper | best variant with guarantee | without disturbed | 9 / 4 / 3 | 9 / 5 / 2 | 8 / 3 / 5 | 1.80 1.46 1.12 |
| Table of the paper | two-level direction in every other step | all | 9 / 4 / 3 | 6 / 4 / 6 | 6 / 3 / 7 | 1.43 0.95 0.74 |
| Table of the paper | two-level direction in every other step | without disturbed | 9 / 4 / 3 | 6 / 4 / 6 | 6 / 3 / 7 | 1.43 0.95 0.74 |
| Two-dimensional rows, coarse grid | best variant with guarantee | all | 10 / 2 / 2 | 11 / 1 / 2 | 7 / 4 / 3 | 1.75 1.68 1.33 |
| Two-dimensional rows, coarse grid | best variant with guarantee | without disturbed | 10 / 2 / 2 | 11 / 1 / 2 | 7 / 4 / 3 | 1.75 1.68 1.33 |
| Two-dimensional rows, coarse grid | full memory (fixed) | all | 6 / 6 / 2 | 6 / 5 / 3 | 5 / 3 / 6 | 1.21 1.14 0.99 |
| Two-dimensional rows, coarse grid | full memory (fixed) | without disturbed | 6 / 6 / 2 | 6 / 5 / 3 | 5 / 3 / 6 | 1.21 1.14 0.99 |
| Two-dimensional rows, coarse grid | full memory, proximal steps | all | 6 / 6 / 2 | 9 / 2 / 3 | 5 / 4 / 5 | 1.42 1.41 1.14 |
| Two-dimensional rows, coarse grid | full memory, proximal steps | without disturbed | 6 / 6 / 2 | 9 / 2 / 3 | 5 / 4 / 5 | 1.42 1.41 1.14 |
| Two-dimensional rows, middle grid | best variant with guarantee | all | 8 / 4 / 2 | 9 / 4 / 1 | 8 / 3 / 3 | 1.90 1.64 1.29 |
| Two-dimensional rows, middle grid | best variant with guarantee | without disturbed | 8 / 4 / 2 | 9 / 4 / 1 | 8 / 3 / 3 | 1.90 1.64 1.29 |
| Two-dimensional rows, middle grid | full memory (fixed) | all | 6 / 1 / 7 | 4 / 3 / 7 | 1 / 5 / 8 | 0.93 0.92 0.86 |
| Two-dimensional rows, middle grid | full memory (fixed) | without disturbed | 6 / 1 / 7 | 4 / 3 / 7 | 1 / 5 / 8 | 0.93 0.92 0.86 |
| Two-dimensional rows, middle grid | full memory, proximal steps | all | 5 / 3 / 6 | 5 / 4 / 5 | 4 / 2 / 8 | 1.02 1.09 0.88 |
| Two-dimensional rows, middle grid | full memory, proximal steps | without disturbed | 5 / 3 / 6 | 5 / 4 / 5 | 4 / 2 / 8 | 1.02 1.09 0.88 |
| Two-dimensional rows, fine grid | best variant with guarantee | all | 5 / 1 / 8 | 7 / 2 / 5 | 5 / 4 / 5 | 1.12 1.38 1.17 |
| Two-dimensional rows, fine grid | best variant with guarantee | without disturbed | 5 / 1 / 8 | 7 / 2 / 5 | 5 / 4 / 5 | 1.12 1.38 1.17 |
| Two-dimensional rows, fine grid | full memory (fixed) | all | 2 / 1 / 11 | 4 / 3 / 7 | 3 / 2 / 9 | 0.44 0.66 0.66 |
| Two-dimensional rows, fine grid | full memory (fixed) | without disturbed | 2 / 1 / 11 | 4 / 3 / 7 | 3 / 2 / 9 | 0.44 0.66 0.66 |
| Two-dimensional rows, fine grid | full memory, proximal steps | all | 2 / 0 / 12 | 6 / 1 / 7 | 5 / 0 / 9 | 0.49 0.79 0.69 |
| Two-dimensional rows, fine grid | full memory, proximal steps | without disturbed | 2 / 0 / 12 | 6 / 1 / 7 | 5 / 0 / 9 | 0.49 0.79 0.69 |
| Three dimensions, all grids | two-level direction in every other step (fixed) | all | 14 / 3 / 7 | 6 / 6 / 12 | 7 / 3 / 14 | 1.50 0.76 0.68 |
| Three dimensions, all grids | two-level direction in every other step (fixed) | without disturbed | 14 / 3 / 7 | 6 / 6 / 12 | 7 / 3 / 14 | 1.50 0.76 0.68 |
| Three dimensions, all grids | best without two-level directions | all | 14 / 2 / 8 | 4 / 3 / 17 | 3 / 2 / 19 | 1.32 0.61 0.52 |
| Three dimensions, all grids | best without two-level directions | without disturbed | 14 / 2 / 8 | 4 / 3 / 17 | 3 / 2 / 19 | 1.32 0.61 0.52 |
| Three dimensions, all grids | best variant with guarantee | all | 14 / 3 / 7 | 6 / 6 / 12 | 7 / 3 / 14 | 1.52 0.78 0.68 |
| Three dimensions, all grids | best variant with guarantee | without disturbed | 14 / 3 / 7 | 6 / 6 / 12 | 7 / 3 / 14 | 1.52 0.78 0.68 |
| Three dimensions, N = 16 | two-level direction in every other step (fixed) | all | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 1 / 4 | 1.72 0.84 0.68 |
| Three dimensions, N = 16 | two-level direction in every other step (fixed) | without disturbed | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 1 / 4 | 1.72 0.84 0.68 |
| Three dimensions, N = 16 | best without two-level directions | all | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 0 / 5 | 1.58 0.80 0.63 |
| Three dimensions, N = 16 | best without two-level directions | without disturbed | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 0 / 5 | 1.58 0.80 0.63 |
| Three dimensions, N = 16 | best variant with guarantee | all | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 1 / 4 | 1.75 0.87 0.70 |
| Three dimensions, N = 16 | best variant with guarantee | without disturbed | 4 / 0 / 4 | 3 / 1 / 4 | 3 / 1 / 4 | 1.75 0.87 0.70 |
| Three dimensions, N = 32 | two-level direction in every other step (fixed) | all | 4 / 1 / 3 | 1 / 3 / 4 | 1 / 1 / 6 | 1.14 0.58 0.50 |
| Three dimensions, N = 32 | two-level direction in every other step (fixed) | without disturbed | 4 / 1 / 3 | 1 / 3 / 4 | 1 / 1 / 6 | 1.14 0.58 0.50 |
| Three dimensions, N = 32 | best without two-level directions | all | 4 / 1 / 3 | 1 / 0 / 7 | 0 / 1 / 7 | 1.00 0.47 0.39 |
| Three dimensions, N = 32 | best without two-level directions | without disturbed | 4 / 1 / 3 | 1 / 0 / 7 | 0 / 1 / 7 | 1.00 0.47 0.39 |
| Three dimensions, N = 32 | best variant with guarantee | all | 4 / 1 / 3 | 1 / 3 / 4 | 1 / 1 / 6 | 1.15 0.59 0.50 |
| Three dimensions, N = 32 | best variant with guarantee | without disturbed | 4 / 1 / 3 | 1 / 3 / 4 | 1 / 1 / 6 | 1.15 0.59 0.50 |
| Three dimensions, N = 64 | two-level direction in every other step (fixed) | all | 6 / 2 / 0 | 2 / 2 / 4 | 3 / 1 / 4 | 1.71 0.91 0.91 |
| Three dimensions, N = 64 | two-level direction in every other step (fixed) | without disturbed | 6 / 2 / 0 | 2 / 2 / 4 | 3 / 1 / 4 | 1.71 0.91 0.91 |
| Three dimensions, N = 64 | best without two-level directions | all | 6 / 1 / 1 | 0 / 2 / 6 | 0 / 1 / 7 | 1.44 0.61 0.55 |
| Three dimensions, N = 64 | best without two-level directions | without disturbed | 6 / 1 / 1 | 0 / 2 / 6 | 0 / 1 / 7 | 1.44 0.61 0.55 |
| Three dimensions, N = 64 | best variant with guarantee | all | 6 / 2 / 0 | 2 / 2 / 4 | 3 / 1 / 4 | 1.73 0.91 0.91 |
| Three dimensions, N = 64 | best variant with guarantee | without disturbed | 6 / 2 / 0 | 2 / 2 / 4 | 3 / 1 / 4 | 1.73 0.91 0.91 |

## Job `prox`

**Complete.** Tasks in the plan: 164; ok: 164.  Processor: Intel(R) Xeon(R) 6530P.  Nodes: hpcc03.

### Disturbance

Rule: a run is disturbed if one of the two probes (memory, arithmetic) before it or before the next task is more than 1.25 times the median of the job.  Medians: 0.00519 s (memory), 0.00571 s (arithmetic), from 164 probes.

Probe / median, quantiles 50, 90, 99, 100 %: memory 1.00 1.02 1.03 1.04; arithmetic 1.00 1.00 1.01 1.03.

Disturbed runs: 0 of 164 (0 %); 0 runs could not be assigned to a probe.  The probes do not see a disturbance that begins and ends within a run.

| pass | runs | disturbed |
|---|---|---|
| 1 | 44 | 0 |
| 2 | 44 | 0 |
| 3 | 44 | 0 |
| 4 | 16 | 0 |
| 5 | 16 | 0 |

Control: full memory without proximal steps in this job and in the job `table`.  Rows with a larger difference than 10 % are not used.

| row | passes | largest difference of the medians | used |
|---|---|---|---|
| par_cyl 64 1e-03 rough | 5 | 0 % | yes |
| par_cyl 64 1e-05 rough | 5 | 0 % | yes |
| par_cyl 64 1e-03 smooth | 5 | 0 % | yes |
| par_cyl 64 1e-04 smooth | 5 | 1 % | yes |
| par_cyl 64 1e-05 smooth | 5 | 0 % | yes |
| par_cyl 64 1e-06 smooth | 5 | 0 % | yes |
| par3d_cyl 16 1e-03 smooth | 5 | 2 % | yes |
| par3d_cyl 16 1e-05 smooth | 5 | 0 % | yes |
| par_partial 64 1e-03 smooth | 5 | 0 % | yes |
| par_partial 64 1e-05 smooth | 5 | 1 % | yes |
| par_term_var 64 1e-03 rough | 5 | 0 % | yes |
| par_term_var 64 1e-03 smooth | 5 | 0 % | yes |
| par_term_var 64 1e-04 smooth | 5 | 0 % | yes |
| par_bdry 64 1e-03 smooth | 5 | 1 % | yes |
| par_bdry 64 1e-04 smooth | 5 | 0 % | yes |
| par_bdry 64 1e-05 smooth | 5 | 0 % | yes |
| par_cyl 32 1e-03 rough | 3 | 1 % | yes |
| par_cyl 32 1e-05 rough | 3 | 2 % | yes |
| par_cyl 32 1e-03 smooth | 3 | 1 % | yes |
| par_cyl 32 1e-04 smooth | 3 | 2 % | yes |
| par_cyl 32 1e-05 smooth | 3 | 0 % | yes |
| par_cyl 32 1e-06 smooth | 3 | 2 % | yes |
| par_partial 32 1e-03 smooth | 3 | 1 % | yes |
| par_partial 32 1e-05 smooth | 3 | 1 % | yes |
| par_term_var 32 1e-03 rough | 3 | 2 % | yes |
| par_term_var 32 1e-03 smooth | 3 | 1 % | yes |
| par_term_var 32 1e-04 smooth | 3 | 1 % | yes |
| par_bdry 32 1e-03 smooth | 3 | 1 % | yes |
| par_bdry 32 1e-04 smooth | 3 | 0 % | yes |
| par_bdry 32 1e-05 smooth | 3 | 0 % | yes |
| par_cyl 128 1e-03 rough | 3 | 0 % | yes |
| par_cyl 128 1e-05 rough | 3 | 0 % | yes |
| par_cyl 128 1e-03 smooth | 3 | 0 % | yes |
| par_cyl 128 1e-04 smooth | 3 | 1 % | yes |
| par_cyl 128 1e-05 smooth | 3 | 0 % | yes |
| par_cyl 128 1e-06 smooth | 3 | 1 % | yes |
| par_partial 128 1e-03 smooth | 3 | 1 % | yes |
| par_partial 128 1e-05 smooth | 3 | 0 % | yes |
| par_term_var 128 1e-03 rough | 3 | 0 % | yes |
| par_term_var 128 1e-03 smooth | 3 | 1 % | yes |
| par_term_var 128 1e-04 smooth | 3 | 0 % | yes |
| par_bdry 128 1e-03 smooth | 3 | 0 % | yes |
| par_bdry 128 1e-04 smooth | 3 | 0 % | yes |
| par_bdry 128 1e-05 smooth | 3 | 1 % | yes |

## Job `table`

**Complete.** Tasks in the plan: 492; ok: 492.  Processor: Intel(R) Xeon(R) 6530P.  Nodes: hpcc03.

### Disturbance

Rule: a run is disturbed if one of the two probes (memory, arithmetic) before it or before the next task is more than 1.25 times the median of the job.  Medians: 0.00519 s (memory), 0.00571 s (arithmetic), from 492 probes.

Probe / median, quantiles 50, 90, 99, 100 %: memory 1.00 1.02 1.03 1.13; arithmetic 1.00 1.00 1.01 1.07.

Disturbed runs: 0 of 492 (0 %); 0 runs could not be assigned to a probe.  The probes do not see a disturbance that begins and ends within a run.

| pass | runs | disturbed |
|---|---|---|
| 1 | 132 | 0 |
| 2 | 132 | 0 |
| 3 | 132 | 0 |
| 4 | 48 | 0 |
| 5 | 48 | 0 |

For the last run (pass3 P par_bdry 128 128 1e-5 smooth) there is no probe after it.

### Table of the paper: counts (16 rows)

Newton (best of all variants) / our method (full memory)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 16 | 16 | 16 | 16 | 16 | 16 |
| faster (quotient > 1.2) | 7 | 4 | 1 | 7 | 4 | 1 |
| tie | 1 | 3 | 5 | 1 | 3 | 5 |
| slower (quotient < 1/1.2) | 8 | 9 | 10 | 8 | 9 | 10 |
| faster by a factor of at least 2 | 3 | 1 | 1 | 3 | 1 | 1 |
| slower by a factor of at least 2 | 6 | 3 | 2 | 6 | 3 | 2 |
| quotient > 1, ties included | 8 | 5 | 3 | 8 | 5 | 3 |
| quotient < 1, ties included | 8 | 11 | 13 | 8 | 11 | 13 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 0.92 | 0.82 | 0.73 | 0.92 | 0.82 | 0.73 |
| largest finite quotient | 4.82 | 3.54 | 4.62 | 4.82 | 3.54 | 4.62 |
| smallest quotient above 0 | 0.26 | 0.32 | 0.20 | 0.26 | 0.32 | 0.20 |

Newton (best of all variants) / our method (full memory, proximal steps)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 16 | 16 | 16 | 16 | 16 | 16 |
| faster (quotient > 1.2) | 6 | 5 | 4 | 6 | 5 | 4 |
| tie | 3 | 5 | 2 | 3 | 5 | 2 |
| slower (quotient < 1/1.2) | 7 | 6 | 10 | 7 | 6 | 10 |
| faster by a factor of at least 2 | 4 | 4 | 2 | 4 | 4 | 2 |
| slower by a factor of at least 2 | 5 | 5 | 6 | 5 | 5 | 6 |
| quotient > 1, ties included | 8 | 7 | 5 | 8 | 7 | 5 |
| quotient < 1, ties included | 8 | 9 | 11 | 8 | 9 | 11 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.04 | 1.01 | 0.80 | 1.04 | 1.01 | 0.80 |
| largest finite quotient | 14.4 | 7.30 | 4.75 | 14.4 | 7.30 | 4.75 |
| smallest quotient above 0 | 0.21 | 0.29 | 0.31 | 0.21 | 0.29 | 0.31 |

Newton (best of all variants) / our method (best without two-level directions)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 16 | 16 | 16 | 16 | 16 | 16 |
| faster (quotient > 1.2) | 8 | 6 | 4 | 8 | 6 | 4 |
| tie | 1 | 7 | 5 | 1 | 7 | 5 |
| slower (quotient < 1/1.2) | 7 | 3 | 7 | 7 | 3 | 7 |
| faster by a factor of at least 2 | 4 | 4 | 2 | 4 | 4 | 2 |
| slower by a factor of at least 2 | 1 | 1 | 2 | 1 | 1 | 2 |
| quotient > 1, ties included | 9 | 9 | 6 | 9 | 9 | 6 |
| quotient < 1, ties included | 7 | 7 | 10 | 7 | 7 | 10 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.45 | 1.33 | 0.98 | 1.45 | 1.33 | 0.98 |
| largest finite quotient | 14.4 | 7.30 | 5.46 | 14.4 | 7.30 | 5.46 |
| smallest quotient above 0 | 0.49 | 0.43 | 0.33 | 0.49 | 0.43 | 0.33 |

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 16 | 16 | 16 | 16 | 16 | 16 |
| faster (quotient > 1.2) | 9 | 9 | 8 | 9 | 9 | 8 |
| tie | 4 | 5 | 3 | 4 | 5 | 3 |
| slower (quotient < 1/1.2) | 3 | 2 | 5 | 3 | 2 | 5 |
| faster by a factor of at least 2 | 6 | 4 | 2 | 6 | 4 | 2 |
| slower by a factor of at least 2 | 1 | 1 | 2 | 1 | 1 | 2 |
| quotient > 1, ties included | 11 | 11 | 10 | 11 | 11 | 10 |
| quotient < 1, ties included | 5 | 5 | 6 | 5 | 5 | 6 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.80 | 1.46 | 1.12 | 1.80 | 1.46 | 1.12 |
| largest finite quotient | 14.4 | 7.30 | 5.46 | 14.4 | 7.30 | 5.46 |
| smallest quotient above 0 | 0.49 | 0.43 | 0.33 | 0.49 | 0.43 | 0.33 |

Newton (best of all variants) / our method (two-level direction in every other step)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 16 | 16 | 16 | 16 | 16 | 16 |
| faster (quotient > 1.2) | 9 | 6 | 6 | 9 | 6 | 6 |
| tie | 4 | 4 | 3 | 4 | 4 | 3 |
| slower (quotient < 1/1.2) | 3 | 6 | 7 | 3 | 6 | 7 |
| faster by a factor of at least 2 | 5 | 1 | 1 | 5 | 1 | 1 |
| slower by a factor of at least 2 | 2 | 3 | 4 | 2 | 3 | 4 |
| quotient > 1, ties included | 10 | 9 | 8 | 10 | 9 | 8 |
| quotient < 1, ties included | 6 | 7 | 8 | 6 | 7 | 8 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.43 | 0.95 | 0.74 | 1.43 | 0.95 | 0.74 |
| largest finite quotient | 4.84 | 4.79 | 3.58 | 4.84 | 4.79 | 3.58 |
| smallest quotient above 0 | 0.38 | 0.31 | 0.15 | 0.38 | 0.31 | 0.15 |

Runs of a program: 240 (1500 times of variants), passes per variant 5, disturbed runs: 0 of 240 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.02, 90 % quantile 1.03, maximum 1.08 (par3d_cyl 16 1e-03 smooth, reduced-ssn-cg lu eta0.3, 1e-06); among the best variants (those in the tables) at most 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.02, 90 % quantile 1.03, maximum 1.08 (par3d_cyl 16 1e-03 smooth, reduced-ssn-cg lu eta0.3, 1e-06); among the best variants (those in the tables) at most 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01).

### Two-dimensional rows, coarse grid: counts (14 rows)

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 10 | 11 | 7 | 10 | 11 | 7 |
| tie | 2 | 1 | 4 | 2 | 1 | 4 |
| slower (quotient < 1/1.2) | 2 | 2 | 3 | 2 | 2 | 3 |
| faster by a factor of at least 2 | 5 | 6 | 2 | 5 | 6 | 2 |
| slower by a factor of at least 2 | 0 | 1 | 0 | 0 | 1 | 0 |
| quotient > 1, ties included | 12 | 12 | 9 | 12 | 12 | 9 |
| quotient < 1, ties included | 2 | 2 | 5 | 2 | 2 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.75 | 1.68 | 1.33 | 1.75 | 1.68 | 1.33 |
| largest finite quotient | 5.32 | 6.67 | 4.22 | 5.32 | 6.67 | 4.22 |
| smallest quotient above 0 | 0.65 | 0.49 | 0.60 | 0.65 | 0.49 | 0.60 |

Newton (best of all variants) / our method (full memory)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 6 | 6 | 5 | 6 | 6 | 5 |
| tie | 6 | 5 | 3 | 6 | 5 | 3 |
| slower (quotient < 1/1.2) | 2 | 3 | 6 | 2 | 3 | 6 |
| faster by a factor of at least 2 | 1 | 1 | 1 | 1 | 1 | 1 |
| slower by a factor of at least 2 | 0 | 1 | 0 | 0 | 1 | 0 |
| quotient > 1, ties included | 9 | 8 | 6 | 9 | 8 | 6 |
| quotient < 1, ties included | 5 | 6 | 8 | 5 | 6 | 8 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.21 | 1.14 | 0.99 | 1.21 | 1.14 | 0.99 |
| largest finite quotient | 4.48 | 4.12 | 3.39 | 4.48 | 4.12 | 3.39 |
| smallest quotient above 0 | 0.56 | 0.49 | 0.53 | 0.56 | 0.49 | 0.53 |

Newton (best of all variants) / our method (full memory, proximal steps)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 6 | 9 | 5 | 6 | 9 | 5 |
| tie | 6 | 2 | 4 | 6 | 2 | 4 |
| slower (quotient < 1/1.2) | 2 | 3 | 5 | 2 | 3 | 5 |
| faster by a factor of at least 2 | 4 | 4 | 2 | 4 | 4 | 2 |
| slower by a factor of at least 2 | 0 | 1 | 1 | 0 | 1 | 1 |
| quotient > 1, ties included | 10 | 10 | 6 | 10 | 10 | 6 |
| quotient < 1, ties included | 4 | 4 | 8 | 4 | 4 | 8 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.42 | 1.41 | 1.14 | 1.42 | 1.41 | 1.14 |
| largest finite quotient | 5.32 | 6.67 | 3.79 | 5.32 | 6.67 | 3.79 |
| smallest quotient above 0 | 0.54 | 0.41 | 0.49 | 0.54 | 0.41 | 0.49 |

Runs of a program: 126 (837 times of variants), passes per variant 3, disturbed runs: 0 of 126 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.01, 90 % quantile 1.03, maximum 1.14 (par_term_var 32 1e-03 smooth, spancut lu w10 t0, 0.01); among the best variants (those in the tables) at most 1.08 (par_cyl 32 1e-03 smooth, spancut lu w0 t0 prox, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.01, 90 % quantile 1.03, maximum 1.14 (par_term_var 32 1e-03 smooth, spancut lu w10 t0, 0.01); among the best variants (those in the tables) at most 1.08 (par_cyl 32 1e-03 smooth, spancut lu w0 t0 prox, 0.01).

### Two-dimensional rows, middle grid: counts (14 rows)

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 8 | 9 | 8 | 8 | 9 | 8 |
| tie | 4 | 4 | 3 | 4 | 4 | 3 |
| slower (quotient < 1/1.2) | 2 | 1 | 3 | 2 | 1 | 3 |
| faster by a factor of at least 2 | 5 | 4 | 2 | 5 | 4 | 2 |
| slower by a factor of at least 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| quotient > 1, ties included | 10 | 11 | 10 | 10 | 11 | 10 |
| quotient < 1, ties included | 4 | 3 | 4 | 4 | 3 | 4 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.90 | 1.64 | 1.29 | 1.90 | 1.64 | 1.29 |
| largest finite quotient | 14.4 | 7.30 | 5.46 | 14.4 | 7.30 | 5.46 |
| smallest quotient above 0 | 0.49 | 0.60 | 0.54 | 0.49 | 0.60 | 0.54 |

Newton (best of all variants) / our method (full memory)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 6 | 4 | 1 | 6 | 4 | 1 |
| tie | 1 | 3 | 5 | 1 | 3 | 5 |
| slower (quotient < 1/1.2) | 7 | 7 | 8 | 7 | 7 | 8 |
| faster by a factor of at least 2 | 3 | 1 | 1 | 3 | 1 | 1 |
| slower by a factor of at least 2 | 5 | 1 | 0 | 5 | 1 | 0 |
| quotient > 1, ties included | 7 | 5 | 3 | 7 | 5 | 3 |
| quotient < 1, ties included | 7 | 9 | 11 | 7 | 9 | 11 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 0.93 | 0.92 | 0.86 | 0.93 | 0.92 | 0.86 |
| largest finite quotient | 4.82 | 3.54 | 4.62 | 4.82 | 3.54 | 4.62 |
| smallest quotient above 0 | 0.26 | 0.33 | 0.52 | 0.26 | 0.33 | 0.52 |

Newton (best of all variants) / our method (full memory, proximal steps)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 5 | 5 | 4 | 5 | 5 | 4 |
| tie | 3 | 4 | 2 | 3 | 4 | 2 |
| slower (quotient < 1/1.2) | 6 | 5 | 8 | 6 | 5 | 8 |
| faster by a factor of at least 2 | 3 | 4 | 2 | 3 | 4 | 2 |
| slower by a factor of at least 2 | 5 | 4 | 4 | 5 | 4 | 4 |
| quotient > 1, ties included | 7 | 7 | 5 | 7 | 7 | 5 |
| quotient < 1, ties included | 7 | 7 | 9 | 7 | 7 | 9 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.02 | 1.09 | 0.88 | 1.02 | 1.09 | 0.88 |
| largest finite quotient | 14.4 | 7.30 | 4.75 | 14.4 | 7.30 | 4.75 |
| smallest quotient above 0 | 0.21 | 0.29 | 0.31 | 0.21 | 0.29 | 0.31 |

Runs of a program: 210 (1300 times of variants), passes per variant 5, disturbed runs: 0 of 210 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.02, 90 % quantile 1.03, maximum 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01); among the best variants (those in the tables) at most 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.02, 90 % quantile 1.03, maximum 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01); among the best variants (those in the tables) at most 1.07 (par_term_var 64 1e-04 smooth, spancut lu w0 t0, 0.01).

### Two-dimensional rows, fine grid: counts (14 rows)

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 5 | 7 | 5 | 5 | 7 | 5 |
| tie | 1 | 2 | 4 | 1 | 2 | 4 |
| slower (quotient < 1/1.2) | 8 | 5 | 5 | 8 | 5 | 5 |
| faster by a factor of at least 2 | 3 | 5 | 3 | 3 | 5 | 3 |
| slower by a factor of at least 2 | 2 | 1 | 0 | 2 | 1 | 0 |
| quotient > 1, ties included | 6 | 8 | 7 | 6 | 8 | 7 |
| quotient < 1, ties included | 8 | 6 | 7 | 8 | 6 | 7 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.12 | 1.38 | 1.17 | 1.12 | 1.38 | 1.17 |
| largest finite quotient | 14.0 | 7.10 | 4.03 | 14.0 | 7.10 | 4.03 |
| smallest quotient above 0 | 0.29 | 0.42 | 0.60 | 0.29 | 0.42 | 0.60 |

Newton (best of all variants) / our method (full memory)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 2 | 4 | 3 | 2 | 4 | 3 |
| tie | 1 | 3 | 2 | 1 | 3 | 2 |
| slower (quotient < 1/1.2) | 11 | 7 | 9 | 11 | 7 | 9 |
| faster by a factor of at least 2 | 1 | 1 | 1 | 1 | 1 | 1 |
| slower by a factor of at least 2 | 9 | 6 | 6 | 9 | 6 | 6 |
| quotient > 1, ties included | 2 | 4 | 4 | 2 | 4 | 4 |
| quotient < 1, ties included | 12 | 10 | 10 | 12 | 10 | 10 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 0.44 | 0.66 | 0.66 | 0.44 | 0.66 | 0.66 |
| largest finite quotient | 4.86 | 2.70 | 3.35 | 4.86 | 2.70 | 3.35 |
| smallest quotient above 0 | 0.12 | 0.15 | 0.25 | 0.12 | 0.15 | 0.25 |

Newton (best of all variants) / our method (full memory, proximal steps)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 14 | 14 | 14 | 14 | 14 | 14 |
| faster (quotient > 1.2) | 2 | 6 | 5 | 2 | 6 | 5 |
| tie | 0 | 1 | 0 | 0 | 1 | 0 |
| slower (quotient < 1/1.2) | 12 | 7 | 9 | 12 | 7 | 9 |
| faster by a factor of at least 2 | 2 | 3 | 2 | 2 | 3 | 2 |
| slower by a factor of at least 2 | 10 | 7 | 5 | 10 | 7 | 5 |
| quotient > 1, ties included | 2 | 7 | 5 | 2 | 7 | 5 |
| quotient < 1, ties included | 12 | 7 | 9 | 12 | 7 | 9 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 0.49 | 0.79 | 0.69 | 0.49 | 0.79 | 0.69 |
| largest finite quotient | 13.5 | 7.10 | 3.54 | 13.5 | 7.10 | 3.54 |
| smallest quotient above 0 | 0.11 | 0.11 | 0.17 | 0.11 | 0.11 | 0.17 |

Runs of a program: 126 (810 times of variants), passes per variant 3, disturbed runs: 0 of 126 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.01, 90 % quantile 1.03, maximum 1.07 (par_cyl 128 1e-03 smooth, schur-pcg hypre1 eta0.3, 0.01); among the best variants (those in the tables) at most 1.06 (par_cyl 128 1e-04 smooth, schur-pcg dilu1 eta0.3, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.01, 90 % quantile 1.03, maximum 1.07 (par_cyl 128 1e-03 smooth, schur-pcg hypre1 eta0.3, 0.01); among the best variants (those in the tables) at most 1.06 (par_cyl 128 1e-04 smooth, schur-pcg dilu1 eta0.3, 0.01).

### All rows: best variant of every class

median [min, max] variant (number of passes); classes: Full = full memory, S, Q = our method, N, P = Newton without and with the two-level preconditioner, R = without a guarantee, not counted

| row | gap | Full | S best | Q (alternating) | N | P | R, no guarantee | quotient Full | quotient Prox | quotient Plain | quotient Best | quotient Alt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| par_cyl 64 1e-03 rough | 0.01 | 0.35 [0.35, 0.35] spancut lu w0 t0 (5) | 0.26 [0.26, 0.27] spancut lu nested (5) | 0.20 [0.20, 0.20] spancut twolevel ml.5 nested alt (5) | 0.17 [0.17, 0.17] schur-pcg dilu1 eta0.3 (5) | 0.14 [0.14, 0.15] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.11 [0.11, 0.11] spancut twolevel ml.5 nested (5) | 0.41 slower | 0.37 slower | 0.55 slower | 0.72 slower | 0.72 slower |
| par_cyl 64 1e-03 rough | 0.0001 | 0.52 [0.51, 0.52] spancut lu w0 t0 (5) | 0.48 [0.48, 0.49] spancut lu nested (5) | 0.33 [0.33, 0.34] spancut twolevel ml.5 nested alt (5) | 0.54 [0.54, 0.54] reduced-ssn-cg lu eta0.3 nested (5) | 0.31 [0.31, 0.31] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.25 [0.25, 0.26] spancut twolevel ml.5 nested (5) | 0.59 slower | 0.47 slower | 0.64 slower | 0.93 tie | 0.93 tie |
| par_cyl 64 1e-03 rough | 1e-06 | 0.70 [0.69, 0.70] spancut lu w0 t0 (5) | 0.68 [0.68, 0.69] spancut lu nested (5) | 0.40 [0.40, 0.40] spancut twolevel ml.5 nested alt (5) | 0.66 [0.66, 0.67] schur-pcg dilu1 eta0.1 (5) | 0.43 [0.43, 0.43] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.32 [0.32, 0.33] spancut twolevel ml.5 nested (5) | 0.61 slower | 0.49 slower | 0.63 slower | 1.07 tie | 1.07 tie |
| par_cyl 64 1e-05 rough | 0.01 | 0.42 [0.41, 0.42] spancut lu w0 t0 (5) | 0.39 [0.38, 0.39] spancut lu w10 t0 (5) | 0.33 [0.33, 0.34] spancut twolevel ml.5 nested alt (5) | 0.54 [0.54, 0.54] schur-pcg dilu1 eta0.3 (5) | 1.64 [1.63, 1.66] newton twolevel eta0.3 ml0.2 ctol0.01 (5) | 0.38 [0.38, 0.38] spancut twolevel ml.5 nested (5) | 1.30 faster | 1.18 tie | 1.40 faster | 1.63 faster | 1.63 faster |
| par_cyl 64 1e-05 rough | 0.0001 | 0.79 [0.79, 0.80] spancut lu w0 t0 (5) | 0.79 [0.79, 0.80] spancut lu w10 t0 (5) | 0.83 [0.83, 0.84] spancut twolevel ml.5 nested alt (5) | 1.26 [1.26, 1.26] schur-pcg dilu1 eta0.3 (5) | 6.29 [6.25, 6.35] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.88 [0.88, 0.89] spancut twolevel ml.5 nested (5) | 1.59 faster | 1.47 faster | 1.60 faster | 1.60 faster | 1.52 faster |
| par_cyl 64 1e-05 rough | 1e-06 | 1.32 [1.31, 1.33] spancut lu w0 t0 (5) | 1.29 [1.28, 1.29] spancut lu w10 t10 (5) | 1.51 [1.50, 1.52] spancut twolevel ml.5 nested alt (5) | 1.54 [1.54, 1.55] schur-pcg dilu1 eta0.3 (5) | 8.42 [8.37, 8.51] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 1.56 [1.55, 1.57] spancut twolevel ml.5 nested (5) | 1.17 tie | 1.18 tie | 1.20 tie | 1.20 tie | 1.03 tie |
| par_cyl 64 1e-03 smooth | 0.01 | 0.18 [0.18, 0.18] spancut lu w0 t0 (5) | 0.11 [0.11, 0.11] spancut lu nested prox (5) | 0.09 [0.09, 0.09] spancut twolevel ml.5 nested alt (5) | 0.11 [0.11, 0.11] schur-pcg dilu1 eta0.1 (5) | 0.09 [0.09, 0.09] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.13 [0.13, 0.13] spancut twolevel ml.5 nested (5) | 0.50 slower | 0.46 slower | 0.80 slower | 1.05 tie | 1.05 tie |
| par_cyl 64 1e-03 smooth | 0.0001 | 0.26 [0.26, 0.27] spancut lu w0 t0 (5) | 0.21 [0.21, 0.21] spancut lu nested (5) | 0.18 [0.18, 0.18] spancut twolevel ml.5 nested alt (5) | 0.24 [0.24, 0.24] reduced-ssn-cg lu eta0.3 nested (5) | 0.21 [0.21, 0.21] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.21 [0.21, 0.21] spancut twolevel ml.5 nested (5) | 0.78 slower | 0.70 slower | 0.97 tie | 1.13 tie | 1.13 tie |
| par_cyl 64 1e-03 smooth | 1e-06 | 0.34 [0.34, 0.34] spancut lu w0 t0 (5) | 0.33 [0.33, 0.33] spancut lu w10 t0 (5) | 0.24 [0.24, 0.24] spancut twolevel ml.5 nested alt (5) | 0.39 [0.39, 0.40] reduced-ssn-cg lu eta0.3 nested (5) | 0.32 [0.32, 0.32] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.24 [0.24, 0.24] spancut twolevel ml.5 nested (5) | 0.93 tie | 0.88 tie | 0.95 tie | 1.31 faster | 1.31 faster |
| par_cyl 64 1e-04 smooth | 0.01 | 0.20 [0.20, 0.21] spancut lu w0 t0 (5) | 0.19 [0.18, 0.19] spancut lu w10 t0 (5) | 0.13 [0.13, 0.14] spancut twolevel ml.5 nested alt (5) | 0.11 [0.11, 0.12] schur-pcg dilu1 eta0.3 (5) | 0.75 [0.75, 0.75] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.21 [0.21, 0.21] spancut twolevel ml.5 nested (5) | 0.56 slower | 0.52 slower | 0.62 slower | 0.85 tie | 0.85 tie |
| par_cyl 64 1e-04 smooth | 0.0001 | 0.43 [0.42, 0.43] spancut lu w0 t0 (5) | 0.40 [0.39, 0.40] spancut lu w5 t10 prox (5) | 0.51 [0.51, 0.52] spancut twolevel ml.5 nested alt (5) | 0.38 [0.38, 0.38] schur-pcg dilu1 eta0.3 (5) | 1.10 [1.10, 1.10] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.47 [0.47, 0.47] spancut twolevel ml.5 nested (5) | 0.90 tie | 0.93 tie | 0.96 tie | 0.96 tie | 0.74 slower |
| par_cyl 64 1e-04 smooth | 1e-06 | 0.84 [0.84, 0.85] spancut lu w0 t0 (5) | 0.73 [0.72, 0.74] spancut lu w0 t0 prox (5) | 0.82 [0.82, 0.82] spancut twolevel ml.5 nested alt (5) | 0.59 [0.59, 0.59] schur-pcg dilu1 eta0.3 (5) | 1.34 [1.33, 1.34] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.67 [0.67, 0.67] spancut twolevel ml.5 nested (5) | 0.70 slower | 0.81 slower | 0.81 slower | 0.81 slower | 0.72 slower |
| par_cyl 64 1e-05 smooth | 0.01 | 0.22 [0.22, 0.23] spancut lu w0 t0 (5) | 0.21 [0.21, 0.21] spancut lu w10 t0 (5) | 0.26 [0.26, 0.26] spancut twolevel ml.5 nested alt (5) | 0.25 [0.25, 0.25] schur-pcg dilu1 eta0.1 (5) | 2.93 [2.91, 2.96] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.35 [0.34, 0.35] spancut twolevel ml.5 nested (5) | 1.12 tie | 1.01 tie | 1.20 tie | 1.20 tie | 0.95 tie |
| par_cyl 64 1e-05 smooth | 0.0001 | 0.81 [0.81, 0.81] spancut lu w0 t0 (5) | 0.60 [0.59, 0.60] spancut lu w5 t10 prox (5) | 1.77 [1.75, 1.77] spancut twolevel ml.5 nested alt (5) | 0.69 [0.69, 0.69] schur-pcg dilu1 eta0.3 (5) | 6.90 [6.86, 6.97] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 1.67 [1.63, 1.68] spancut twolevel ml.5 nested (5) | 0.85 tie | 1.10 tie | 1.15 tie | 1.15 tie | 0.39 slower |
| par_cyl 64 1e-05 smooth | 1e-06 | 1.79 [1.79, 1.80] spancut lu w0 t0 (5) | 1.79 [1.79, 1.80] spancut lu w0 t0 (5) | 3.44 [3.42, 3.44] spancut twolevel ml.5 nested alt (5) | 0.97 [0.97, 0.98] schur-pcg dilu1 eta0.3 (5) | 7.95 [7.92, 8.05] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 3.40 [3.30, 3.41] spancut twolevel ml.5 nested (5) | 0.54 slower | 0.48 slower | 0.54 slower | 0.54 slower | 0.28 slower |
| par_cyl 64 1e-06 smooth | 0.01 | 0.47 [0.47, 0.47] spancut lu w0 t0 (5) | 0.37 [0.36, 0.37] spancut lu w10 t0 (5) | 0.34 [0.33, 0.34] spancut twolevel ml.5 nested alt (5) | 1.63 [1.60, 1.64] schur-pcg dilu1 eta0.3 path (5) | -- | 0.48 [0.47, 0.48] spancut twolevel ml.5 nested (5) | 3.45 faster | 3.63 faster | 4.47 faster | 4.84 faster | 4.84 faster |
| par_cyl 64 1e-06 smooth | 0.0001 | 1.45 [1.44, 1.46] spancut lu w0 t0 (5) | 0.82 [0.82, 0.83] spancut lu w5 t10 prox (5) | 2.39 [2.38, 2.42] spancut twolevel ml.5 nested alt (5) | 1.82 [1.78, 1.82] schur-pcg dilu1 eta0.3 path (5) | -- | 3.89 [3.85, 3.93] spancut twolevel ml.5 nested (5) | 1.25 faster | 2.06 faster | 2.21 faster | 2.21 faster | 0.76 slower |
| par_cyl 64 1e-06 smooth | 1e-06 | 3.91 [3.90, 3.93] spancut lu w0 t0 (5) | 3.38 [3.37, 3.39] spancut lu nested prox (5) | 11.3 [11.2, 11.4] spancut twolevel ml.5 nested alt (5) | 2.04 [2.00, 2.04] schur-pcg dilu1 eta0.3 path (5) | -- | 15.8 [15.6, 15.9] spancut twolevel ml.5 nested (5) | 0.52 slower | 0.60 slower | 0.60 slower | 0.60 slower | 0.18 slower |
| par3d_cyl 16 1e-03 smooth | 0.01 | 0.08 [0.08, 0.08] spancut icc w0 t0 (5) | 0.06 [0.06, 0.06] spancut icc w0 t0 prox (5) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested alt (5) | 0.03 [0.03, 0.03] schur-pcg dilu1 eta0.3 (5) | 0.21 [0.21, 0.21] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested (5) | 0.43 slower | 0.58 slower | 0.58 slower | 0.58 slower | 0.42 slower |
| par3d_cyl 16 1e-03 smooth | 0.0001 | 0.12 [0.12, 0.12] spancut icc w0 t0 (5) | 0.10 [0.10, 0.10] spancut icc w0 t0 prox (5) | 0.13 [0.13, 0.13] spancut twolevel ml.5 nested alt (5) | 0.04 [0.04, 0.04] schur-pcg dilu1 eta0.3 (5) | 0.26 [0.26, 0.26] newton twolevel eta0.3 ml0.2 ctol0.01 (5) | 0.14 [0.14, 0.14] spancut twolevel ml.5 nested (5) | 0.37 slower | 0.43 slower | 0.43 slower | 0.43 slower | 0.33 slower |
| par3d_cyl 16 1e-03 smooth | 1e-06 | 0.17 [0.17, 0.17] spancut icc w0 t0 (5) | 0.16 [0.16, 0.16] spancut icc w0 t0 prox (5) | 0.21 [0.21, 0.21] spancut twolevel ml.5 nested alt (5) | 0.05 [0.05, 0.05] schur-pcg dilu1 eta0.1 (5) | 0.30 [0.30, 0.30] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.18 [0.18, 0.18] spancut twolevel ml.5 nested (5) | 0.31 slower | 0.33 slower | 0.33 slower | 0.33 slower | 0.25 slower |
| par3d_cyl 16 1e-05 smooth | 0.01 | 0.21 [0.20, 0.21] spancut icc w0 t0 (5) | 0.12 [0.12, 0.12] spancut icc w5 t10 prox (5) | 0.23 [0.22, 0.23] spancut twolevel ml.5 nested alt (5) | 0.32 [0.32, 0.32] schur-pcg dilu1 eta0.3 path (5) | 3.32 [3.32, 3.32] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.22 [0.22, 0.22] spancut twolevel ml.5 nested (5) | 1.55 faster | 2.15 faster | 2.66 faster | 2.66 faster | 1.41 faster |
| par3d_cyl 16 1e-05 smooth | 0.0001 | 1.03 [1.02, 1.04] spancut icc w0 t0 (5) | 0.37 [0.37, 0.37] spancut icc w5 t10 prox (5) | 1.07 [1.07, 1.07] spancut twolevel ml.5 nested alt (5) | 0.33 [0.33, 0.33] schur-pcg dilu1 eta0.3 path (5) | -- | 1.09 [1.09, 1.09] spancut twolevel ml.5 nested (5) | 0.32 slower | 0.85 tie | 0.89 tie | 0.89 tie | 0.31 slower |
| par3d_cyl 16 1e-05 smooth | 1e-06 | 1.74 [1.73, 1.76] spancut icc w0 t0 (5) | 0.69 [0.69, 0.70] spancut icc w5 t10 prox (5) | 2.25 [2.25, 2.27] spancut twolevel ml.5 nested alt (5) | 0.34 [0.34, 0.34] schur-pcg dilu1 eta0.3 path (5) | -- | 2.57 [2.57, 2.60] spancut twolevel ml.5 nested (5) | 0.20 slower | 0.46 slower | 0.50 slower | 0.50 slower | 0.15 slower |
| par_partial 64 1e-03 smooth | 0.01 | 0.16 [0.16, 0.16] spancut lu w0 t0 (5) | 0.09 [0.09, 0.10] spancut lu nested (5) | 0.07 [0.07, 0.07] spancut twolevel ml.5 nested alt (5) | 0.11 [0.11, 0.11] reduced-ssn-cg lu eta0.3 nested (5) | 0.07 [0.06, 0.07] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.10 [0.10, 0.10] spancut twolevel ml.5 nested (5) | 0.40 slower | 0.38 slower | 0.70 slower | 0.95 tie | 0.95 tie |
| par_partial 64 1e-03 smooth | 0.0001 | 0.23 [0.22, 0.23] spancut lu w0 t0 (5) | 0.15 [0.15, 0.16] spancut lu nested (5) | 0.11 [0.11, 0.11] spancut twolevel ml.5 nested alt (5) | 0.21 [0.20, 0.21] reduced-ssn-cg lu eta0.3 nested (5) | 0.18 [0.18, 0.19] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.15 [0.15, 0.15] spancut twolevel ml.5 nested (5) | 0.82 slower | 0.84 tie | 1.20 tie | 1.64 faster | 1.64 faster |
| par_partial 64 1e-03 smooth | 1e-06 | 0.27 [0.26, 0.27] spancut lu w0 t0 (5) | 0.21 [0.21, 0.22] spancut lu nested (5) | 0.18 [0.18, 0.18] spancut twolevel ml.5 nested alt (5) | 0.36 [0.36, 0.37] reduced-ssn-cg lu eta0.3 nested (5) | 0.22 [0.22, 0.23] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.20 [0.20, 0.20] spancut twolevel ml.5 nested (5) | 0.83 slower | 0.83 slower | 1.04 tie | 1.22 faster | 1.22 faster |
| par_partial 64 1e-05 smooth | 0.01 | 0.23 [0.22, 0.23] spancut lu w0 t0 (5) | 0.16 [0.16, 0.16] spancut lu nested prox (5) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested alt (5) | 0.33 [0.32, 0.33] reduced-ssn-cg lu eta0.3 nested (5) | 0.30 [0.29, 0.31] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.09 [0.09, 0.09] spancut twolevel ml.5 nested (5) | 1.31 faster | 1.41 faster | 1.86 faster | 3.83 faster | 3.83 faster |
| par_partial 64 1e-05 smooth | 0.0001 | 0.31 [0.31, 0.32] spancut lu w0 t0 (5) | 0.24 [0.24, 0.24] spancut lu w10 t0 (5) | 0.23 [0.23, 0.23] spancut twolevel ml.5 nested alt (5) | 1.11 [1.10, 1.13] reduced-ssn-cg lu eta0.3 nested (5) | 2.82 [2.82, 2.85] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.24 [0.24, 0.24] spancut twolevel ml.5 nested (5) | 3.54 faster | 3.58 faster | 4.63 faster | 4.79 faster | 4.79 faster |
| par_partial 64 1e-05 smooth | 1e-06 | 0.49 [0.48, 0.49] spancut lu w0 t0 (5) | 0.41 [0.41, 0.41] spancut lu w10 t10 (5) | 0.63 [0.63, 0.63] spancut twolevel ml.5 nested alt (5) | 2.25 [2.24, 2.31] reduced-ssn-cg lu eta0.3 nested (5) | 12.9 [12.9, 13.0] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.94 [0.93, 0.94] spancut twolevel ml.5 nested (5) | 4.62 faster | 4.75 faster | 5.46 faster | 5.46 faster | 3.58 faster |
| par_term_var 64 1e-03 rough | 0.01 | 0.12 [0.12, 0.13] spancut lu w0 t0 (5) | 0.07 [0.06, 0.07] spancut lu nested (5) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested alt (5) | 0.10 [0.10, 0.10] reduced-ssn-cg lu eta0.3 nested (5) | 0.03 [0.03, 0.03] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested (5) | 0.26 slower | 0.21 slower | 0.49 slower | 0.49 slower | 0.38 slower |
| par_term_var 64 1e-03 rough | 0.0001 | 0.18 [0.18, 0.18] spancut lu w0 t0 (5) | 0.11 [0.11, 0.11] spancut lu nested (5) | 0.10 [0.10, 0.10] spancut twolevel ml.5 nested alt (5) | 0.14 [0.14, 0.15] reduced-ssn-cg lu eta0.3 nested (5) | 0.06 [0.06, 0.06] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.10 [0.10, 0.10] spancut twolevel ml.5 nested (5) | 0.33 slower | 0.29 slower | 0.53 slower | 0.60 slower | 0.60 slower |
| par_term_var 64 1e-03 rough | 1e-06 | 0.22 [0.22, 0.23] spancut lu w0 t0 (5) | 0.17 [0.17, 0.17] spancut lu nested (5) | 0.15 [0.15, 0.15] spancut twolevel ml.5 nested alt (5) | 0.21 [0.21, 0.22] reduced-ssn-cg lu eta0.3 nested (5) | 0.13 [0.13, 0.13] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.12 [0.12, 0.12] spancut twolevel ml.5 nested (5) | 0.59 slower | 0.51 slower | 0.77 slower | 0.87 tie | 0.87 tie |
| par_term_var 64 1e-03 smooth | 0.01 | 0.21 [0.21, 0.21] spancut lu w0 t0 (5) | 0.13 [0.13, 0.13] spancut lu nested (5) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested alt (5) | 0.30 [0.30, 0.31] reduced-ssn-cg lu eta0.3 nested (5) | 0.08 [0.08, 0.08] newton twolevel eta0.3 ml0.2 ctol0.1 (5) | 0.06 [0.06, 0.07] spancut twolevel ml.5 nested (5) | 0.37 slower | 0.27 slower | 0.61 slower | 1.24 faster | 1.24 faster |
| par_term_var 64 1e-03 smooth | 0.0001 | 0.58 [0.57, 0.58] spancut lu w0 t0 (5) | 0.32 [0.32, 0.33] spancut lu nested (5) | 0.28 [0.28, 0.29] spancut twolevel ml.5 nested alt (5) | 0.55 [0.55, 0.56] reduced-ssn-cg lu eta0.3 nested (5) | 0.37 [0.37, 0.37] newton twolevel eta0.1 ml0.2 ctol0.1 (5) | 0.29 [0.29, 0.29] spancut twolevel ml.5 nested (5) | 0.63 slower | 0.43 slower | 1.14 tie | 1.30 faster | 1.30 faster |
| par_term_var 64 1e-03 smooth | 1e-06 | 1.16 [1.13, 1.17] spancut lu w0 t0 (5) | 0.80 [0.79, 0.80] spancut lu nested (5) | 0.52 [0.51, 0.52] spancut twolevel ml.5 nested alt (5) | 0.92 [0.92, 0.93] reduced-ssn-cg lu eta0.3 nested (5) | 0.74 [0.74, 0.75] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.50 [0.49, 0.50] spancut twolevel ml.5 nested (5) | 0.64 slower | 0.38 slower | 0.93 tie | 1.42 faster | 1.42 faster |
| par_term_var 64 1e-04 smooth | 0.01 | 0.50 [0.49, 0.53] spancut lu w0 t0 (5) | 0.38 [0.38, 0.38] spancut lu nested (5) | 0.23 [0.23, 0.23] spancut twolevel ml.5 nested alt (5) | 0.78 [0.78, 0.78] prox-schur-pcg dilu4 g0.3 (5) | 0.73 [0.72, 0.74] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.23 [0.22, 0.23] spancut twolevel ml.5 nested (5) | 1.46 faster | 0.95 tie | 1.91 faster | 3.16 faster | 3.16 faster |
| par_term_var 64 1e-04 smooth | 0.0001 | 2.13 [2.08, 2.15] spancut lu w0 t0 (5) | 1.33 [1.31, 1.34] spancut lu nested (5) | 1.04 [1.02, 1.05] spancut twolevel ml.5 nested alt (5) | 1.90 [1.88, 1.90] prox-schur-pcg dilu4 g0.3 (5) | 1.27 [1.26, 1.27] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.94 [0.93, 0.95] spancut twolevel ml.5 nested (5) | 0.59 slower | 0.29 slower | 0.95 tie | 1.22 faster | 1.22 faster |
| par_term_var 64 1e-04 smooth | 1e-06 | 4.14 [4.04, 4.26] spancut lu w0 t0 (5) | 2.99 [2.95, 3.01] spancut lu nested (5) | 2.18 [2.12, 2.19] spancut twolevel ml.5 nested alt (5) | 3.41 [3.35, 3.42] reduced-ssn-cg lu eta0.3 nested (5) | 2.70 [2.67, 2.72] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 2.07 [2.01, 2.09] spancut twolevel ml.5 nested (5) | 0.65 slower | 0.31 slower | 0.90 tie | 1.24 faster | 1.24 faster |
| par_bdry 64 1e-03 smooth | 0.01 | 0.44 [0.44, 0.45] spancut lu w0 t0 (5) | 0.18 [0.18, 0.18] spancut lu nested (5) | 0.16 [0.15, 0.16] spancut twolevel ml.5 nested alt (5) | 0.56 [0.55, 0.57] schur-pcg chol1 eta0.3 (5) | 0.29 [0.29, 0.29] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.16 [0.15, 0.16] spancut twolevel ml.5 nested (5) | 0.66 slower | 1.23 faster | 1.61 faster | 1.86 faster | 1.86 faster |
| par_bdry 64 1e-03 smooth | 0.0001 | 0.81 [0.81, 0.82] spancut lu w0 t0 (5) | 0.41 [0.41, 0.41] spancut lu nested prox (5) | 0.39 [0.39, 0.40] spancut twolevel ml.5 nested alt (5) | 0.56 [0.55, 0.57] schur-pcg chol1 eta0.3 (5) | 0.62 [0.62, 0.63] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.35 [0.34, 0.35] spancut twolevel ml.5 nested (5) | 0.69 slower | 1.16 tie | 1.37 faster | 1.42 faster | 1.42 faster |
| par_bdry 64 1e-03 smooth | 1e-06 | 1.10 [1.08, 1.11] spancut lu w0 t0 (5) | 0.69 [0.69, 0.70] spancut lu nested (5) | 0.61 [0.60, 0.61] spancut twolevel ml.5 nested alt (5) | 0.94 [0.93, 0.95] schur-pcg chol1 eta0.3 (5) | 0.92 [0.91, 0.93] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.56 [0.54, 0.56] spancut twolevel ml.5 nested (5) | 0.84 tie | 1.21 faster | 1.33 faster | 1.51 faster | 1.51 faster |
| par_bdry 64 1e-04 smooth | 0.01 | 0.84 [0.83, 0.85] spancut lu w0 t0 (5) | 0.33 [0.33, 0.34] spancut lu w0 t0 prox (5) | 0.66 [0.65, 0.67] spancut twolevel ml.5 nested alt (5) | 2.36 [2.35, 2.39] schur-pcg chol1 eta0.3 (5) | 6.42 [6.35, 6.53] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 0.70 [0.70, 0.71] spancut twolevel ml.5 nested (5) | 2.81 faster | 7.06 faster | 7.06 faster | 7.06 faster | 3.57 faster |
| par_bdry 64 1e-04 smooth | 0.0001 | 2.09 [2.03, 2.09] spancut lu w0 t0 (5) | 0.71 [0.70, 0.71] spancut lu w0 t0 prox (5) | 2.11 [2.07, 2.14] spancut twolevel ml.5 nested alt (5) | 2.36 [2.35, 2.39] schur-pcg chol1 eta0.3 (5) | 8.34 [8.24, 8.46] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 1.79 [1.76, 1.81] spancut twolevel ml.5 nested (5) | 1.13 tie | 3.34 faster | 3.34 faster | 3.34 faster | 1.12 tie |
| par_bdry 64 1e-04 smooth | 1e-06 | 2.76 [2.66, 2.76] spancut lu w0 t0 (5) | 1.50 [1.49, 1.50] spancut lu w0 t0 prox (5) | 3.62 [3.52, 3.67] spancut twolevel ml.5 nested alt (5) | 2.64 [2.62, 2.67] schur-pcg chol1 eta0.3 (5) | 9.95 [9.82, 10.1] newton twolevel eta0.3 ml0.5 ctol0.1 (5) | 2.93 [2.86, 2.97] spancut twolevel ml.5 nested (5) | 0.96 tie | 1.76 faster | 1.76 faster | 1.76 faster | 0.73 slower |
| par_bdry 64 1e-05 smooth | 0.01 | 1.17 [1.14, 1.18] spancut lu w0 t0 (5) | 0.39 [0.39, 0.39] spancut lu w0 t0 prox (5) | 1.77 [1.75, 1.80] spancut twolevel ml.5 nested alt (5) | 5.66 [5.66, 5.69] schur-pcg dilu1 eta0.3 (5) | -- | 1.81 [1.80, 1.84] spancut twolevel ml.5 nested (5) | 4.82 faster | 14.4 faster | 14.4 faster | 14.4 faster | 3.19 faster |
| par_bdry 64 1e-05 smooth | 0.0001 | 5.13 [4.93, 5.16] spancut lu w0 t0 (5) | 1.15 [1.14, 1.15] spancut lu w0 t0 prox (5) | 8.26 [8.08, 8.36] spancut twolevel ml.5 nested alt (5) | 8.40 [8.29, 8.44] schur-pcg chol1 eta0.1 (5) | -- | 14.3 [14.0, 14.4] spancut twolevel ml.5 nested (5) | 1.64 faster | 7.30 faster | 7.30 faster | 7.30 faster | 1.02 tie |
| par_bdry 64 1e-05 smooth | 1e-06 | 7.38 [7.10, 7.42] spancut lu w0 t0 (5) | 2.89 [2.86, 2.89] spancut lu w0 t0 prox (5) | 14.6 [14.3, 14.7] spancut twolevel ml.5 nested alt (5) | 8.40 [8.29, 8.44] schur-pcg chol1 eta0.1 (5) | -- | 29.7 [29.3, 30.0] spancut twolevel ml.5 nested (5) | 1.14 tie | 2.91 faster | 2.91 faster | 2.91 faster | 0.58 slower |
| par_cyl 32 1e-03 rough | 0.01 | 0.04 [0.04, 0.04] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w10 t0 (3) | 0.04 [0.04, 0.04] spancut twolevel ml.5 nested alt (3) | 0.02 [0.02, 0.02] schur-pcg dilu1 eta0.3 (3) | 0.05 [0.05, 0.05] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 0.56 slower | 0.54 slower | 0.60 slower | 0.65 slower | 0.65 slower |
| par_cyl 32 1e-03 rough | 0.0001 | 0.06 [0.06, 0.06] spancut lu w0 t0 (3) | 0.06 [0.06, 0.06] spancut lu w10 t10 (3) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested alt (3) | 0.03 [0.03, 0.03] schur-pcg dilu1 eta0.1 (3) | 0.07 [0.07, 0.07] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.06 [0.05, 0.06] spancut twolevel ml.5 nested (3) | 0.49 slower | 0.41 slower | 0.49 slower | 0.49 slower | 0.45 slower |
| par_cyl 32 1e-03 rough | 1e-06 | 0.08 [0.08, 0.08] spancut lu w0 t0 (3) | 0.08 [0.08, 0.08] spancut lu w10 t10 (3) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested alt (3) | 0.05 [0.05, 0.05] schur-pcg dilu1 eta0.3 (3) | 0.11 [0.11, 0.11] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.07 [0.07, 0.07] spancut twolevel ml.5 nested (3) | 0.58 slower | 0.49 slower | 0.60 slower | 0.60 slower | 0.55 slower |
| par_cyl 32 1e-05 rough | 0.01 | 0.06 [0.06, 0.06] spancut lu w0 t0 (3) | 0.05 [0.05, 0.05] spancut lu w5 t10 prox (3) | 0.12 [0.12, 0.12] spancut twolevel ml.5 nested alt (3) | 0.07 [0.07, 0.07] schur-pcg dilu1 eta0.3 (3) | 0.88 [0.87, 0.88] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.14 [0.14, 0.14] spancut twolevel ml.5 nested (3) | 1.07 tie | 1.19 tie | 1.38 faster | 1.38 faster | 0.57 slower |
| par_cyl 32 1e-05 rough | 0.0001 | 0.14 [0.14, 0.14] spancut lu w0 t0 (3) | 0.11 [0.11, 0.12] spancut lu w5 t10 prox (3) | 0.28 [0.28, 0.28] spancut twolevel ml.5 nested alt (3) | 0.15 [0.15, 0.15] schur-pcg dilu1 eta0.3 (3) | -- | 0.34 [0.33, 0.34] spancut twolevel ml.5 nested (3) | 1.05 tie | 1.28 faster | 1.31 faster | 1.31 faster | 0.53 slower |
| par_cyl 32 1e-05 rough | 1e-06 | 0.24 [0.24, 0.24] spancut lu w0 t0 (3) | 0.18 [0.18, 0.18] spancut lu w5 t10 prox (3) | 0.55 [0.55, 0.55] spancut twolevel ml.5 nested alt (3) | 0.19 [0.18, 0.19] schur-pcg dilu1 eta0.3 (3) | -- | 0.62 [0.62, 0.62] spancut twolevel ml.5 nested (3) | 0.78 slower | 0.99 tie | 1.05 tie | 1.05 tie | 0.34 slower |
| par_cyl 32 1e-03 smooth | 0.01 | 0.02 [0.02, 0.02] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu w10 t0 (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.01 [0.01, 0.01] schur-pcg dilu1 eta0.3 (3) | 0.03 [0.03, 0.03] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 0.62 slower | 0.63 slower | 0.70 slower | 0.70 slower | 0.68 slower |
| par_cyl 32 1e-03 smooth | 0.0001 | 0.03 [0.03, 0.03] spancut lu w0 t0 (3) | 0.03 [0.03, 0.03] spancut lu w10 t0 (3) | 0.04 [0.04, 0.04] spancut twolevel ml.5 nested alt (3) | 0.02 [0.02, 0.02] schur-pcg dilu1 eta0.3 (3) | 0.05 [0.05, 0.05] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 0.04 [0.04, 0.04] spancut twolevel ml.5 nested (3) | 0.68 slower | 0.65 slower | 0.75 slower | 0.75 slower | 0.60 slower |
| par_cyl 32 1e-03 smooth | 1e-06 | 0.04 [0.04, 0.04] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w10 t0 (3) | 0.05 [0.04, 0.05] spancut twolevel ml.5 nested alt (3) | 0.02 [0.02, 0.02] schur-pcg dilu1 eta0.1 (3) | 0.07 [0.06, 0.07] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 0.05 [0.05, 0.05] spancut twolevel ml.5 nested (3) | 0.58 slower | 0.57 slower | 0.63 slower | 0.63 slower | 0.52 slower |
| par_cyl 32 1e-04 smooth | 0.01 | 0.03 [0.02, 0.03] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu w10 t0 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested alt (3) | 0.03 [0.03, 0.03] schur-pcg dilu1 eta0.1 (3) | 0.20 [0.20, 0.20] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 1.23 faster | 1.34 faster | 1.40 faster | 1.40 faster | 1.15 tie |
| par_cyl 32 1e-04 smooth | 0.0001 | 0.05 [0.05, 0.05] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w5 t10 prox (3) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested alt (3) | 0.05 [0.05, 0.05] schur-pcg dilu1 eta0.3 (3) | 0.35 [0.35, 0.35] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.09 [0.09, 0.09] spancut twolevel ml.5 nested (3) | 0.93 tie | 1.22 faster | 1.22 faster | 1.22 faster | 0.63 slower |
| par_cyl 32 1e-04 smooth | 1e-06 | 0.10 [0.10, 0.10] spancut lu w0 t0 (3) | 0.08 [0.08, 0.08] spancut lu w0 t0 prox (3) | 0.14 [0.14, 0.14] spancut twolevel ml.5 nested alt (3) | 0.07 [0.07, 0.07] schur-pcg dilu1 eta0.3 (3) | 0.41 [0.41, 0.41] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.17 [0.17, 0.17] spancut twolevel ml.5 nested (3) | 0.72 slower | 0.86 tie | 0.86 tie | 0.86 tie | 0.50 slower |
| par_cyl 32 1e-05 smooth | 0.01 | 0.04 [0.04, 0.04] spancut lu w0 t0 (3) | 0.03 [0.03, 0.03] spancut lu w5 t10 prox (3) | 0.04 [0.04, 0.05] spancut twolevel ml.5 nested alt (3) | 0.07 [0.07, 0.07] schur-pcg dilu1 eta0.3 (3) | 1.17 [1.17, 1.20] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested (3) | 1.67 faster | 2.00 faster | 2.33 faster | 2.33 faster | 1.59 faster |
| par_cyl 32 1e-05 smooth | 0.0001 | 0.12 [0.12, 0.12] spancut lu w0 t0 (3) | 0.07 [0.07, 0.07] spancut lu w5 t10 prox (3) | 0.23 [0.23, 0.24] spancut twolevel ml.5 nested alt (3) | 0.15 [0.15, 0.15] schur-pcg dilu1 eta0.3 (3) | 2.42 [2.42, 2.47] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.30 [0.30, 0.30] spancut twolevel ml.5 nested (3) | 1.26 faster | 2.04 faster | 2.18 faster | 2.18 faster | 0.65 slower |
| par_cyl 32 1e-05 smooth | 1e-06 | 0.23 [0.23, 0.23] spancut lu w0 t0 (3) | 0.17 [0.17, 0.18] spancut lu w5 t10 prox (3) | 0.53 [0.52, 0.54] spancut twolevel ml.5 nested alt (3) | 0.16 [0.16, 0.16] schur-pcg dilu1 eta0.3 (3) | 9.12 [9.01, 9.24] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 0.72 [0.72, 0.73] spancut twolevel ml.5 nested (3) | 0.70 slower | 0.89 tie | 0.92 tie | 0.92 tie | 0.30 slower |
| par_cyl 32 1e-06 smooth | 0.01 | 0.08 [0.08, 0.08] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w5 t10 prox (3) | 0.07 [0.07, 0.07] spancut twolevel ml.5 nested alt (3) | 0.07 [0.07, 0.07] reduced-ssn-cg lu eta0.3 (3) | 0.87 [0.87, 0.87] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 0.08 [0.08, 0.08] spancut twolevel ml.5 nested (3) | 0.84 tie | 1.02 tie | 1.73 faster | 1.73 faster | 1.02 tie |
| par_cyl 32 1e-06 smooth | 0.0001 | 0.21 [0.21, 0.21] spancut lu w0 t0 (3) | 0.12 [0.12, 0.12] spancut lu w5 t10 prox (3) | 0.38 [0.38, 0.38] spancut twolevel ml.5 nested alt (3) | 0.26 [0.26, 0.26] schur-pcg dilu1 eta0.3 path (3) | -- | 0.43 [0.43, 0.44] spancut twolevel ml.5 nested (3) | 1.23 faster | 1.70 faster | 2.14 faster | 2.14 faster | 0.69 slower |
| par_cyl 32 1e-06 smooth | 1e-06 | 0.52 [0.52, 0.53] spancut lu w0 t0 (3) | 0.34 [0.33, 0.34] spancut lu w0 t0 prox (3) | 1.26 [1.25, 1.26] spancut twolevel ml.5 nested alt (3) | 0.27 [0.27, 0.27] schur-pcg dilu1 eta0.3 path (3) | -- | 2.08 [2.07, 2.10] spancut twolevel ml.5 nested (3) | 0.53 slower | 0.82 slower | 0.82 slower | 0.82 slower | 0.22 slower |
| par_partial 32 1e-03 smooth | 0.01 | 0.02 [0.02, 0.02] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu nested (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.02 [0.02, 0.02] reduced-ssn-cg lu eta0.3 (3) | 0.02 [0.02, 0.02] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested (3) | 0.94 tie | 0.92 tie | 1.10 tie | 1.10 tie | 1.09 tie |
| par_partial 32 1e-03 smooth | 0.0001 | 0.03 [0.03, 0.03] spancut lu w0 t0 (3) | 0.03 [0.02, 0.03] spancut lu w0 t0 prox (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.04 [0.04, 0.04] reduced-ssn-cg lu eta0.3 nested (3) | 0.04 [0.04, 0.04] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 1.46 faster | 1.57 faster | 1.57 faster | 1.59 faster | 1.59 faster |
| par_partial 32 1e-03 smooth | 1e-06 | 0.03 [0.03, 0.03] spancut lu w0 t0 (3) | 0.03 [0.03, 0.03] spancut lu w10 t10 (3) | 0.04 [0.04, 0.04] spancut twolevel ml.5 nested alt (3) | 0.05 [0.05, 0.05] reduced-ssn-cg lu eta0.3 (3) | 0.06 [0.06, 0.06] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 0.04 [0.04, 0.04] spancut twolevel ml.5 nested (3) | 1.68 faster | 1.77 faster | 1.78 faster | 1.78 faster | 1.53 faster |
| par_partial 32 1e-05 smooth | 0.01 | 0.03 [0.03, 0.03] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu w10 t0 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested alt (3) | 0.04 [0.04, 0.04] reduced-ssn-cg lu eta0.3 (3) | 0.04 [0.04, 0.04] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 1.11 tie | 1.12 tie | 1.56 faster | 1.56 faster | 1.50 faster |
| par_partial 32 1e-05 smooth | 0.0001 | 0.05 [0.05, 0.05] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w10 t0 (3) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested alt (3) | 0.20 [0.20, 0.20] reduced-ssn-cg lu eta0.3 (3) | 1.03 [1.02, 1.04] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.07 [0.07, 0.08] spancut twolevel ml.5 nested (3) | 4.12 faster | 3.74 faster | 4.85 faster | 4.85 faster | 3.17 faster |
| par_partial 32 1e-05 smooth | 1e-06 | 0.09 [0.09, 0.09] spancut lu w0 t0 (3) | 0.07 [0.07, 0.07] spancut lu w5 t10 prox (3) | 0.19 [0.19, 0.19] spancut twolevel ml.5 nested alt (3) | 0.30 [0.30, 0.30] reduced-ssn-cg lu eta0.3 (3) | 1.85 [1.85, 1.86] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.28 [0.28, 0.29] spancut twolevel ml.5 nested (3) | 3.39 faster | 3.79 faster | 4.22 faster | 4.22 faster | 1.56 faster |
| par_term_var 32 1e-03 rough | 0.01 | 0.02 [0.02, 0.02] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.04 [0.04, 0.04] reduced-ssn-cg lu eta0.3 nested (3) | 0.02 [0.02, 0.02] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.01 [0.01, 0.01] spancut twolevel ml.5 nested (3) | 1.04 tie | 0.96 tie | 1.04 tie | 1.04 tie | 0.99 tie |
| par_term_var 32 1e-03 rough | 0.0001 | 0.02 [0.02, 0.02] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu w10 t0 (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.04 [0.04, 0.04] reduced-ssn-cg lu eta0.3 nested (3) | 0.03 [0.03, 0.03] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested (3) | 1.20 tie | 1.16 tie | 1.25 faster | 1.27 faster | 1.27 faster |
| par_term_var 32 1e-03 rough | 1e-06 | 0.03 [0.03, 0.03] spancut lu w0 t0 (3) | 0.03 [0.03, 0.03] spancut lu w10 t0 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested alt (3) | 0.06 [0.06, 0.06] reduced-ssn-cg lu eta0.3 nested (3) | 0.04 [0.04, 0.04] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.03 [0.03, 0.03] spancut twolevel ml.5 nested (3) | 1.44 faster | 1.33 faster | 1.49 faster | 1.49 faster | 1.26 faster |
| par_term_var 32 1e-03 smooth | 0.01 | 0.02 [0.02, 0.03] spancut lu w0 t0 (3) | 0.02 [0.02, 0.02] spancut lu nested (3) | 0.02 [0.02, 0.02] spancut twolevel ml.5 nested alt (3) | 0.07 [0.07, 0.07] prox-schur-pcg dilu4 g0.3 (3) | 0.04 [0.04, 0.04] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.01 [0.01, 0.02] spancut twolevel ml.5 nested (3) | 1.51 faster | 1.13 tie | 1.56 faster | 2.15 faster | 2.15 faster |
| par_term_var 32 1e-03 smooth | 0.0001 | 0.07 [0.07, 0.07] spancut lu w0 t0 (3) | 0.06 [0.06, 0.07] spancut lu w10 t0 (3) | 0.06 [0.06, 0.06] spancut twolevel ml.5 nested alt (3) | 0.11 [0.10, 0.11] reduced-ssn-cg lu eta0.3 nested (3) | 0.06 [0.06, 0.06] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.07 [0.07, 0.07] spancut twolevel ml.5 nested (3) | 0.90 tie | 0.66 slower | 0.96 tie | 1.08 tie | 1.08 tie |
| par_term_var 32 1e-03 smooth | 1e-06 | 0.14 [0.13, 0.14] spancut lu w0 t0 (3) | 0.13 [0.12, 0.13] spancut lu w10 t10 (3) | 0.09 [0.09, 0.09] spancut twolevel ml.5 nested alt (3) | 0.15 [0.15, 0.15] reduced-ssn-cg lu eta0.3 nested (3) | 0.17 [0.17, 0.17] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.11 [0.11, 0.11] spancut twolevel ml.5 nested (3) | 1.09 tie | 0.75 slower | 1.18 tie | 1.55 faster | 1.55 faster |
| par_term_var 32 1e-04 smooth | 0.01 | 0.06 [0.06, 0.06] spancut lu w0 t0 (3) | 0.06 [0.06, 0.06] spancut lu w0 t0 (3) | 0.05 [0.05, 0.05] spancut twolevel ml.5 nested alt (3) | 0.26 [0.25, 0.26] reduced-ssn-cg lu eta0.3 nested (3) | 0.33 [0.33, 0.34] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.07 [0.07, 0.07] spancut twolevel ml.5 nested (3) | 4.48 faster | 3.05 faster | 4.48 faster | 5.26 faster | 5.26 faster |
| par_term_var 32 1e-04 smooth | 0.0001 | 0.25 [0.24, 0.25] spancut lu w0 t0 (3) | 0.22 [0.22, 0.22] spancut lu w10 t10 (3) | 0.16 [0.16, 0.17] spancut twolevel ml.5 nested alt (3) | 0.37 [0.37, 0.37] prox-schur-pcg dilu4 g0.3 (3) | 0.50 [0.50, 0.51] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.17 [0.17, 0.18] spancut twolevel ml.5 nested (3) | 1.50 faster | 0.89 tie | 1.69 faster | 2.27 faster | 2.27 faster |
| par_term_var 32 1e-04 smooth | 1e-06 | 0.43 [0.43, 0.44] spancut lu w0 t0 (3) | 0.37 [0.37, 0.38] spancut lu w10 t10 (3) | 0.31 [0.31, 0.32] spancut twolevel ml.5 nested alt (3) | 0.55 [0.55, 0.56] reduced-ssn-cg lu eta0.3 nested (3) | 0.61 [0.61, 0.63] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.32 [0.32, 0.33] spancut twolevel ml.5 nested (3) | 1.28 faster | 0.73 slower | 1.47 faster | 1.75 faster | 1.75 faster |
| par_bdry 32 1e-03 smooth | 0.01 | 0.06 [0.05, 0.06] spancut lu w0 t0 (3) | 0.03 [0.03, 0.03] spancut lu w0 t0 prox (3) | 0.05 [0.05, 0.05] spancut twolevel ml.5 nested alt (3) | 0.05 [0.05, 0.05] schur-pcg dilu1 eta0.3 (3) | 0.10 [0.10, 0.10] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.05 [0.05, 0.05] spancut twolevel ml.5 nested (3) | 0.96 tie | 1.74 faster | 1.74 faster | 1.74 faster | 1.08 tie |
| par_bdry 32 1e-03 smooth | 0.0001 | 0.10 [0.10, 0.10] spancut lu w0 t0 (3) | 0.06 [0.06, 0.06] spancut lu w0 t0 prox (3) | 0.11 [0.11, 0.11] spancut twolevel ml.5 nested alt (3) | 0.08 [0.08, 0.08] schur-pcg chol1 eta0.1 (3) | 0.19 [0.19, 0.19] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.10 [0.10, 0.11] spancut twolevel ml.5 nested (3) | 0.76 slower | 1.26 faster | 1.26 faster | 1.26 faster | 0.71 slower |
| par_bdry 32 1e-03 smooth | 1e-06 | 0.13 [0.13, 0.13] spancut lu w0 t0 (3) | 0.09 [0.09, 0.10] spancut lu w0 t0 prox (3) | 0.17 [0.17, 0.17] spancut twolevel ml.5 nested alt (3) | 0.11 [0.11, 0.11] schur-pcg chol1 eta0.1 (3) | 0.30 [0.29, 0.30] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.16 [0.16, 0.16] spancut twolevel ml.5 nested (3) | 0.86 tie | 1.17 tie | 1.17 tie | 1.17 tie | 0.67 slower |
| par_bdry 32 1e-04 smooth | 0.01 | 0.11 [0.11, 0.11] spancut lu w0 t0 (3) | 0.04 [0.04, 0.04] spancut lu w0 t0 prox (3) | 0.16 [0.16, 0.16] spancut twolevel ml.5 nested alt (3) | 0.17 [0.17, 0.17] schur-pcg dilu1 eta0.3 (3) | 2.04 [2.03, 2.04] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.18 [0.18, 0.18] spancut twolevel ml.5 nested (3) | 1.56 faster | 3.90 faster | 3.90 faster | 3.90 faster | 1.08 tie |
| par_bdry 32 1e-04 smooth | 0.0001 | 0.24 [0.24, 0.24] spancut lu w0 t0 (3) | 0.09 [0.09, 0.09] spancut lu w0 t0 prox (3) | 0.45 [0.45, 0.45] spancut twolevel ml.5 nested alt (3) | 0.23 [0.23, 0.23] schur-pcg dilu1 eta0.3 (3) | 2.61 [2.59, 2.61] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.46 [0.46, 0.46] spancut twolevel ml.5 nested (3) | 0.94 tie | 2.54 faster | 2.54 faster | 2.54 faster | 0.51 slower |
| par_bdry 32 1e-04 smooth | 1e-06 | 0.31 [0.31, 0.31] spancut lu w0 t0 (3) | 0.18 [0.18, 0.18] spancut lu w0 t0 prox (3) | 0.69 [0.69, 0.69] spancut twolevel ml.5 nested alt (3) | 0.29 [0.29, 0.29] schur-pcg dilu1 eta0.3 (3) | 2.89 [2.87, 2.89] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 0.83 [0.83, 0.83] spancut twolevel ml.5 nested (3) | 0.94 tie | 1.65 faster | 1.65 faster | 1.65 faster | 0.42 slower |
| par_bdry 32 1e-05 smooth | 0.01 | 0.17 [0.17, 0.17] spancut lu w0 t0 (3) | 0.06 [0.06, 0.06] spancut lu w0 t0 prox (3) | 0.42 [0.42, 0.42] spancut twolevel ml.5 nested alt (3) | 0.33 [0.33, 0.33] schur-pcg dilu1 eta0.3 (3) | -- | 0.47 [0.47, 0.47] spancut twolevel ml.5 nested (3) | 1.95 faster | 5.32 faster | 5.32 faster | 5.32 faster | 0.79 slower |
| par_bdry 32 1e-05 smooth | 0.0001 | 0.62 [0.62, 0.62] spancut lu w0 t0 (3) | 0.16 [0.16, 0.16] spancut lu w0 t0 prox (3) | 1.43 [1.43, 1.44] spancut twolevel ml.5 nested alt (3) | 1.05 [1.05, 1.05] schur-pcg chol1 eta0.1 (3) | -- | 2.68 [2.67, 2.68] spancut twolevel ml.5 nested (3) | 1.69 faster | 6.67 faster | 6.67 faster | 6.67 faster | 0.73 slower |
| par_bdry 32 1e-05 smooth | 1e-06 | 0.81 [0.81, 0.81] spancut lu w0 t0 (3) | 0.29 [0.29, 0.30] spancut lu w0 t0 prox (3) | 2.31 [2.31, 2.31] spancut twolevel ml.5 nested alt (3) | 1.05 [1.05, 1.05] schur-pcg chol1 eta0.1 (3) | -- | 4.69 [4.69, 4.69] spancut twolevel ml.5 nested (3) | 1.29 faster | 3.59 faster | 3.59 faster | 3.59 faster | 0.45 slower |
| par_cyl 128 1e-03 rough | 0.01 | 4.89 [4.85, 4.90] spancut lu w0 t0 (3) | 2.31 [2.28, 2.32] spancut lu nested (3) | 2.12 [2.11, 2.19] spancut twolevel ml.5 nested alt (3) | 0.92 [0.91, 0.92] schur-pcg dilu1 eta0.3 (3) | 1.04 [1.04, 1.08] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 1.25 [1.24, 1.29] spancut twolevel ml.5 nested (3) | 0.19 slower | 0.19 slower | 0.40 slower | 0.43 slower | 0.43 slower |
| par_cyl 128 1e-03 rough | 0.0001 | 7.28 [7.22, 7.28] spancut lu w0 t0 (3) | 5.45 [5.40, 5.46] spancut lu nested (3) | 3.87 [3.83, 4.00] spancut twolevel ml.5 nested alt (3) | 5.14 [5.09, 5.15] schur-pcg dilu4 eta0.3 (3) | 2.51 [2.48, 2.59] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 2.17 [2.15, 2.24] spancut twolevel ml.5 nested (3) | 0.35 slower | 0.30 slower | 0.46 slower | 0.65 slower | 0.65 slower |
| par_cyl 128 1e-03 rough | 1e-06 | 9.76 [9.69, 9.77] spancut lu w0 t0 (3) | 8.06 [8.01, 8.07] spancut lu nested (3) | 5.28 [5.23, 5.45] spancut twolevel ml.5 nested alt (3) | 10.0 [9.95, 10.1] schur-pcg dilu4 eta0.3 (3) | 3.35 [3.31, 3.44] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 3.12 [3.10, 3.21] spancut twolevel ml.5 nested (3) | 0.34 slower | 0.29 slower | 0.42 slower | 0.63 slower | 0.63 slower |
| par_cyl 128 1e-05 rough | 0.01 | 5.50 [5.47, 5.50] spancut lu w0 t0 (3) | 4.03 [4.03, 4.05] spancut lu nested prox (3) | 2.24 [2.22, 2.25] spancut twolevel ml.5 nested alt (3) | 1.81 [1.81, 1.82] schur-pcg dilu1 eta0.3 (3) | 14.5 [14.3, 14.5] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 2.84 [2.82, 2.85] spancut twolevel ml.5 nested (3) | 0.33 slower | 0.32 slower | 0.45 slower | 0.81 slower | 0.81 slower |
| par_cyl 128 1e-05 rough | 0.0001 | 9.37 [9.30, 9.39] spancut lu w0 t0 (3) | 9.11 [8.99, 9.12] spancut lu nested (3) | 5.93 [5.89, 5.97] spancut twolevel ml.5 nested alt (3) | 16.5 [16.1, 16.6] schur-pcg dilu1 eta0.3 (3) | 31.6 [31.1, 31.6] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 6.24 [6.18, 6.24] spancut twolevel ml.5 nested (3) | 1.76 faster | 1.65 faster | 1.81 faster | 2.78 faster | 2.78 faster |
| par_cyl 128 1e-05 rough | 1e-06 | 14.5 [14.3, 14.5] spancut lu w0 t0 (3) | 13.6 [13.4, 13.6] spancut lu nested (3) | 9.96 [9.90, 10.0] spancut twolevel ml.5 nested alt (3) | 21.4 [20.9, 21.4] schur-pcg dilu1 eta0.3 (3) | 42.1 [41.4, 42.1] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 9.85 [9.77, 9.86] spancut twolevel ml.5 nested (3) | 1.48 faster | 1.38 faster | 1.57 faster | 2.14 faster | 2.14 faster |
| par_cyl 128 1e-03 smooth | 0.01 | 2.47 [2.46, 2.47] spancut lu w0 t0 (3) | 1.21 [1.21, 1.23] spancut lu nested (3) | 1.60 [1.58, 1.60] spancut twolevel ml.5 nested alt (3) | 0.88 [0.84, 0.88] schur-pcg dilu1 eta0.3 (3) | 0.95 [0.93, 0.95] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 1.73 [1.71, 1.73] spancut twolevel ml.5 nested (3) | 0.36 slower | 0.34 slower | 0.72 slower | 0.72 slower | 0.55 slower |
| par_cyl 128 1e-03 smooth | 0.0001 | 3.69 [3.68, 3.70] spancut lu w0 t0 (3) | 2.61 [2.59, 2.61] spancut lu nested prox (3) | 2.45 [2.42, 2.46] spancut twolevel ml.5 nested alt (3) | 2.59 [2.55, 2.70] schur-pcg chol1 eta0.1 (3) | 1.23 [1.21, 1.23] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 2.19 [2.17, 2.19] spancut twolevel ml.5 nested (3) | 0.33 slower | 0.31 slower | 0.47 slower | 0.50 slower | 0.50 slower |
| par_cyl 128 1e-03 smooth | 1e-06 | 4.88 [4.86, 4.88] spancut lu w0 t0 (3) | 3.93 [3.90, 3.95] spancut lu nested (3) | 3.29 [3.24, 3.30] spancut twolevel ml.5 nested alt (3) | 3.11 [3.09, 3.11] reduced-ssn-cg lu eta0.3 nested (3) | 1.96 [1.93, 1.96] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 3.58 [3.55, 3.59] spancut twolevel ml.5 nested (3) | 0.40 slower | 0.40 slower | 0.50 slower | 0.60 slower | 0.60 slower |
| par_cyl 128 1e-04 smooth | 0.01 | 2.65 [2.65, 2.67] spancut lu w0 t0 (3) | 2.07 [2.05, 2.09] spancut lu nested (3) | 1.70 [1.69, 1.71] spancut twolevel ml.5 nested alt (3) | 0.96 [0.91, 0.96] schur-pcg dilu1 eta0.3 (3) | 3.80 [3.75, 3.82] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 2.43 [2.42, 2.44] spancut twolevel ml.5 nested (3) | 0.36 slower | 0.35 slower | 0.46 slower | 0.57 slower | 0.57 slower |
| par_cyl 128 1e-04 smooth | 0.0001 | 5.96 [5.92, 5.97] spancut lu w0 t0 (3) | 5.18 [5.11, 5.19] spancut lu nested (3) | 5.46 [5.43, 5.48] spancut twolevel ml.5 nested alt (3) | 5.70 [5.64, 5.71] schur-pcg dilu4 eta0.3 (3) | 7.88 [7.78, 7.93] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 4.05 [4.03, 4.07] spancut twolevel ml.5 nested (3) | 0.96 tie | 1.04 tie | 1.10 tie | 1.10 tie | 1.04 tie |
| par_cyl 128 1e-04 smooth | 1e-06 | 11.6 [11.5, 11.7] spancut lu w0 t0 (3) | 10.3 [10.2, 10.3] spancut lu nested (3) | 7.40 [7.36, 7.42] spancut twolevel ml.5 nested alt (3) | 7.45 [7.36, 7.45] schur-pcg dilu4 eta0.3 (3) | 9.07 [8.94, 9.12] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 5.77 [5.73, 5.79] spancut twolevel ml.5 nested (3) | 0.64 slower | 0.72 slower | 0.72 slower | 1.01 tie | 1.01 tie |
| par_cyl 128 1e-05 smooth | 0.01 | 3.25 [3.24, 3.29] spancut lu w0 t0 (3) | 2.53 [2.51, 2.58] spancut lu nested (3) | 2.27 [2.26, 2.28] spancut twolevel ml.5 nested alt (3) | 1.54 [1.53, 1.54] schur-pcg dilu1 eta0.3 (3) | 19.9 [19.7, 19.9] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 4.71 [4.67, 4.71] spancut twolevel ml.5 nested (3) | 0.47 slower | 0.38 slower | 0.61 slower | 0.68 slower | 0.68 slower |
| par_cyl 128 1e-05 smooth | 0.0001 | 11.8 [11.8, 12.0] spancut lu w0 t0 (3) | 8.14 [8.13, 8.15] spancut lu w0 t0 prox (3) | 17.0 [16.8, 17.0] spancut twolevel ml.5 nested alt (3) | 10.3 [10.3, 10.3] schur-pcg dilu4 eta0.3 (3) | 43.4 [42.8, 43.4] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 12.8 [12.7, 12.8] spancut twolevel ml.5 nested (3) | 0.87 tie | 1.27 faster | 1.27 faster | 1.27 faster | 0.61 slower |
| par_cyl 128 1e-05 smooth | 1e-06 | 25.9 [25.6, 26.4] spancut lu w0 t0 (3) | 23.5 [23.3, 23.8] spancut lu nested (3) | 25.4 [25.2, 25.4] spancut twolevel ml.5 nested alt (3) | 15.8 [15.7, 15.8] schur-pcg dilu4 eta0.3 (3) | 53.4 [52.6, 53.4] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 21.6 [21.5, 21.6] spancut twolevel ml.5 nested (3) | 0.61 slower | 0.60 slower | 0.67 slower | 0.67 slower | 0.62 slower |
| par_cyl 128 1e-06 smooth | 0.01 | 4.13 [4.06, 4.13] spancut lu w0 t0 (3) | 2.84 [2.82, 2.87] spancut lu nested prox (3) | 2.32 [2.30, 2.34] spancut twolevel ml.5 nested alt (3) | 3.66 [3.59, 3.68] schur-pcg dilu1 eta0.3 (3) | 39.1 [38.8, 39.2] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 4.37 [4.28, 4.38] spancut twolevel ml.5 nested (3) | 0.89 tie | 0.72 slower | 1.29 faster | 1.58 faster | 1.58 faster |
| par_cyl 128 1e-06 smooth | 0.0001 | 15.3 [15.2, 15.3] spancut lu w0 t0 (3) | 10.7 [10.6, 10.7] spancut lu w5 t10 prox (3) | 27.3 [27.0, 27.4] spancut twolevel ml.5 nested alt (3) | 41.2 [41.2, 41.3] schur-pcg dilu1 eta0.3 (3) | -- | 34.6 [34.1, 34.7] spancut twolevel ml.5 nested (3) | 2.70 faster | 3.80 faster | 3.87 faster | 3.87 faster | 1.51 faster |
| par_cyl 128 1e-06 smooth | 1e-06 | 47.3 [46.5, 47.6] spancut lu w0 t0 (3) | 38.7 [38.7, 38.9] spancut lu nested prox (3) | 74.2 [73.3, 74.4] spancut twolevel ml.5 nested alt (3) | 53.7 [53.6, 53.7] schur-pcg dilu1 eta0.3 (3) | -- | 82.4 [81.2, 82.7] spancut twolevel ml.5 nested (3) | 1.13 tie | 1.26 faster | 1.39 faster | 1.39 faster | 0.72 slower |
| par_partial 128 1e-03 smooth | 0.01 | 2.16 [2.12, 2.18] spancut lu w0 t0 (3) | 1.06 [1.05, 1.06] spancut lu nested (3) | 1.01 [1.01, 1.01] spancut twolevel ml.5 nested alt (3) | 1.08 [1.06, 1.08] reduced-ssn-cg lu eta0.3 nested (3) | 0.79 [0.79, 0.80] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 1.07 [1.06, 1.08] spancut twolevel ml.5 nested (3) | 0.37 slower | 0.33 slower | 0.74 slower | 0.78 slower | 0.78 slower |
| par_partial 128 1e-03 smooth | 0.0001 | 3.21 [3.16, 3.24] spancut lu w0 t0 (3) | 1.42 [1.40, 1.42] spancut lu nested (3) | 1.71 [1.71, 1.71] spancut twolevel ml.5 nested alt (3) | 1.08 [1.06, 1.08] reduced-ssn-cg lu eta0.3 nested (3) | 1.65 [1.63, 1.66] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 1.46 [1.45, 1.46] spancut twolevel ml.5 nested (3) | 0.34 slower | 0.35 slower | 0.76 slower | 0.76 slower | 0.63 slower |
| par_partial 128 1e-03 smooth | 1e-06 | 3.90 [3.83, 3.93] spancut lu w0 t0 (3) | 2.45 [2.40, 2.45] spancut lu nested (3) | 2.77 [2.77, 2.78] spancut twolevel ml.5 nested alt (3) | 3.18 [3.12, 3.18] reduced-ssn-cg lu eta0.3 nested (3) | 1.95 [1.92, 1.96] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 2.55 [2.53, 2.55] spancut twolevel ml.5 nested (3) | 0.50 slower | 0.50 slower | 0.80 slower | 0.80 slower | 0.70 slower |
| par_partial 128 1e-05 smooth | 0.01 | 2.34 [2.32, 2.36] spancut lu w0 t0 (3) | 1.31 [1.31, 1.31] spancut lu nested (3) | 1.02 [1.00, 1.02] spancut twolevel ml.5 nested alt (3) | 1.48 [1.46, 1.49] reduced-ssn-cg lu eta0.3 nested (3) | 1.31 [1.25, 1.31] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 1.07 [1.05, 1.07] spancut twolevel ml.5 nested (3) | 0.56 slower | 0.52 slower | 1.00 tie | 1.29 faster | 1.29 faster |
| par_partial 128 1e-05 smooth | 0.0001 | 3.71 [3.68, 3.74] spancut lu w0 t0 (3) | 1.98 [1.97, 1.98] spancut lu nested (3) | 2.16 [2.14, 2.17] spancut twolevel ml.5 nested alt (3) | 8.37 [8.27, 8.42] reduced-ssn-cg lu eta0.3 nested (3) | 6.33 [6.30, 6.41] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 2.31 [2.28, 2.33] spancut twolevel ml.5 nested (3) | 1.71 faster | 1.57 faster | 3.20 faster | 3.20 faster | 2.94 faster |
| par_partial 128 1e-05 smooth | 1e-06 | 5.04 [5.00, 5.09] spancut lu w0 t0 (3) | 4.61 [4.57, 4.62] spancut lu nested (3) | 4.18 [4.16, 4.20] spancut twolevel ml.5 nested alt (3) | 16.9 [16.5, 17.0] reduced-ssn-cg lu eta0.3 nested (3) | 20.7 [20.5, 21.0] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 4.22 [4.18, 4.24] spancut twolevel ml.5 nested (3) | 3.35 faster | 3.04 faster | 3.66 faster | 4.03 faster | 4.03 faster |
| par_term_var 128 1e-03 rough | 0.01 | 1.96 [1.95, 1.97] spancut lu w0 t0 (3) | 0.79 [0.78, 0.79] spancut lu nested (3) | 0.95 [0.95, 0.96] spancut twolevel ml.5 nested alt (3) | 0.85 [0.84, 0.85] reduced-ssn-cg lu eta0.3 nested (3) | 0.23 [0.23, 0.23] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 0.95 [0.94, 0.95] spancut twolevel ml.5 nested (3) | 0.12 slower | 0.11 slower | 0.29 slower | 0.29 slower | 0.24 slower |
| par_term_var 128 1e-03 rough | 0.0001 | 2.79 [2.78, 2.80] spancut lu w0 t0 (3) | 1.18 [1.17, 1.18] spancut lu nested (3) | 1.55 [1.55, 1.57] spancut twolevel ml.5 nested alt (3) | 2.03 [2.02, 2.05] reduced-ssn-cg lu eta0.3 nested (3) | 0.67 [0.67, 0.68] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 1.26 [1.25, 1.27] spancut twolevel ml.5 nested (3) | 0.24 slower | 0.22 slower | 0.57 slower | 0.57 slower | 0.43 slower |
| par_term_var 128 1e-03 rough | 1e-06 | 3.58 [3.58, 3.60] spancut lu w0 t0 (3) | 1.92 [1.91, 1.94] spancut lu nested (3) | 1.87 [1.86, 1.89] spancut twolevel ml.5 nested alt (3) | 2.03 [2.02, 2.05] reduced-ssn-cg lu eta0.3 nested (3) | 1.69 [1.68, 1.72] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 1.57 [1.56, 1.58] spancut twolevel ml.5 nested (3) | 0.47 slower | 0.45 slower | 0.88 tie | 0.91 tie | 0.91 tie |
| par_term_var 128 1e-03 smooth | 0.01 | 3.23 [3.23, 3.24] spancut lu w0 t0 (3) | 1.18 [1.16, 1.19] spancut lu nested (3) | 0.95 [0.94, 0.96] spancut twolevel ml.5 nested alt (3) | 3.08 [3.06, 3.11] reduced-ssn-cg lu eta0.3 nested (3) | 0.48 [0.48, 0.48] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 1.06 [1.05, 1.07] spancut twolevel ml.5 nested (3) | 0.15 slower | 0.12 slower | 0.41 slower | 0.51 slower | 0.51 slower |
| par_term_var 128 1e-03 smooth | 0.0001 | 8.78 [8.77, 8.84] spancut lu w0 t0 (3) | 3.25 [3.24, 3.27] spancut lu nested (3) | 3.02 [2.98, 3.02] spancut twolevel ml.5 nested alt (3) | 8.48 [8.43, 8.50] reduced-ssn-cg lu eta0.3 nested (3) | 1.28 [1.28, 1.28] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 2.48 [2.45, 2.49] spancut twolevel ml.5 nested (3) | 0.15 slower | 0.11 slower | 0.39 slower | 0.42 slower | 0.42 slower |
| par_term_var 128 1e-03 smooth | 1e-06 | 16.9 [16.9, 17.0] spancut lu w0 t0 (3) | 10.4 [10.3, 10.5] spancut lu nested (3) | 5.67 [5.57, 5.67] spancut twolevel ml.5 nested alt (3) | 15.9 [15.9, 16.0] reduced-ssn-cg lu eta0.3 nested (3) | 4.15 [4.13, 4.16] newton twolevel eta0.3 ml0.2 ctol0.01 (3) | 4.06 [4.01, 4.07] spancut twolevel ml.5 nested (3) | 0.25 slower | 0.17 slower | 0.40 slower | 0.73 slower | 0.73 slower |
| par_term_var 128 1e-04 smooth | 0.01 | 7.60 [7.50, 7.61] spancut lu w0 t0 (3) | 2.87 [2.84, 2.90] spancut lu nested (3) | 1.84 [1.83, 1.85] spancut twolevel ml.5 nested alt (3) | 8.32 [8.29, 8.35] prox-schur-pcg dilu4 g0.3 (3) | 4.46 [4.44, 4.48] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 2.04 [2.03, 2.05] spancut twolevel ml.5 nested (3) | 0.59 slower | 0.48 slower | 1.55 faster | 2.43 faster | 2.43 faster |
| par_term_var 128 1e-04 smooth | 0.0001 | 28.8 [28.4, 28.9] spancut lu w0 t0 (3) | 12.5 [12.5, 12.6] spancut lu nested (3) | 10.5 [10.5, 10.6] spancut twolevel ml.5 nested alt (3) | 19.3 [19.0, 19.4] prox-schur-pcg chol1 g0.3 (3) | 18.9 [18.9, 19.1] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 9.87 [9.83, 9.89] spancut twolevel ml.5 nested (3) | 0.66 slower | 0.39 slower | 1.51 faster | 1.80 faster | 1.80 faster |
| par_term_var 128 1e-04 smooth | 1e-06 | 53.3 [52.7, 53.6] spancut lu w0 t0 (3) | 33.9 [33.6, 34.1] spancut lu nested (3) | 22.2 [22.1, 22.3] spancut twolevel ml.5 nested alt (3) | 44.8 [44.2, 44.9] reduced-ssn-cg lu eta0.3 nested (3) | 18.9 [18.9, 19.1] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 16.5 [16.4, 16.5] spancut twolevel ml.5 nested (3) | 0.36 slower | 0.21 slower | 0.56 slower | 0.85 tie | 0.85 tie |
| par_bdry 128 1e-03 smooth | 0.01 | 7.11 [7.07, 7.14] spancut lu w0 t0 (3) | 1.44 [1.43, 1.45] spancut lu nested prox (3) | 1.72 [1.71, 1.72] spancut twolevel ml.5 nested alt (3) | 2.08 [2.05, 2.09] schur-pcg dilu1 eta0.3 (3) | 1.65 [1.62, 1.66] newton twolevel eta0.1 ml0.2 ctol0.1 (3) | 1.79 [1.79, 1.79] spancut twolevel ml.5 nested (3) | 0.23 slower | 0.44 slower | 1.15 tie | 1.15 tie | 0.96 tie |
| par_bdry 128 1e-03 smooth | 0.0001 | 13.0 [12.9, 13.0] spancut lu w0 t0 (3) | 4.89 [4.87, 4.93] spancut lu nested (3) | 3.51 [3.47, 3.51] spancut twolevel ml.5 nested alt (3) | 9.01 [9.01, 9.10] schur-pcg chol1 eta0.3 (3) | 3.36 [3.36, 3.41] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 2.84 [2.83, 2.84] spancut twolevel ml.5 nested (3) | 0.26 slower | 0.45 slower | 0.69 slower | 0.96 tie | 0.96 tie |
| par_bdry 128 1e-03 smooth | 1e-06 | 16.5 [16.3, 16.5] spancut lu w0 t0 (3) | 8.64 [8.60, 8.71] spancut lu nested (3) | 5.35 [5.29, 5.35] spancut twolevel ml.5 nested alt (3) | 16.0 [15.9, 16.1] reduced-ssn-cg lu eta0.3 nested (3) | 6.09 [6.07, 6.14] newton twolevel eta0.3 ml0.2 ctol0.1 (3) | 4.49 [4.48, 4.49] spancut twolevel ml.5 nested (3) | 0.37 slower | 0.52 slower | 0.71 slower | 1.14 tie | 1.14 tie |
| par_bdry 128 1e-04 smooth | 0.01 | 12.7 [12.6, 12.7] spancut lu w0 t0 (3) | 3.37 [3.37, 3.39] spancut lu nested prox (3) | 5.19 [5.18, 5.19] spancut twolevel ml.5 nested alt (3) | 18.6 [18.3, 18.6] schur-pcg hypre1 eta0.3 (3) | 34.1 [33.9, 34.1] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 4.13 [4.12, 4.13] spancut twolevel ml.5 nested (3) | 1.47 faster | 3.55 faster | 5.50 faster | 5.50 faster | 3.58 faster |
| par_bdry 128 1e-04 smooth | 0.0001 | 28.5 [28.4, 28.5] spancut lu w0 t0 (3) | 10.7 [10.7, 10.7] spancut lu w0 t0 prox (3) | 13.0 [13.0, 13.1] spancut twolevel ml.5 nested alt (3) | 28.1 [27.8, 28.2] schur-pcg hypre1 eta0.3 (3) | 47.4 [47.2, 47.5] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 11.3 [11.3, 11.3] spancut twolevel ml.5 nested (3) | 0.99 tie | 2.63 faster | 2.63 faster | 2.63 faster | 2.16 faster |
| par_bdry 128 1e-04 smooth | 1e-06 | 37.0 [37.0, 37.1] spancut lu w0 t0 (3) | 21.4 [21.4, 21.4] spancut lu w0 t0 prox (3) | 20.5 [20.5, 20.6] spancut twolevel ml.5 nested alt (3) | 33.8 [33.4, 33.8] schur-pcg hypre1 eta0.3 (3) | 58.0 [57.8, 58.1] newton twolevel eta0.3 ml0.5 ctol0.1 (3) | 17.4 [17.3, 17.4] spancut twolevel ml.5 nested (3) | 0.91 tie | 1.58 faster | 1.58 faster | 1.65 faster | 1.65 faster |
| par_bdry 128 1e-05 smooth | 0.01 | 16.7 [16.5, 16.9] spancut lu w0 t0 (3) | 5.79 [5.78, 5.79] spancut lu nested prox (3) | 15.9 [15.8, 16.2] spancut twolevel ml.5 nested alt (3) | 81.0 [81.0, 82.3] schur-pcg dilu1 eta0.3 (3) | -- | 19.9 [19.9, 20.0] spancut twolevel ml.5 nested (3) | 4.86 faster | 13.5 faster | 14.0 faster | 14.0 faster | 5.09 faster |
| par_bdry 128 1e-05 smooth | 0.0001 | 61.9 [61.5, 62.8] spancut lu w0 t0 (3) | 16.2 [16.2, 16.3] spancut lu w0 t0 prox (3) | 73.5 [72.9, 74.4] spancut twolevel ml.5 nested alt (3) | 115 [114, 116] schur-pcg hypre1 eta0.3 (3) | -- | 87.2 [86.6, 87.7] spancut twolevel ml.5 nested (3) | 1.86 faster | 7.10 faster | 7.10 faster | 7.10 faster | 1.57 faster |
| par_bdry 128 1e-05 smooth | 1e-06 | 84.9 [84.4, 86.1] spancut lu w0 t0 (3) | 36.3 [36.3, 36.5] spancut lu w0 t0 prox (3) | 132 [131, 134] spancut twolevel ml.5 nested alt (3) | 129 [127, 129] schur-pcg hypre1 eta0.3 (3) | -- | 163 [162, 165] spancut twolevel ml.5 nested (3) | 1.51 faster | 3.54 faster | 3.54 faster | 3.54 faster | 0.97 tie |

### Rows where the fixed variant (full memory) and the best variant with guarantee give a different verdict: 50

| row | gap | fixed variant | best variant | best variant is |
|---|---|---|---|---|
| par_cyl 64 1e-03 rough | 0.0001 | 0.59 slower | 0.93 tie | spancut twolevel ml.5 nested alt |
| par_cyl 64 1e-03 rough | 1e-06 | 0.61 slower | 1.07 tie | spancut twolevel ml.5 nested alt |
| par_cyl 64 1e-03 smooth | 0.01 | 0.50 slower | 1.05 tie | spancut twolevel ml.5 nested alt |
| par_cyl 64 1e-03 smooth | 0.0001 | 0.78 slower | 1.13 tie | spancut twolevel ml.5 nested alt |
| par_cyl 64 1e-03 smooth | 1e-06 | 0.93 tie | 1.31 faster | spancut twolevel ml.5 nested alt |
| par_cyl 64 1e-04 smooth | 0.01 | 0.56 slower | 0.85 tie | spancut twolevel ml.5 nested alt |
| par3d_cyl 16 1e-05 smooth | 0.0001 | 0.32 slower | 0.89 tie | spancut icc w5 t10 prox |
| par_partial 64 1e-03 smooth | 0.01 | 0.40 slower | 0.95 tie | spancut twolevel ml.5 nested alt |
| par_partial 64 1e-03 smooth | 0.0001 | 0.82 slower | 1.64 faster | spancut twolevel ml.5 nested alt |
| par_partial 64 1e-03 smooth | 1e-06 | 0.83 slower | 1.22 faster | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-03 rough | 1e-06 | 0.59 slower | 0.87 tie | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-03 smooth | 0.01 | 0.37 slower | 1.24 faster | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-03 smooth | 0.0001 | 0.63 slower | 1.30 faster | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-03 smooth | 1e-06 | 0.64 slower | 1.42 faster | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-04 smooth | 0.0001 | 0.59 slower | 1.22 faster | spancut twolevel ml.5 nested alt |
| par_term_var 64 1e-04 smooth | 1e-06 | 0.65 slower | 1.24 faster | spancut twolevel ml.5 nested alt |
| par_bdry 64 1e-03 smooth | 0.01 | 0.66 slower | 1.86 faster | spancut twolevel ml.5 nested alt |
| par_bdry 64 1e-03 smooth | 0.0001 | 0.69 slower | 1.42 faster | spancut twolevel ml.5 nested alt |
| par_bdry 64 1e-03 smooth | 1e-06 | 0.84 tie | 1.51 faster | spancut twolevel ml.5 nested alt |
| par_bdry 64 1e-04 smooth | 0.0001 | 1.13 tie | 3.34 faster | spancut lu w0 t0 prox |
| par_bdry 64 1e-04 smooth | 1e-06 | 0.96 tie | 1.76 faster | spancut lu w0 t0 prox |
| par_bdry 64 1e-05 smooth | 1e-06 | 1.14 tie | 2.91 faster | spancut lu w0 t0 prox |
| par_cyl 32 1e-05 rough | 0.01 | 1.07 tie | 1.38 faster | spancut lu w5 t10 prox |
| par_cyl 32 1e-05 rough | 0.0001 | 1.05 tie | 1.31 faster | spancut lu w5 t10 prox |
| par_cyl 32 1e-05 rough | 1e-06 | 0.78 slower | 1.05 tie | spancut lu w5 t10 prox |
| par_cyl 32 1e-04 smooth | 0.0001 | 0.93 tie | 1.22 faster | spancut lu w5 t10 prox |
| par_cyl 32 1e-04 smooth | 1e-06 | 0.72 slower | 0.86 tie | spancut lu w0 t0 prox |
| par_cyl 32 1e-05 smooth | 1e-06 | 0.70 slower | 0.92 tie | spancut lu w5 t10 prox |
| par_cyl 32 1e-06 smooth | 0.01 | 0.84 tie | 1.73 faster | spancut lu w5 t10 prox |
| par_partial 32 1e-05 smooth | 0.01 | 1.11 tie | 1.56 faster | spancut lu w10 t0 |
| par_term_var 32 1e-03 rough | 0.0001 | 1.20 tie | 1.27 faster | spancut twolevel ml.5 nested alt |
| par_term_var 32 1e-03 smooth | 1e-06 | 1.09 tie | 1.55 faster | spancut twolevel ml.5 nested alt |
| par_bdry 32 1e-03 smooth | 0.01 | 0.96 tie | 1.74 faster | spancut lu w0 t0 prox |
| par_bdry 32 1e-03 smooth | 0.0001 | 0.76 slower | 1.26 faster | spancut lu w0 t0 prox |
| par_bdry 32 1e-04 smooth | 0.0001 | 0.94 tie | 2.54 faster | spancut lu w0 t0 prox |
| par_bdry 32 1e-04 smooth | 1e-06 | 0.94 tie | 1.65 faster | spancut lu w0 t0 prox |
| par_cyl 128 1e-04 smooth | 1e-06 | 0.64 slower | 1.01 tie | spancut twolevel ml.5 nested alt |
| par_cyl 128 1e-05 smooth | 0.0001 | 0.87 tie | 1.27 faster | spancut lu w0 t0 prox |
| par_cyl 128 1e-06 smooth | 0.01 | 0.89 tie | 1.58 faster | spancut twolevel ml.5 nested alt |
| par_cyl 128 1e-06 smooth | 1e-06 | 1.13 tie | 1.39 faster | spancut lu nested prox |
| par_partial 128 1e-05 smooth | 0.01 | 0.56 slower | 1.29 faster | spancut twolevel ml.5 nested alt |
| par_term_var 128 1e-03 rough | 1e-06 | 0.47 slower | 0.91 tie | spancut twolevel ml.5 nested alt |
| par_term_var 128 1e-04 smooth | 0.01 | 0.59 slower | 2.43 faster | spancut twolevel ml.5 nested alt |
| par_term_var 128 1e-04 smooth | 0.0001 | 0.66 slower | 1.80 faster | spancut twolevel ml.5 nested alt |
| par_term_var 128 1e-04 smooth | 1e-06 | 0.36 slower | 0.85 tie | spancut twolevel ml.5 nested alt |
| par_bdry 128 1e-03 smooth | 0.01 | 0.23 slower | 1.15 tie | spancut lu nested prox |
| par_bdry 128 1e-03 smooth | 0.0001 | 0.26 slower | 0.96 tie | spancut twolevel ml.5 nested alt |
| par_bdry 128 1e-03 smooth | 1e-06 | 0.37 slower | 1.14 tie | spancut twolevel ml.5 nested alt |
| par_bdry 128 1e-04 smooth | 0.0001 | 0.99 tie | 2.63 faster | spancut lu w0 t0 prox |
| par_bdry 128 1e-04 smooth | 1e-06 | 0.91 tie | 1.65 faster | spancut twolevel ml.5 nested alt |

### Variants without a guarantee, not counted as our method anywhere

| row | gap | time | variant | our best with guarantee | that / this | Newton / this |
|---|---|---|---|---|---|---|
| par_cyl 64 1e-03 rough | 0.01 | 0.11 | spancut twolevel ml.5 nested | 0.20 | 1.78 | 1.27 |
| par_cyl 64 1e-03 rough | 0.0001 | 0.25 | spancut twolevel ml.5 nested | 0.33 | 1.32 | 1.23 |
| par_cyl 64 1e-03 rough | 1e-06 | 0.32 | spancut twolevel ml.5 nested | 0.40 | 1.24 | 1.32 |
| par_cyl 64 1e-05 rough | 0.01 | 0.38 | spancut twolevel ml.5 nested | 0.33 | 0.88 | 1.43 |
| par_cyl 64 1e-05 rough | 0.0001 | 0.88 | spancut twolevel ml.5 nested | 0.79 | 0.89 | 1.43 |
| par_cyl 64 1e-05 rough | 1e-06 | 1.56 | spancut twolevel ml.5 nested | 1.29 | 0.82 | 0.99 |
| par_cyl 64 1e-03 smooth | 0.01 | 0.13 | spancut twolevel ml.5 nested | 0.09 | 0.64 | 0.68 |
| par_cyl 64 1e-03 smooth | 0.0001 | 0.21 | spancut twolevel ml.5 nested | 0.18 | 0.88 | 0.99 |
| par_cyl 64 1e-03 smooth | 1e-06 | 0.24 | spancut twolevel ml.5 nested | 0.24 | 0.99 | 1.30 |
| par_cyl 64 1e-04 smooth | 0.01 | 0.21 | spancut twolevel ml.5 nested | 0.13 | 0.63 | 0.53 |
| par_cyl 64 1e-04 smooth | 0.0001 | 0.47 | spancut twolevel ml.5 nested | 0.40 | 0.85 | 0.82 |
| par_cyl 64 1e-04 smooth | 1e-06 | 0.67 | spancut twolevel ml.5 nested | 0.73 | 1.09 | 0.88 |
| par_cyl 64 1e-05 smooth | 0.01 | 0.35 | spancut twolevel ml.5 nested | 0.21 | 0.60 | 0.72 |
| par_cyl 64 1e-05 smooth | 0.0001 | 1.67 | spancut twolevel ml.5 nested | 0.60 | 0.36 | 0.41 |
| par_cyl 64 1e-05 smooth | 1e-06 | 3.40 | spancut twolevel ml.5 nested | 1.79 | 0.53 | 0.29 |
| par_cyl 64 1e-06 smooth | 0.01 | 0.48 | spancut twolevel ml.5 nested | 0.34 | 0.71 | 3.43 |
| par_cyl 64 1e-06 smooth | 0.0001 | 3.89 | spancut twolevel ml.5 nested | 0.82 | 0.21 | 0.47 |
| par_cyl 64 1e-06 smooth | 1e-06 | 15.8 | spancut twolevel ml.5 nested | 3.38 | 0.21 | 0.13 |
| par3d_cyl 16 1e-03 smooth | 0.01 | 0.08 | spancut twolevel ml.5 nested | 0.06 | 0.70 | 0.40 |
| par3d_cyl 16 1e-03 smooth | 0.0001 | 0.14 | spancut twolevel ml.5 nested | 0.10 | 0.73 | 0.32 |
| par3d_cyl 16 1e-03 smooth | 1e-06 | 0.18 | spancut twolevel ml.5 nested | 0.16 | 0.88 | 0.29 |
| par3d_cyl 16 1e-05 smooth | 0.01 | 0.22 | spancut twolevel ml.5 nested | 0.12 | 0.55 | 1.47 |
| par3d_cyl 16 1e-05 smooth | 0.0001 | 1.09 | spancut twolevel ml.5 nested | 0.37 | 0.34 | 0.30 |
| par3d_cyl 16 1e-05 smooth | 1e-06 | 2.57 | spancut twolevel ml.5 nested | 0.69 | 0.27 | 0.13 |
| par_partial 64 1e-03 smooth | 0.01 | 0.10 | spancut twolevel ml.5 nested | 0.07 | 0.70 | 0.66 |
| par_partial 64 1e-03 smooth | 0.0001 | 0.15 | spancut twolevel ml.5 nested | 0.11 | 0.77 | 1.25 |
| par_partial 64 1e-03 smooth | 1e-06 | 0.20 | spancut twolevel ml.5 nested | 0.18 | 0.92 | 1.12 |
| par_partial 64 1e-05 smooth | 0.01 | 0.09 | spancut twolevel ml.5 nested | 0.08 | 0.88 | 3.39 |
| par_partial 64 1e-05 smooth | 0.0001 | 0.24 | spancut twolevel ml.5 nested | 0.23 | 0.98 | 4.69 |
| par_partial 64 1e-05 smooth | 1e-06 | 0.94 | spancut twolevel ml.5 nested | 0.41 | 0.44 | 2.41 |
| par_term_var 64 1e-03 rough | 0.01 | 0.06 | spancut twolevel ml.5 nested | 0.07 | 1.05 | 0.51 |
| par_term_var 64 1e-03 rough | 0.0001 | 0.10 | spancut twolevel ml.5 nested | 0.10 | 0.99 | 0.60 |
| par_term_var 64 1e-03 rough | 1e-06 | 0.12 | spancut twolevel ml.5 nested | 0.15 | 1.26 | 1.10 |
| par_term_var 64 1e-03 smooth | 0.01 | 0.06 | spancut twolevel ml.5 nested | 0.06 | 0.99 | 1.23 |
| par_term_var 64 1e-03 smooth | 0.0001 | 0.29 | spancut twolevel ml.5 nested | 0.28 | 0.98 | 1.27 |
| par_term_var 64 1e-03 smooth | 1e-06 | 0.50 | spancut twolevel ml.5 nested | 0.52 | 1.04 | 1.48 |
| par_term_var 64 1e-04 smooth | 0.01 | 0.23 | spancut twolevel ml.5 nested | 0.23 | 1.01 | 3.20 |
| par_term_var 64 1e-04 smooth | 0.0001 | 0.94 | spancut twolevel ml.5 nested | 1.04 | 1.10 | 1.34 |
| par_term_var 64 1e-04 smooth | 1e-06 | 2.07 | spancut twolevel ml.5 nested | 2.18 | 1.05 | 1.30 |
| par_bdry 64 1e-03 smooth | 0.01 | 0.16 | spancut twolevel ml.5 nested | 0.16 | 0.99 | 1.85 |
| par_bdry 64 1e-03 smooth | 0.0001 | 0.35 | spancut twolevel ml.5 nested | 0.39 | 1.12 | 1.59 |
| par_bdry 64 1e-03 smooth | 1e-06 | 0.56 | spancut twolevel ml.5 nested | 0.61 | 1.10 | 1.65 |
| par_bdry 64 1e-04 smooth | 0.01 | 0.70 | spancut twolevel ml.5 nested | 0.33 | 0.48 | 3.35 |
| par_bdry 64 1e-04 smooth | 0.0001 | 1.79 | spancut twolevel ml.5 nested | 0.71 | 0.40 | 1.32 |
| par_bdry 64 1e-04 smooth | 1e-06 | 2.93 | spancut twolevel ml.5 nested | 1.50 | 0.51 | 0.90 |
| par_bdry 64 1e-05 smooth | 0.01 | 1.81 | spancut twolevel ml.5 nested | 0.39 | 0.22 | 3.13 |
| par_bdry 64 1e-05 smooth | 0.0001 | 14.3 | spancut twolevel ml.5 nested | 1.15 | 0.08 | 0.59 |
| par_bdry 64 1e-05 smooth | 1e-06 | 29.7 | spancut twolevel ml.5 nested | 2.89 | 0.10 | 0.28 |
| par_cyl 32 1e-03 rough | 0.01 | 0.03 | spancut twolevel ml.5 nested | 0.04 | 1.06 | 0.69 |
| par_cyl 32 1e-03 rough | 0.0001 | 0.06 | spancut twolevel ml.5 nested | 0.06 | 1.08 | 0.53 |
| par_cyl 32 1e-03 rough | 1e-06 | 0.07 | spancut twolevel ml.5 nested | 0.08 | 1.04 | 0.63 |
| par_cyl 32 1e-05 rough | 0.01 | 0.14 | spancut twolevel ml.5 nested | 0.05 | 0.35 | 0.48 |
| par_cyl 32 1e-05 rough | 0.0001 | 0.34 | spancut twolevel ml.5 nested | 0.11 | 0.34 | 0.45 |
| par_cyl 32 1e-05 rough | 1e-06 | 0.62 | spancut twolevel ml.5 nested | 0.18 | 0.28 | 0.30 |
| par_cyl 32 1e-03 smooth | 0.01 | 0.03 | spancut twolevel ml.5 nested | 0.02 | 0.77 | 0.54 |
| par_cyl 32 1e-03 smooth | 0.0001 | 0.04 | spancut twolevel ml.5 nested | 0.03 | 0.78 | 0.58 |
| par_cyl 32 1e-03 smooth | 1e-06 | 0.05 | spancut twolevel ml.5 nested | 0.04 | 0.76 | 0.48 |
| par_cyl 32 1e-04 smooth | 0.01 | 0.03 | spancut twolevel ml.5 nested | 0.02 | 0.68 | 0.95 |
| par_cyl 32 1e-04 smooth | 0.0001 | 0.09 | spancut twolevel ml.5 nested | 0.04 | 0.44 | 0.54 |
| par_cyl 32 1e-04 smooth | 1e-06 | 0.17 | spancut twolevel ml.5 nested | 0.08 | 0.48 | 0.41 |
| par_cyl 32 1e-05 smooth | 0.01 | 0.06 | spancut twolevel ml.5 nested | 0.03 | 0.47 | 1.11 |
| par_cyl 32 1e-05 smooth | 0.0001 | 0.30 | spancut twolevel ml.5 nested | 0.07 | 0.23 | 0.50 |
| par_cyl 32 1e-05 smooth | 1e-06 | 0.72 | spancut twolevel ml.5 nested | 0.17 | 0.24 | 0.22 |
| par_cyl 32 1e-06 smooth | 0.01 | 0.08 | spancut twolevel ml.5 nested | 0.04 | 0.48 | 0.83 |
| par_cyl 32 1e-06 smooth | 0.0001 | 0.43 | spancut twolevel ml.5 nested | 0.12 | 0.28 | 0.61 |
| par_cyl 32 1e-06 smooth | 1e-06 | 2.08 | spancut twolevel ml.5 nested | 0.34 | 0.16 | 0.13 |
| par_partial 32 1e-03 smooth | 0.01 | 0.02 | spancut twolevel ml.5 nested | 0.02 | 0.93 | 1.02 |
| par_partial 32 1e-03 smooth | 0.0001 | 0.03 | spancut twolevel ml.5 nested | 0.02 | 0.98 | 1.56 |
| par_partial 32 1e-03 smooth | 1e-06 | 0.04 | spancut twolevel ml.5 nested | 0.03 | 0.81 | 1.44 |
| par_partial 32 1e-05 smooth | 0.01 | 0.03 | spancut twolevel ml.5 nested | 0.02 | 0.94 | 1.48 |
| par_partial 32 1e-05 smooth | 0.0001 | 0.07 | spancut twolevel ml.5 nested | 0.04 | 0.55 | 2.65 |
| par_partial 32 1e-05 smooth | 1e-06 | 0.28 | spancut twolevel ml.5 nested | 0.07 | 0.25 | 1.07 |
| par_term_var 32 1e-03 rough | 0.01 | 0.01 | spancut twolevel ml.5 nested | 0.02 | 1.18 | 1.23 |
| par_term_var 32 1e-03 rough | 0.0001 | 0.02 | spancut twolevel ml.5 nested | 0.02 | 0.94 | 1.19 |
| par_term_var 32 1e-03 rough | 1e-06 | 0.03 | spancut twolevel ml.5 nested | 0.03 | 0.96 | 1.43 |
| par_term_var 32 1e-03 smooth | 0.01 | 0.01 | spancut twolevel ml.5 nested | 0.02 | 1.15 | 2.48 |
| par_term_var 32 1e-03 smooth | 0.0001 | 0.07 | spancut twolevel ml.5 nested | 0.06 | 0.81 | 0.87 |
| par_term_var 32 1e-03 smooth | 1e-06 | 0.11 | spancut twolevel ml.5 nested | 0.09 | 0.84 | 1.30 |
| par_term_var 32 1e-04 smooth | 0.01 | 0.07 | spancut twolevel ml.5 nested | 0.05 | 0.73 | 3.86 |
| par_term_var 32 1e-04 smooth | 0.0001 | 0.17 | spancut twolevel ml.5 nested | 0.16 | 0.93 | 2.12 |
| par_term_var 32 1e-04 smooth | 1e-06 | 0.32 | spancut twolevel ml.5 nested | 0.31 | 0.97 | 1.70 |
| par_bdry 32 1e-03 smooth | 0.01 | 0.05 | spancut twolevel ml.5 nested | 0.03 | 0.66 | 1.14 |
| par_bdry 32 1e-03 smooth | 0.0001 | 0.10 | spancut twolevel ml.5 nested | 0.06 | 0.58 | 0.74 |
| par_bdry 32 1e-03 smooth | 1e-06 | 0.16 | spancut twolevel ml.5 nested | 0.09 | 0.59 | 0.70 |
| par_bdry 32 1e-04 smooth | 0.01 | 0.18 | spancut twolevel ml.5 nested | 0.04 | 0.25 | 0.96 |
| par_bdry 32 1e-04 smooth | 0.0001 | 0.46 | spancut twolevel ml.5 nested | 0.09 | 0.20 | 0.50 |
| par_bdry 32 1e-04 smooth | 1e-06 | 0.83 | spancut twolevel ml.5 nested | 0.18 | 0.21 | 0.35 |
| par_bdry 32 1e-05 smooth | 0.01 | 0.47 | spancut twolevel ml.5 nested | 0.06 | 0.13 | 0.71 |
| par_bdry 32 1e-05 smooth | 0.0001 | 2.68 | spancut twolevel ml.5 nested | 0.16 | 0.06 | 0.39 |
| par_bdry 32 1e-05 smooth | 1e-06 | 4.69 | spancut twolevel ml.5 nested | 0.29 | 0.06 | 0.22 |
| par_cyl 128 1e-03 rough | 0.01 | 1.25 | spancut twolevel ml.5 nested | 2.12 | 1.69 | 0.74 |
| par_cyl 128 1e-03 rough | 0.0001 | 2.17 | spancut twolevel ml.5 nested | 3.87 | 1.79 | 1.16 |
| par_cyl 128 1e-03 rough | 1e-06 | 3.12 | spancut twolevel ml.5 nested | 5.28 | 1.69 | 1.08 |
| par_cyl 128 1e-05 rough | 0.01 | 2.84 | spancut twolevel ml.5 nested | 2.24 | 0.79 | 0.64 |
| par_cyl 128 1e-05 rough | 0.0001 | 6.24 | spancut twolevel ml.5 nested | 5.93 | 0.95 | 2.64 |
| par_cyl 128 1e-05 rough | 1e-06 | 9.85 | spancut twolevel ml.5 nested | 9.96 | 1.01 | 2.17 |
| par_cyl 128 1e-03 smooth | 0.01 | 1.73 | spancut twolevel ml.5 nested | 1.21 | 0.70 | 0.51 |
| par_cyl 128 1e-03 smooth | 0.0001 | 2.19 | spancut twolevel ml.5 nested | 2.45 | 1.12 | 0.56 |
| par_cyl 128 1e-03 smooth | 1e-06 | 3.58 | spancut twolevel ml.5 nested | 3.29 | 0.92 | 0.55 |
| par_cyl 128 1e-04 smooth | 0.01 | 2.43 | spancut twolevel ml.5 nested | 1.70 | 0.70 | 0.40 |
| par_cyl 128 1e-04 smooth | 0.0001 | 4.05 | spancut twolevel ml.5 nested | 5.18 | 1.28 | 1.41 |
| par_cyl 128 1e-04 smooth | 1e-06 | 5.77 | spancut twolevel ml.5 nested | 7.40 | 1.28 | 1.29 |
| par_cyl 128 1e-05 smooth | 0.01 | 4.71 | spancut twolevel ml.5 nested | 2.27 | 0.48 | 0.33 |
| par_cyl 128 1e-05 smooth | 0.0001 | 12.8 | spancut twolevel ml.5 nested | 8.14 | 0.64 | 0.81 |
| par_cyl 128 1e-05 smooth | 1e-06 | 21.6 | spancut twolevel ml.5 nested | 23.5 | 1.09 | 0.73 |
| par_cyl 128 1e-06 smooth | 0.01 | 4.37 | spancut twolevel ml.5 nested | 2.32 | 0.53 | 0.84 |
| par_cyl 128 1e-06 smooth | 0.0001 | 34.6 | spancut twolevel ml.5 nested | 10.7 | 0.31 | 1.19 |
| par_cyl 128 1e-06 smooth | 1e-06 | 82.4 | spancut twolevel ml.5 nested | 38.7 | 0.47 | 0.65 |
| par_partial 128 1e-03 smooth | 0.01 | 1.07 | spancut twolevel ml.5 nested | 1.01 | 0.94 | 0.73 |
| par_partial 128 1e-03 smooth | 0.0001 | 1.46 | spancut twolevel ml.5 nested | 1.42 | 0.97 | 0.74 |
| par_partial 128 1e-03 smooth | 1e-06 | 2.55 | spancut twolevel ml.5 nested | 2.45 | 0.96 | 0.76 |
| par_partial 128 1e-05 smooth | 0.01 | 1.07 | spancut twolevel ml.5 nested | 1.02 | 0.95 | 1.23 |
| par_partial 128 1e-05 smooth | 0.0001 | 2.31 | spancut twolevel ml.5 nested | 1.98 | 0.85 | 2.74 |
| par_partial 128 1e-05 smooth | 1e-06 | 4.22 | spancut twolevel ml.5 nested | 4.18 | 0.99 | 3.99 |
| par_term_var 128 1e-03 rough | 0.01 | 0.95 | spancut twolevel ml.5 nested | 0.79 | 0.83 | 0.24 |
| par_term_var 128 1e-03 rough | 0.0001 | 1.26 | spancut twolevel ml.5 nested | 1.18 | 0.94 | 0.53 |
| par_term_var 128 1e-03 rough | 1e-06 | 1.57 | spancut twolevel ml.5 nested | 1.87 | 1.19 | 1.08 |
| par_term_var 128 1e-03 smooth | 0.01 | 1.06 | spancut twolevel ml.5 nested | 0.95 | 0.90 | 0.45 |
| par_term_var 128 1e-03 smooth | 0.0001 | 2.48 | spancut twolevel ml.5 nested | 3.02 | 1.22 | 0.52 |
| par_term_var 128 1e-03 smooth | 1e-06 | 4.06 | spancut twolevel ml.5 nested | 5.67 | 1.40 | 1.02 |
| par_term_var 128 1e-04 smooth | 0.01 | 2.04 | spancut twolevel ml.5 nested | 1.84 | 0.90 | 2.19 |
| par_term_var 128 1e-04 smooth | 0.0001 | 9.87 | spancut twolevel ml.5 nested | 10.5 | 1.06 | 1.92 |
| par_term_var 128 1e-04 smooth | 1e-06 | 16.5 | spancut twolevel ml.5 nested | 22.2 | 1.34 | 1.15 |
| par_bdry 128 1e-03 smooth | 0.01 | 1.79 | spancut twolevel ml.5 nested | 1.44 | 0.81 | 0.92 |
| par_bdry 128 1e-03 smooth | 0.0001 | 2.84 | spancut twolevel ml.5 nested | 3.51 | 1.24 | 1.18 |
| par_bdry 128 1e-03 smooth | 1e-06 | 4.49 | spancut twolevel ml.5 nested | 5.35 | 1.19 | 1.36 |
| par_bdry 128 1e-04 smooth | 0.01 | 4.13 | spancut twolevel ml.5 nested | 3.37 | 0.82 | 4.50 |
| par_bdry 128 1e-04 smooth | 0.0001 | 11.3 | spancut twolevel ml.5 nested | 10.7 | 0.95 | 2.49 |
| par_bdry 128 1e-04 smooth | 1e-06 | 17.4 | spancut twolevel ml.5 nested | 20.5 | 1.18 | 1.95 |
| par_bdry 128 1e-05 smooth | 0.01 | 19.9 | spancut twolevel ml.5 nested | 5.79 | 0.29 | 4.06 |
| par_bdry 128 1e-05 smooth | 0.0001 | 87.2 | spancut twolevel ml.5 nested | 16.2 | 0.19 | 1.32 |
| par_bdry 128 1e-05 smooth | 1e-06 | 163 | spancut twolevel ml.5 nested | 36.3 | 0.22 | 0.79 |

## Job `large3d`

**Complete.** Tasks in the plan: 544; ok: 544.  Processor: Intel(R) Xeon(R) 6530P.  Nodes: hpcc03.

### Disturbance

Rule: a run is disturbed if one of the two probes (memory, arithmetic) before it or before the next task is more than 1.25 times the median of the job.  Medians: 0.00511 s (memory), 0.00571 s (arithmetic), from 544 probes.

Probe / median, quantiles 50, 90, 99, 100 %: memory 1.00 1.04 1.08 1.15; arithmetic 1.00 1.00 1.01 1.03.

Disturbed runs: 0 of 520 (0 %); 0 runs could not be assigned to a probe.  The probes do not see a disturbance that begins and ends within a run.

| pass | runs | disturbed |
|---|---|---|
| 1 | 184 | 0 |
| 2 | 168 | 0 |
| 3 | 168 | 0 |

For the last run (pass3 schur-path par3d_cyl_time 64 1e-4 smooth) there is no probe after it.

### Three dimensions, all grids: counts (24 rows)

Newton (best of all variants) / our method (two-level direction in every other step)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 24 | 24 | 24 | 24 | 24 | 24 |
| faster (quotient > 1.2) | 14 | 6 | 7 | 14 | 6 | 7 |
| tie | 3 | 6 | 3 | 3 | 6 | 3 |
| slower (quotient < 1/1.2) | 7 | 12 | 14 | 7 | 12 | 14 |
| faster by a factor of at least 2 | 10 | 4 | 1 | 10 | 4 | 1 |
| slower by a factor of at least 2 | 3 | 8 | 7 | 3 | 8 | 7 |
| quotient > 1, ties included | 14 | 9 | 8 | 14 | 9 | 8 |
| quotient < 1, ties included | 10 | 15 | 16 | 10 | 15 | 16 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.50 | 0.76 | 0.68 | 1.50 | 0.76 | 0.68 |
| largest finite quotient | 14.5 | 4.31 | 2.92 | 14.5 | 4.31 | 2.92 |
| smallest quotient above 0 | 0.32 | 0.17 | 0.15 | 0.32 | 0.17 | 0.15 |

Newton (best of all variants) / our method (best without two-level directions)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 24 | 24 | 24 | 24 | 24 | 24 |
| faster (quotient > 1.2) | 14 | 4 | 3 | 14 | 4 | 3 |
| tie | 2 | 3 | 2 | 2 | 3 | 2 |
| slower (quotient < 1/1.2) | 8 | 17 | 19 | 8 | 17 | 19 |
| faster by a factor of at least 2 | 8 | 1 | 1 | 8 | 1 | 1 |
| slower by a factor of at least 2 | 3 | 12 | 11 | 3 | 12 | 11 |
| quotient > 1, ties included | 14 | 6 | 4 | 14 | 6 | 4 |
| quotient < 1, ties included | 10 | 18 | 20 | 10 | 18 | 20 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.32 | 0.61 | 0.52 | 1.32 | 0.61 | 0.52 |
| largest finite quotient | 11.5 | 3.60 | 2.44 | 11.5 | 3.60 | 2.44 |
| smallest quotient above 0 | 0.28 | 0.18 | 0.13 | 0.28 | 0.18 | 0.13 |

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 24 | 24 | 24 | 24 | 24 | 24 |
| faster (quotient > 1.2) | 14 | 6 | 7 | 14 | 6 | 7 |
| tie | 3 | 6 | 3 | 3 | 6 | 3 |
| slower (quotient < 1/1.2) | 7 | 12 | 14 | 7 | 12 | 14 |
| faster by a factor of at least 2 | 10 | 4 | 1 | 10 | 4 | 1 |
| slower by a factor of at least 2 | 3 | 8 | 7 | 3 | 8 | 7 |
| quotient > 1, ties included | 14 | 9 | 8 | 14 | 9 | 8 |
| quotient < 1, ties included | 10 | 15 | 16 | 10 | 15 | 16 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.52 | 0.78 | 0.68 | 1.52 | 0.78 | 0.68 |
| largest finite quotient | 14.5 | 4.31 | 2.92 | 14.5 | 4.31 | 2.92 |
| smallest quotient above 0 | 0.32 | 0.18 | 0.15 | 0.32 | 0.18 | 0.15 |

Runs of a program: 520 (520 times of variants), passes per variant 1--3, disturbed runs: 0 of 520 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.02, 90 % quantile 1.04, maximum 1.14 (par3d_cyl_time 32 1e-03 smooth, schur-b, 1e-06); among the best variants (those in the tables) at most 1.12 (par3d_cyl_time 32 1e-03 smooth, schur-b, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.02, 90 % quantile 1.04, maximum 1.14 (par3d_cyl_time 32 1e-03 smooth, schur-b, 1e-06); among the best variants (those in the tables) at most 1.12 (par3d_cyl_time 32 1e-03 smooth, schur-b, 0.01).

### Three dimensions, N = 16: counts (8 rows)

Newton (best of all variants) / our method (two-level direction in every other step)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 3 | 3 | 4 | 3 | 3 |
| tie | 0 | 1 | 1 | 0 | 1 | 1 |
| slower (quotient < 1/1.2) | 4 | 4 | 4 | 4 | 4 | 4 |
| faster by a factor of at least 2 | 4 | 2 | 1 | 4 | 2 | 1 |
| slower by a factor of at least 2 | 1 | 4 | 4 | 1 | 4 | 4 |
| quotient > 1, ties included | 4 | 4 | 3 | 4 | 4 | 3 |
| quotient < 1, ties included | 4 | 4 | 5 | 4 | 4 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.72 | 0.84 | 0.68 | 1.72 | 0.84 | 0.68 |
| largest finite quotient | 14.5 | 4.31 | 2.92 | 14.5 | 4.31 | 2.92 |
| smallest quotient above 0 | 0.44 | 0.29 | 0.24 | 0.44 | 0.29 | 0.24 |

Newton (best of all variants) / our method (best without two-level directions)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 3 | 3 | 4 | 3 | 3 |
| tie | 0 | 1 | 0 | 0 | 1 | 0 |
| slower (quotient < 1/1.2) | 4 | 4 | 5 | 4 | 4 | 5 |
| faster by a factor of at least 2 | 4 | 1 | 1 | 4 | 1 | 1 |
| slower by a factor of at least 2 | 1 | 4 | 4 | 1 | 4 | 4 |
| quotient > 1, ties included | 4 | 3 | 3 | 4 | 3 | 3 |
| quotient < 1, ties included | 4 | 5 | 5 | 4 | 5 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.58 | 0.80 | 0.63 | 1.58 | 0.80 | 0.63 |
| largest finite quotient | 11.5 | 3.60 | 2.44 | 11.5 | 3.60 | 2.44 |
| smallest quotient above 0 | 0.40 | 0.31 | 0.25 | 0.40 | 0.31 | 0.25 |

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 3 | 3 | 4 | 3 | 3 |
| tie | 0 | 1 | 1 | 0 | 1 | 1 |
| slower (quotient < 1/1.2) | 4 | 4 | 4 | 4 | 4 | 4 |
| faster by a factor of at least 2 | 4 | 2 | 1 | 4 | 2 | 1 |
| slower by a factor of at least 2 | 1 | 4 | 4 | 1 | 4 | 4 |
| quotient > 1, ties included | 4 | 4 | 3 | 4 | 4 | 3 |
| quotient < 1, ties included | 4 | 4 | 5 | 4 | 4 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.75 | 0.87 | 0.70 | 1.75 | 0.87 | 0.70 |
| largest finite quotient | 14.5 | 4.31 | 2.92 | 14.5 | 4.31 | 2.92 |
| smallest quotient above 0 | 0.44 | 0.31 | 0.25 | 0.44 | 0.31 | 0.25 |

Runs of a program: 192 (192 times of variants), passes per variant 3, disturbed runs: 0 of 192 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.01, 90 % quantile 1.02, maximum 1.04 (par3d_cyl_time 16 1e-03 smooth, span-two, 0.01); among the best variants (those in the tables) at most 1.04 (par3d_cyl 16 1e-04 smooth, newton-two-a, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.01, 90 % quantile 1.02, maximum 1.04 (par3d_cyl_time 16 1e-03 smooth, span-two, 0.01); among the best variants (those in the tables) at most 1.04 (par3d_cyl 16 1e-04 smooth, newton-two-a, 0.01).

### Three dimensions, N = 32: counts (8 rows)

Newton (best of all variants) / our method (two-level direction in every other step)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 1 | 1 | 4 | 1 | 1 |
| tie | 1 | 3 | 1 | 1 | 3 | 1 |
| slower (quotient < 1/1.2) | 3 | 4 | 6 | 3 | 4 | 6 |
| faster by a factor of at least 2 | 2 | 1 | 0 | 2 | 1 | 0 |
| slower by a factor of at least 2 | 2 | 4 | 3 | 2 | 4 | 3 |
| quotient > 1, ties included | 4 | 2 | 2 | 4 | 2 | 2 |
| quotient < 1, ties included | 4 | 6 | 6 | 4 | 6 | 6 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.14 | 0.58 | 0.50 | 1.14 | 0.58 | 0.50 |
| largest finite quotient | 6.50 | 2.28 | 1.54 | 6.50 | 2.28 | 1.54 |
| smallest quotient above 0 | 0.32 | 0.17 | 0.15 | 0.32 | 0.17 | 0.15 |

Newton (best of all variants) / our method (best without two-level directions)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 1 | 0 | 4 | 1 | 0 |
| tie | 1 | 0 | 1 | 1 | 0 | 1 |
| slower (quotient < 1/1.2) | 3 | 7 | 7 | 3 | 7 | 7 |
| faster by a factor of at least 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| slower by a factor of at least 2 | 2 | 4 | 4 | 2 | 4 | 4 |
| quotient > 1, ties included | 4 | 1 | 0 | 4 | 1 | 0 |
| quotient < 1, ties included | 4 | 7 | 8 | 4 | 7 | 8 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.00 | 0.47 | 0.39 | 1.00 | 0.47 | 0.39 |
| largest finite quotient | 4.73 | 1.26 | 0.88 | 4.73 | 1.26 | 0.88 |
| smallest quotient above 0 | 0.28 | 0.18 | 0.13 | 0.28 | 0.18 | 0.13 |

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 4 | 1 | 1 | 4 | 1 | 1 |
| tie | 1 | 3 | 1 | 1 | 3 | 1 |
| slower (quotient < 1/1.2) | 3 | 4 | 6 | 3 | 4 | 6 |
| faster by a factor of at least 2 | 2 | 1 | 0 | 2 | 1 | 0 |
| slower by a factor of at least 2 | 2 | 4 | 3 | 2 | 4 | 3 |
| quotient > 1, ties included | 4 | 2 | 2 | 4 | 2 | 2 |
| quotient < 1, ties included | 4 | 6 | 6 | 4 | 6 | 6 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.15 | 0.59 | 0.50 | 1.15 | 0.59 | 0.50 |
| largest finite quotient | 6.50 | 2.28 | 1.54 | 6.50 | 2.28 | 1.54 |
| smallest quotient above 0 | 0.32 | 0.18 | 0.15 | 0.32 | 0.18 | 0.15 |

Runs of a program: 192 (192 times of variants), passes per variant 3, disturbed runs: 0 of 192 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.03, 90 % quantile 1.05, maximum 1.14 (par3d_cyl_time 32 1e-03 smooth, schur-b, 1e-06); among the best variants (those in the tables) at most 1.12 (par3d_cyl_time 32 1e-03 smooth, schur-b, 0.01).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.03, 90 % quantile 1.05, maximum 1.14 (par3d_cyl_time 32 1e-03 smooth, schur-b, 1e-06); among the best variants (those in the tables) at most 1.12 (par3d_cyl_time 32 1e-03 smooth, schur-b, 0.01).

### Three dimensions, N = 64: counts (8 rows)

Newton (best of all variants) / our method (two-level direction in every other step)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 6 | 2 | 3 | 6 | 2 | 3 |
| tie | 2 | 2 | 1 | 2 | 2 | 1 |
| slower (quotient < 1/1.2) | 0 | 4 | 4 | 0 | 4 | 4 |
| faster by a factor of at least 2 | 4 | 1 | 0 | 4 | 1 | 0 |
| slower by a factor of at least 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| quotient > 1, ties included | 6 | 3 | 3 | 6 | 3 | 3 |
| quotient < 1, ties included | 2 | 5 | 5 | 2 | 5 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.71 | 0.91 | 0.91 | 1.71 | 0.91 | 0.91 |
| largest finite quotient | 3.57 | 2.71 | 1.64 | 3.57 | 2.71 | 1.64 |
| smallest quotient above 0 | 0.94 | 0.54 | 0.53 | 0.94 | 0.54 | 0.53 |

Newton (best of all variants) / our method (best without two-level directions)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 6 | 0 | 0 | 6 | 0 | 0 |
| tie | 1 | 2 | 1 | 1 | 2 | 1 |
| slower (quotient < 1/1.2) | 1 | 6 | 7 | 1 | 6 | 7 |
| faster by a factor of at least 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| slower by a factor of at least 2 | 0 | 4 | 3 | 0 | 4 | 3 |
| quotient > 1, ties included | 6 | 2 | 1 | 6 | 2 | 1 |
| quotient < 1, ties included | 2 | 6 | 7 | 2 | 6 | 7 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.44 | 0.61 | 0.55 | 1.44 | 0.61 | 0.55 |
| largest finite quotient | 2.47 | 1.17 | 1.01 | 2.47 | 1.17 | 1.01 |
| smallest quotient above 0 | 0.83 | 0.30 | 0.32 | 0.83 | 0.30 | 0.32 |

Newton (best of all variants) / our method (best variant with guarantee)

|  | 1e-2 | 1e-4 | 1e-6 | without disturbed runs: 1e-2 | 1e-4 | 1e-6 |
|---|---|---|---|---|---|---|
| rows with a comparison | 8 | 8 | 8 | 8 | 8 | 8 |
| faster (quotient > 1.2) | 6 | 2 | 3 | 6 | 2 | 3 |
| tie | 2 | 2 | 1 | 2 | 2 | 1 |
| slower (quotient < 1/1.2) | 0 | 4 | 4 | 0 | 4 | 4 |
| faster by a factor of at least 2 | 4 | 1 | 0 | 4 | 1 | 0 |
| slower by a factor of at least 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| quotient > 1, ties included | 6 | 3 | 3 | 6 | 3 | 3 |
| quotient < 1, ties included | 2 | 5 | 5 | 2 | 5 | 5 |
| only our method reached the gap (counted as faster, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| only Newton's method reached it (counted as slower, also by 2) | 0 | 0 | 0 | 0 | 0 | 0 |
| neither reached it (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| not or not completely measured (not counted) | 0 | 0 | 0 | 0 | 0 | 0 |
| geometric mean of the finite quotients | 1.73 | 0.91 | 0.91 | 1.73 | 0.91 | 0.91 |
| largest finite quotient | 3.57 | 2.71 | 1.64 | 3.57 | 2.71 | 1.64 |
| smallest quotient above 0 | 0.94 | 0.54 | 0.53 | 0.94 | 0.54 | 0.53 |

Runs of a program: 136 (136 times of variants), passes per variant 1--3, disturbed runs: 0 of 136 with a known disturbance.

Largest / smallest time of a variant over the passes: median 1.02, 90 % quantile 1.04, maximum 1.05 (par3d_cyl_time 64 1e-04 smooth, span-alt, 0.0001); among the best variants (those in the tables) at most 1.05 (par3d_cyl_time 64 1e-04 smooth, span-alt, 0.0001).

Largest / smallest time of a variant over the passes without disturbed runs: median 1.02, 90 % quantile 1.04, maximum 1.05 (par3d_cyl_time 64 1e-04 smooth, span-alt, 0.0001); among the best variants (those in the tables) at most 1.05 (par3d_cyl_time 64 1e-04 smooth, span-alt, 0.0001).

### All rows: best variant of every class

median [min, max] variant (number of passes); classes: Full = full memory, S, Q = our method, N, P = Newton without and with the two-level preconditioner, R = without a guarantee, not counted

| row | gap | S best | Q (alternating) | N | P | R, no guarantee | quotient Alt | quotient Plain | quotient Best |
|---|---|---|---|---|---|---|---|---|---|
| par3d_term 16 1e-03 smooth | 0.01 | 0.04 [0.04, 0.04] span (3) | 0.04 [0.04, 0.04] span-alt (3) | 0.16 [0.16, 0.16] schur-prox (3) | 0.11 [0.11, 0.11] newton-two-a (3) | 0.04 [0.04, 0.04] span-two (3) | 2.71 faster | 2.85 faster | 2.85 faster |
| par3d_term 16 1e-03 smooth | 0.0001 | 0.14 [0.14, 0.14] span (3) | 0.13 [0.13, 0.13] span-alt (3) | 0.26 [0.26, 0.26] schur-prox (3) | 0.21 [0.21, 0.21] newton-two-a (3) | 0.11 [0.11, 0.11] span-two (3) | 1.61 faster | 1.49 faster | 1.61 faster |
| par3d_term 16 1e-03 smooth | 1e-06 | 0.24 [0.24, 0.24] span (3) | 0.20 [0.20, 0.20] span-alt (3) | 0.35 [0.34, 0.35] schur-prox (3) | 0.35 [0.35, 0.35] newton-two-a (3) | 0.17 [0.17, 0.17] span-two (3) | 1.71 faster | 1.44 faster | 1.71 faster |
| par3d_term 32 1e-03 smooth | 0.01 | 0.48 [0.48, 0.48] span (3) | 0.49 [0.49, 0.49] span-alt (3) | 0.83 [0.82, 0.83] newton (3) | 0.74 [0.72, 0.74] newton-two-a (3) | 0.51 [0.51, 0.52] span-two (3) | 1.51 faster | 1.52 faster | 1.52 faster |
| par3d_term 32 1e-03 smooth | 0.0001 | 2.56 [2.52, 2.57] span (3) | 1.65 [1.64, 1.65] span-alt (3) | 2.42 [2.40, 2.44] schur-prox (3) | 1.93 [1.89, 1.95] newton-two-a (3) | 1.20 [1.18, 1.21] span-two (3) | 1.17 tie | 0.75 slower | 1.17 tie |
| par3d_term 32 1e-03 smooth | 1e-06 | 5.17 [5.09, 5.19] span (3) | 3.35 [3.32, 3.36] span-alt (3) | 5.03 [5.00, 5.08] schur-prox (3) | 3.54 [3.45, 3.59] newton-two-a (3) | 2.25 [2.21, 2.28] span-two (3) | 1.05 tie | 0.68 slower | 1.05 tie |
| par3d_term 64 1e-03 smooth | 0.01 | 9.60 [9.60, 9.60] span (1) | 6.63 [6.63, 6.85] span-alt (3) | 19.9 [19.6, 20.1] schur-prox (3) | 15.0 [14.9, 15.2] newton-two-a (3) | 10.3 [10.3, 10.5] span-two (3) | 2.26 faster | 1.56 faster | 2.26 faster |
| par3d_term 64 1e-03 smooth | 0.0001 | 50.1 [50.1, 50.1] span (1) | 27.8 [27.7, 28.8] span-alt (3) | 132 [130, 133] schur-prox (3) | 15.0 [14.9, 15.2] newton-two-a (3) | 21.3 [21.2, 21.7] span-two (3) | 0.54 slower | 0.30 slower | 0.54 slower |
| par3d_term 64 1e-03 smooth | 1e-06 | 105 [105, 105] span (1) | 42.4 [42.3, 44.2] span-alt (3) | 309 [303, 311] schur-prox (3) | 33.4 [33.4, 34.1] newton-two-a (3) | 28.8 [28.6, 29.3] span-two (3) | 0.79 slower | 0.32 slower | 0.79 slower |
| par3d_term 16 1e-04 smooth | 0.01 | 0.10 [0.10, 0.10] span (3) | 0.07 [0.07, 0.07] span-alt (3) | 0.49 [0.49, 0.50] schur-prox (3) | 1.85 [1.83, 1.86] newton-two-a (3) | 0.07 [0.07, 0.07] span-two (3) | 6.89 faster | 5.01 faster | 6.89 faster |
| par3d_term 16 1e-04 smooth | 0.0001 | 0.29 [0.29, 0.29] span (3) | 0.22 [0.22, 0.22] span-alt (3) | 0.57 [0.57, 0.57] schur-prox (3) | 2.01 [2.00, 2.03] newton-two-a (3) | 0.17 [0.17, 0.17] span-two (3) | 2.56 faster | 1.97 faster | 2.56 faster |
| par3d_term 16 1e-04 smooth | 1e-06 | 0.52 [0.52, 0.52] span (3) | 0.41 [0.41, 0.42] span-alt (3) | 0.82 [0.82, 0.82] schur-prox (3) | 2.16 [2.16, 2.16] newton-two-b (3) | 0.29 [0.29, 0.29] span-two (3) | 1.98 faster | 1.58 faster | 1.98 faster |
| par3d_term 32 1e-04 smooth | 0.01 | 1.16 [1.13, 1.16] span (3) | 0.84 [0.83, 0.84] span-alt (3) | 5.47 [5.45, 5.50] schur-prox (3) | 11.4 [11.4, 11.5] newton-two-a (3) | 1.05 [1.04, 1.06] span-two (3) | 6.50 faster | 4.73 faster | 6.50 faster |
| par3d_term 32 1e-04 smooth | 0.0001 | 7.46 [7.27, 7.48] span (3) | 4.14 [4.09, 4.16] span-alt (3) | 9.44 [9.41, 9.51] schur-prox (3) | 15.1 [15.1, 15.3] newton-two-a (3) | 2.74 [2.71, 2.76] span-two (3) | 2.28 faster | 1.26 faster | 2.28 faster |
| par3d_term 32 1e-04 smooth | 1e-06 | 14.6 [14.2, 14.6] span (3) | 8.29 [8.19, 8.34] span-alt (3) | 12.8 [12.7, 12.9] schur-prox (3) | 18.4 [18.4, 18.4] newton-two-b (3) | 5.30 [5.25, 5.32] span-two (3) | 1.54 faster | 0.88 tie | 1.54 faster |
| par3d_term 64 1e-04 smooth | 0.01 | 20.4 [20.4, 20.4] span (1) | 14.1 [14.0, 14.2] span-alt (3) | 50.3 [50.1, 50.7] schur-prox (3) | 50.9 [50.1, 51.3] newton-two-a (3) | 11.1 [10.9, 11.2] span-two (3) | 3.57 faster | 2.47 faster | 3.57 faster |
| par3d_term 64 1e-04 smooth | 0.0001 | 155 [155, 155] span (1) | 66.6 [65.9, 67.1] span-alt (3) | 222 [220, 224] schur-prox (3) | 181 [177, 181] newton-two-a (3) | 45.2 [44.4, 45.4] span-two (3) | 2.71 faster | 1.17 tie | 2.71 faster |
| par3d_term 64 1e-04 smooth | 1e-06 | 327 [327, 327] span (1) | 144 [143, 145] span-alt (3) | 383 [380, 386] schur-prox (3) | 236 [232, 237] newton-two-a (3) | 85.7 [84.1, 86.2] span-two (3) | 1.64 faster | 0.72 slower | 1.64 faster |
| par3d_term_time 16 1e-03 smooth | 0.01 | 0.09 [0.09, 0.09] span (3) | 0.08 [0.08, 0.08] span-alt (3) | 0.18 [0.18, 0.18] schur-prox (3) | 0.65 [0.65, 0.65] newton-two-b (3) | 0.07 [0.07, 0.07] span-two (3) | 2.32 faster | 2.11 faster | 2.32 faster |
| par3d_term_time 16 1e-03 smooth | 0.0001 | 0.29 [0.29, 0.29] span (3) | 0.25 [0.25, 0.25] span-alt (3) | 0.26 [0.26, 0.26] schur-prox (3) | 0.81 [0.81, 0.81] newton-two-b (3) | 0.25 [0.24, 0.25] span-two (3) | 1.02 tie | 0.88 tie | 1.02 tie |
| par3d_term_time 16 1e-03 smooth | 1e-06 | 0.50 [0.50, 0.50] span (3) | 0.43 [0.43, 0.44] span-alt (3) | 0.39 [0.39, 0.39] schur-prox (3) | 1.11 [1.11, 1.12] newton-two-b (3) | 0.40 [0.40, 0.40] span-two (3) | 0.89 tie | 0.77 slower | 0.89 tie |
| par3d_term_time 32 1e-03 smooth | 0.01 | 1.14 [1.14, 1.17] span (3) | 1.21 [1.20, 1.23] span-alt (3) | 1.96 [1.90, 1.96] schur-prox (3) | 2.73 [2.67, 2.75] newton-two-a (3) | 0.91 [0.89, 0.91] span-two (3) | 1.63 faster | 1.72 faster | 1.72 faster |
| par3d_term_time 32 1e-03 smooth | 0.0001 | 5.97 [5.90, 6.14] span (3) | 4.38 [4.33, 4.45] span-alt (3) | 3.82 [3.68, 3.87] schur-prox (3) | 7.06 [6.82, 7.08] newton-two-b (3) | 4.04 [3.92, 4.04] span-two (3) | 0.87 tie | 0.64 slower | 0.87 tie |
| par3d_term_time 32 1e-03 smooth | 1e-06 | 10.6 [10.5, 10.9] span (3) | 9.33 [9.08, 9.35] span-alt (3) | 6.48 [6.22, 6.57] schur-prox (3) | 13.2 [12.7, 13.2] newton-two-b (3) | 7.45 [7.22, 7.46] span-two (3) | 0.69 slower | 0.61 slower | 0.69 slower |
| par3d_term_time 64 1e-03 smooth | 0.01 | 18.2 [18.2, 18.2] span (1) | 18.6 [18.3, 18.6] span-alt (3) | 66.0 [64.8, 67.2] schur-prox (3) | 37.3 [37.0, 37.3] newton-two-a (3) | 19.1 [18.9, 19.1] span-two (3) | 2.00 faster | 2.05 faster | 2.05 faster |
| par3d_term_time 64 1e-03 smooth | 0.0001 | 115 [115, 115] span (1) | 76.3 [74.9, 76.5] span-alt (3) | 199 [195, 203] schur-prox (3) | 49.7 [49.5, 49.7] newton-two-b (3) | 65.5 [64.7, 65.7] span-two (3) | 0.65 slower | 0.43 slower | 0.65 slower |
| par3d_term_time 64 1e-03 smooth | 1e-06 | 222 [222, 222] span (1) | 156 [153, 156] span-alt (3) | 604 [596, 615] schur-prox (3) | 141 [140, 141] newton-two-b (3) | 114 [113, 115] span-two (3) | 0.90 tie | 0.63 slower | 0.90 tie |
| par3d_term_time 16 1e-04 smooth | 0.01 | 0.21 [0.21, 0.21] span (3) | 0.17 [0.17, 0.17] span-alt (3) | 2.47 [2.46, 2.47] schur-prox (3) | 4.42 [4.42, 4.44] newton-two-a (3) | 0.15 [0.15, 0.15] span-two (3) | 14.5 faster | 11.5 faster | 14.5 faster |
| par3d_term_time 16 1e-04 smooth | 0.0001 | 0.72 [0.71, 0.72] span (3) | 0.60 [0.60, 0.60] span-alt (3) | 2.58 [2.58, 2.59] schur-prox (3) | 5.36 [5.36, 5.37] newton-two-b (3) | 0.55 [0.55, 0.55] span-two (3) | 4.31 faster | 3.60 faster | 4.31 faster |
| par3d_term_time 16 1e-04 smooth | 1e-06 | 1.18 [1.17, 1.18] span (3) | 0.99 [0.98, 0.99] span-alt (3) | 2.87 [2.87, 2.88] schur-prox (3) | 6.20 [6.19, 6.22] newton-two-a (3) | 0.90 [0.89, 0.90] span-two (3) | 2.92 faster | 2.44 faster | 2.92 faster |
| par3d_term_time 32 1e-04 smooth | 0.01 | 4.10 [3.96, 4.11] span (3) | 3.28 [3.21, 3.34] span-alt (3) | 8.82 [8.45, 8.88] schur-prox (3) | 47.3 [46.0, 48.1] newton-two-a (3) | 2.52 [2.42, 2.52] span-two (3) | 2.69 faster | 2.15 faster | 2.69 faster |
| par3d_term_time 32 1e-04 smooth | 0.0001 | 17.6 [16.9, 17.6] span (3) | 13.3 [13.1, 13.6] span-alt (3) | 11.8 [11.3, 12.0] schur-prox (3) | 83.3 [82.3, 85.2] newton-two-b (3) | 11.4 [11.1, 11.4] span-two (3) | 0.89 tie | 0.67 slower | 0.89 tie |
| par3d_term_time 32 1e-04 smooth | 1e-06 | 33.5 [32.3, 33.7] span (3) | 27.2 [26.6, 27.5] span-alt (3) | 20.6 [19.8, 21.3] schur-prox (3) | 111 [109, 114] newton-two-a (3) | 23.3 [22.7, 23.5] span-two (3) | 0.76 slower | 0.62 slower | 0.76 slower |
| par3d_term_time 64 1e-04 smooth | 0.01 | 50.6 [50.6, 50.6] span (1) | 46.3 [45.4, 46.4] span-alt (3) | 64.6 [64.4, 65.1] schur-prox (3) | 420 [420, 426] newton-two-a (3) | 50.0 [49.4, 50.0] span-two (3) | 1.40 faster | 1.28 faster | 1.40 faster |
| par3d_term_time 64 1e-04 smooth | 0.0001 | 343 [343, 343] span (1) | 251 [247, 252] span-alt (3) | 402 [402, 406] schur-prox (3) | 739 [739, 747] newton-two-a (3) | 215 [213, 216] span-two (3) | 1.60 faster | 1.17 tie | 1.60 faster |
| par3d_term_time 64 1e-04 smooth | 1e-06 | 676 [676, 676] span (1) | 546 [537, 546] span-alt (3) | 679 [677, 686] schur-prox (3) | 1217 [1217, 1229] newton-two-a (3) | 411 [409, 412] span-two (3) | 1.24 faster | 1.01 tie | 1.24 faster |
| par3d_cyl 16 1e-03 smooth | 0.01 | 0.06 [0.06, 0.06] span (3) | 0.06 [0.06, 0.06] span-alt (3) | 0.04 [0.04, 0.04] schur-a (3) | 0.15 [0.15, 0.15] newton-two-a (3) | 0.06 [0.06, 0.07] span-two (3) | 0.63 slower | 0.69 slower | 0.69 slower |
| par3d_cyl 16 1e-03 smooth | 0.0001 | 0.11 [0.11, 0.11] span (3) | 0.12 [0.11, 0.12] span-alt (3) | 0.05 [0.05, 0.05] schur-a (3) | 0.21 [0.21, 0.21] newton-two-a (3) | 0.11 [0.11, 0.12] span-two (3) | 0.43 slower | 0.44 slower | 0.44 slower |
| par3d_cyl 16 1e-03 smooth | 1e-06 | 0.16 [0.16, 0.16] span (3) | 0.18 [0.18, 0.18] span-alt (3) | 0.06 [0.06, 0.06] schur-b (3) | 0.26 [0.26, 0.26] newton-two-b (3) | 0.17 [0.17, 0.17] span-two (3) | 0.32 slower | 0.37 slower | 0.37 slower |
| par3d_cyl 32 1e-03 smooth | 0.01 | 0.93 [0.92, 0.93] span (3) | 0.81 [0.81, 0.82] span-alt (3) | 0.81 [0.80, 0.82] schur-a (3) | 1.68 [1.66, 1.69] newton-two-a (3) | 1.08 [1.07, 1.10] span-two (3) | 0.99 tie | 0.87 tie | 0.99 tie |
| par3d_cyl 32 1e-03 smooth | 0.0001 | 1.92 [1.89, 1.92] span (3) | 1.67 [1.66, 1.68] span-alt (3) | 0.81 [0.80, 0.82] schur-a (3) | 2.43 [2.40, 2.44] newton-two-a (3) | 1.80 [1.77, 1.82] span-two (3) | 0.48 slower | 0.42 slower | 0.48 slower |
| par3d_cyl 32 1e-03 smooth | 1e-06 | 3.30 [3.25, 3.32] span (3) | 2.75 [2.73, 2.78] span-alt (3) | 1.48 [1.48, 1.51] schur-a (3) | 3.66 [3.61, 3.68] newton-two-a (3) | 2.29 [2.27, 2.33] span-two (3) | 0.54 slower | 0.45 slower | 0.54 slower |
| par3d_cyl 64 1e-03 smooth | 0.01 | 19.9 [19.9, 19.9] span (1) | 12.3 [12.0, 12.3] span-alt (3) | 32.6 [32.6, 32.6] schur-a (1) | 28.1 [27.5, 28.2] newton-two-a (3) | 18.5 [18.1, 18.5] span-two (3) | 2.29 faster | 1.41 faster | 2.29 faster |
| par3d_cyl 64 1e-03 smooth | 0.0001 | 35.7 [35.7, 35.7] span (1) | 27.1 [26.4, 27.2] span-alt (3) | 32.6 [32.6, 32.6] schur-a (1) | 28.1 [27.5, 28.2] newton-two-a (3) | 29.1 [28.4, 29.1] span-two (3) | 1.04 tie | 0.79 slower | 1.04 tie |
| par3d_cyl 64 1e-03 smooth | 1e-06 | 65.3 [65.3, 65.3] span (1) | 36.5 [35.7, 36.7] span-alt (3) | 72.0 [72.0, 72.0] schur-a (1) | 50.4 [49.3, 50.4] newton-two-a (3) | 34.3 [33.5, 34.3] span-two (3) | 1.38 faster | 0.77 slower | 1.38 faster |
| par3d_cyl 16 1e-04 smooth | 0.01 | 0.13 [0.13, 0.13] span (3) | 0.13 [0.12, 0.13] span-alt (3) | 0.08 [0.08, 0.08] schur-a (3) | 1.06 [1.05, 1.09] newton-two-a (3) | 0.11 [0.11, 0.11] span-two (3) | 0.68 slower | 0.66 slower | 0.68 slower |
| par3d_cyl 16 1e-04 smooth | 0.0001 | 0.37 [0.36, 0.37] span (3) | 0.41 [0.41, 0.42] span-alt (3) | 0.14 [0.14, 0.14] schur-a (3) | 1.48 [1.46, 1.52] newton-two-a (3) | 0.40 [0.40, 0.40] span-two (3) | 0.33 slower | 0.37 slower | 0.37 slower |
| par3d_cyl 16 1e-04 smooth | 1e-06 | 0.61 [0.60, 0.61] span (3) | 0.63 [0.62, 0.64] span-alt (3) | 0.15 [0.15, 0.15] schur-a (3) | 1.98 [1.96, 2.04] newton-two-a (3) | 0.61 [0.61, 0.61] span-two (3) | 0.25 slower | 0.25 slower | 0.25 slower |
| par3d_cyl 32 1e-04 smooth | 0.01 | 1.85 [1.84, 1.85] span (3) | 1.86 [1.83, 1.86] span-alt (3) | 0.95 [0.95, 0.96] schur-b (3) | 11.1 [11.0, 11.3] newton-two-a (3) | 1.76 [1.76, 1.77] span-two (3) | 0.51 slower | 0.52 slower | 0.52 slower |
| par3d_cyl 32 1e-04 smooth | 0.0001 | 6.11 [6.10, 6.11] span (3) | 6.72 [6.66, 6.74] span-alt (3) | 1.53 [1.53, 1.56] schur-a (3) | 17.3 [17.0, 17.6] newton-two-a (3) | 5.92 [5.91, 5.96] span-two (3) | 0.23 slower | 0.25 slower | 0.25 slower |
| par3d_cyl 32 1e-04 smooth | 1e-06 | 11.4 [11.4, 11.5] span (3) | 10.7 [10.6, 10.7] span-alt (3) | 1.95 [1.94, 1.98] schur-b (3) | 20.3 [20.0, 20.6] newton-two-a (3) | 8.74 [8.72, 8.80] span-two (3) | 0.18 slower | 0.17 slower | 0.18 slower |
| par3d_cyl 64 1e-04 smooth | 0.01 | 39.4 [39.4, 39.4] span (1) | 34.9 [34.3, 35.1] span-alt (3) | 32.8 [32.8, 32.8] schur-a (1) | 142 [141, 142] newton-two-a (3) | 34.1 [33.5, 34.1] span-two (3) | 0.94 tie | 0.83 slower | 0.94 tie |
| par3d_cyl 64 1e-04 smooth | 0.0001 | 134 [134, 134] span (1) | 99.7 [97.9, 100] span-alt (3) | 58.4 [58.4, 58.4] schur-a (1) | 201 [201, 201] newton-two-a (3) | 77.7 [76.1, 77.7] span-two (3) | 0.59 slower | 0.43 slower | 0.59 slower |
| par3d_cyl 64 1e-04 smooth | 1e-06 | 236 [236, 236] span (1) | 153 [151, 154] span-alt (3) | 81.0 [81.0, 81.0] schur-b (1) | 265 [264, 265] newton-two-a (3) | 121 [118, 121] span-two (3) | 0.53 slower | 0.34 slower | 0.53 slower |
| par3d_cyl_time 16 1e-03 smooth | 0.01 | 0.10 [0.10, 0.10] span (3) | 0.09 [0.09, 0.09] span-alt (3) | 0.04 [0.04, 0.04] schur-a (3) | 0.28 [0.28, 0.28] newton-two-a (3) | 0.09 [0.09, 0.10] span-two (3) | 0.44 slower | 0.40 slower | 0.44 slower |
| par3d_cyl_time 16 1e-03 smooth | 0.0001 | 0.20 [0.19, 0.20] span (3) | 0.21 [0.21, 0.21] span-alt (3) | 0.06 [0.06, 0.06] schur-a (3) | 0.43 [0.43, 0.43] newton-two-a (3) | 0.19 [0.19, 0.20] span-two (3) | 0.29 slower | 0.31 slower | 0.31 slower |
| par3d_cyl_time 16 1e-03 smooth | 1e-06 | 0.32 [0.31, 0.32] span (3) | 0.29 [0.29, 0.29] span-alt (3) | 0.08 [0.08, 0.08] schur-b (3) | 0.53 [0.53, 0.53] newton-two-a (3) | 0.27 [0.27, 0.28] span-two (3) | 0.28 slower | 0.26 slower | 0.28 slower |
| par3d_cyl_time 32 1e-03 smooth | 0.01 | 1.96 [1.95, 1.99] span (3) | 1.39 [1.39, 1.41] span-alt (3) | 0.58 [0.54, 0.61] schur-b (3) | 2.58 [2.52, 2.60] newton-two-a (3) | 1.82 [1.82, 1.84] span-two (3) | 0.42 slower | 0.30 slower | 0.42 slower |
| par3d_cyl_time 32 1e-03 smooth | 0.0001 | 3.98 [3.95, 4.03] span (3) | 3.56 [3.55, 3.61] span-alt (3) | 1.15 [1.08, 1.17] schur-a (3) | 3.87 [3.78, 3.89] newton-two-a (3) | 2.97 [2.97, 3.00] span-two (3) | 0.32 slower | 0.29 slower | 0.32 slower |
| par3d_cyl_time 32 1e-03 smooth | 1e-06 | 6.79 [6.74, 6.88] span (3) | 5.03 [5.02, 5.11] span-alt (3) | 1.66 [1.54, 1.67] schur-a (3) | 5.93 [5.79, 5.97] newton-two-a (3) | 4.54 [4.54, 4.59] span-two (3) | 0.33 slower | 0.24 slower | 0.33 slower |
| par3d_cyl_time 64 1e-03 smooth | 0.01 | 28.7 [28.7, 28.7] span (1) | 30.4 [30.1, 31.2] span-alt (3) | 55.0 [55.0, 55.0] schur-a (1) | 48.1 [47.2, 49.2] newton-two-a (3) | 31.7 [31.3, 32.6] span-two (3) | 1.58 faster | 1.68 faster | 1.68 faster |
| par3d_cyl_time 64 1e-03 smooth | 0.0001 | 71.2 [71.2, 71.2] span (1) | 61.7 [61.0, 63.4] span-alt (3) | 55.0 [55.0, 55.0] schur-a (1) | 76.9 [75.4, 78.6] newton-two-a (3) | 48.9 [48.2, 50.2] span-two (3) | 0.89 tie | 0.77 slower | 0.89 tie |
| par3d_cyl_time 64 1e-03 smooth | 1e-06 | 130 [130, 130] span (1) | 94.5 [93.4, 97.3] span-alt (3) | 120 [120, 120] schur-a (1) | 76.9 [75.4, 78.6] newton-two-a (3) | 65.8 [64.8, 67.6] span-two (3) | 0.81 slower | 0.59 slower | 0.81 slower |
| par3d_cyl_time 16 1e-04 smooth | 0.01 | 0.18 [0.18, 0.18] span (3) | 0.17 [0.17, 0.17] span-alt (3) | 0.11 [0.11, 0.11] schur-a (3) | 1.95 [1.94, 1.95] newton-two-a (3) | 0.16 [0.15, 0.16] span-two (3) | 0.66 slower | 0.62 slower | 0.66 slower |
| par3d_cyl_time 16 1e-04 smooth | 0.0001 | 0.50 [0.49, 0.50] span (3) | 0.53 [0.52, 0.53] span-alt (3) | 0.18 [0.18, 0.18] schur-a (3) | 3.27 [3.26, 3.27] newton-two-a (3) | 0.53 [0.52, 0.53] span-two (3) | 0.33 slower | 0.36 slower | 0.36 slower |
| par3d_cyl_time 16 1e-04 smooth | 1e-06 | 0.84 [0.84, 0.85] span (3) | 0.87 [0.86, 0.88] span-alt (3) | 0.21 [0.21, 0.21] schur-a (3) | 3.72 [3.71, 3.72] newton-two-a (3) | 0.83 [0.82, 0.84] span-two (3) | 0.24 slower | 0.25 slower | 0.25 slower |
| par3d_cyl_time 32 1e-04 smooth | 0.01 | 3.48 [3.47, 3.53] span (3) | 3.02 [3.01, 3.07] span-alt (3) | 0.97 [0.96, 1.02] schur-a (3) | 21.8 [21.6, 22.3] newton-two-a (3) | 2.81 [2.81, 2.87] span-two (3) | 0.32 slower | 0.28 slower | 0.32 slower |
| par3d_cyl_time 32 1e-04 smooth | 0.0001 | 9.79 [9.76, 9.93] span (3) | 10.4 [10.4, 10.5] span-alt (3) | 1.81 [1.78, 1.94] schur-a (3) | 30.6 [30.4, 31.3] newton-two-a (3) | 8.66 [8.64, 8.79] span-two (3) | 0.17 slower | 0.18 slower | 0.18 slower |
| par3d_cyl_time 32 1e-04 smooth | 1e-06 | 18.5 [18.5, 18.9] span (3) | 17.1 [17.1, 17.3] span-alt (3) | 2.50 [2.47, 2.73] schur-a (3) | 47.1 [46.9, 48.3] newton-two-a (3) | 13.3 [13.3, 13.5] span-two (3) | 0.15 slower | 0.13 slower | 0.15 slower |
| par3d_cyl_time 64 1e-04 smooth | 0.01 | 59.4 [59.4, 59.4] span (1) | 57.2 [56.5, 59.2] span-alt (3) | 54.4 [54.4, 54.4] schur-a (1) | 200 [200, 205] newton-two-a (3) | 53.3 [52.7, 54.8] span-two (3) | 0.95 tie | 0.92 tie | 0.95 tie |
| par3d_cyl_time 64 1e-04 smooth | 0.0001 | 200 [200, 200] span (1) | 155 [152, 160] span-alt (3) | 84.2 [84.2, 84.2] schur-a (1) | 380 [378, 389] newton-two-a (3) | 119 [118, 123] span-two (3) | 0.54 slower | 0.42 slower | 0.54 slower |
| par3d_cyl_time 64 1e-04 smooth | 1e-06 | 372 [372, 372] span (1) | 262 [257, 270] span-alt (3) | 139 [139, 139] schur-a (1) | 442 [441, 453] newton-two-a (3) | 178 [176, 183] span-two (3) | 0.53 slower | 0.37 slower | 0.53 slower |

### Rows where the fixed variant (two-level direction in every other step) and the best variant with guarantee give a different verdict: 0

### Variants without a guarantee, not counted as our method anywhere

| row | gap | time | variant | our best with guarantee | that / this | Newton / this |
|---|---|---|---|---|---|---|
| par3d_term 16 1e-03 smooth | 0.01 | 0.04 | span-two | 0.04 | 1.11 | 3.17 |
| par3d_term 16 1e-03 smooth | 0.0001 | 0.11 | span-two | 0.13 | 1.18 | 1.90 |
| par3d_term 16 1e-03 smooth | 1e-06 | 0.17 | span-two | 0.20 | 1.16 | 1.99 |
| par3d_term 32 1e-03 smooth | 0.01 | 0.51 | span-two | 0.48 | 0.94 | 1.43 |
| par3d_term 32 1e-03 smooth | 0.0001 | 1.20 | span-two | 1.65 | 1.38 | 1.61 |
| par3d_term 32 1e-03 smooth | 1e-06 | 2.25 | span-two | 3.35 | 1.49 | 1.57 |
| par3d_term 64 1e-03 smooth | 0.01 | 10.3 | span-two | 6.63 | 0.64 | 1.45 |
| par3d_term 64 1e-03 smooth | 0.0001 | 21.3 | span-two | 27.8 | 1.30 | 0.70 |
| par3d_term 64 1e-03 smooth | 1e-06 | 28.8 | span-two | 42.4 | 1.47 | 1.16 |
| par3d_term 16 1e-04 smooth | 0.01 | 0.07 | span-two | 0.07 | 1.10 | 7.56 |
| par3d_term 16 1e-04 smooth | 0.0001 | 0.17 | span-two | 0.22 | 1.31 | 3.36 |
| par3d_term 16 1e-04 smooth | 1e-06 | 0.29 | span-two | 0.41 | 1.44 | 2.85 |
| par3d_term 32 1e-04 smooth | 0.01 | 1.05 | span-two | 0.84 | 0.80 | 5.21 |
| par3d_term 32 1e-04 smooth | 0.0001 | 2.74 | span-two | 4.14 | 1.51 | 3.45 |
| par3d_term 32 1e-04 smooth | 1e-06 | 5.30 | span-two | 8.29 | 1.57 | 2.42 |
| par3d_term 64 1e-04 smooth | 0.01 | 11.1 | span-two | 14.1 | 1.27 | 4.52 |
| par3d_term 64 1e-04 smooth | 0.0001 | 45.2 | span-two | 66.6 | 1.47 | 4.00 |
| par3d_term 64 1e-04 smooth | 1e-06 | 85.7 | span-two | 144 | 1.68 | 2.76 |
| par3d_term_time 16 1e-03 smooth | 0.01 | 0.07 | span-two | 0.08 | 1.16 | 2.69 |
| par3d_term_time 16 1e-03 smooth | 0.0001 | 0.25 | span-two | 0.25 | 1.02 | 1.04 |
| par3d_term_time 16 1e-03 smooth | 1e-06 | 0.40 | span-two | 0.43 | 1.08 | 0.96 |
| par3d_term_time 32 1e-03 smooth | 0.01 | 0.91 | span-two | 1.14 | 1.26 | 2.16 |
| par3d_term_time 32 1e-03 smooth | 0.0001 | 4.04 | span-two | 4.38 | 1.09 | 0.95 |
| par3d_term_time 32 1e-03 smooth | 1e-06 | 7.45 | span-two | 9.33 | 1.25 | 0.87 |
| par3d_term_time 64 1e-03 smooth | 0.01 | 19.1 | span-two | 18.2 | 0.95 | 1.95 |
| par3d_term_time 64 1e-03 smooth | 0.0001 | 65.5 | span-two | 76.3 | 1.17 | 0.76 |
| par3d_term_time 64 1e-03 smooth | 1e-06 | 114 | span-two | 156 | 1.36 | 1.23 |
| par3d_term_time 16 1e-04 smooth | 0.01 | 0.15 | span-two | 0.17 | 1.14 | 16.5 |
| par3d_term_time 16 1e-04 smooth | 0.0001 | 0.55 | span-two | 0.60 | 1.09 | 4.69 |
| par3d_term_time 16 1e-04 smooth | 1e-06 | 0.90 | span-two | 0.99 | 1.10 | 3.20 |
| par3d_term_time 32 1e-04 smooth | 0.01 | 2.52 | span-two | 3.28 | 1.30 | 3.51 |
| par3d_term_time 32 1e-04 smooth | 0.0001 | 11.4 | span-two | 13.3 | 1.17 | 1.04 |
| par3d_term_time 32 1e-04 smooth | 1e-06 | 23.3 | span-two | 27.2 | 1.17 | 0.89 |
| par3d_term_time 64 1e-04 smooth | 0.01 | 50.0 | span-two | 46.3 | 0.93 | 1.29 |
| par3d_term_time 64 1e-04 smooth | 0.0001 | 215 | span-two | 251 | 1.17 | 1.87 |
| par3d_term_time 64 1e-04 smooth | 1e-06 | 411 | span-two | 546 | 1.33 | 1.65 |
| par3d_cyl 16 1e-03 smooth | 0.01 | 0.06 | span-two | 0.06 | 0.87 | 0.60 |
| par3d_cyl 16 1e-03 smooth | 0.0001 | 0.11 | span-two | 0.11 | 0.98 | 0.44 |
| par3d_cyl 16 1e-03 smooth | 1e-06 | 0.17 | span-two | 0.16 | 0.92 | 0.34 |
| par3d_cyl 32 1e-03 smooth | 0.01 | 1.08 | span-two | 0.81 | 0.75 | 0.74 |
| par3d_cyl 32 1e-03 smooth | 0.0001 | 1.80 | span-two | 1.67 | 0.93 | 0.45 |
| par3d_cyl 32 1e-03 smooth | 1e-06 | 2.29 | span-two | 2.75 | 1.20 | 0.64 |
| par3d_cyl 64 1e-03 smooth | 0.01 | 18.5 | span-two | 12.3 | 0.66 | 1.52 |
| par3d_cyl 64 1e-03 smooth | 0.0001 | 29.1 | span-two | 27.1 | 0.93 | 0.97 |
| par3d_cyl 64 1e-03 smooth | 1e-06 | 34.3 | span-two | 36.5 | 1.07 | 1.47 |
| par3d_cyl 16 1e-04 smooth | 0.01 | 0.11 | span-two | 0.13 | 1.13 | 0.76 |
| par3d_cyl 16 1e-04 smooth | 0.0001 | 0.40 | span-two | 0.37 | 0.92 | 0.34 |
| par3d_cyl 16 1e-04 smooth | 1e-06 | 0.61 | span-two | 0.61 | 1.00 | 0.25 |
| par3d_cyl 32 1e-04 smooth | 0.01 | 1.76 | span-two | 1.85 | 1.05 | 0.54 |
| par3d_cyl 32 1e-04 smooth | 0.0001 | 5.92 | span-two | 6.11 | 1.03 | 0.26 |
| par3d_cyl 32 1e-04 smooth | 1e-06 | 8.74 | span-two | 10.7 | 1.22 | 0.22 |
| par3d_cyl 64 1e-04 smooth | 0.01 | 34.1 | span-two | 34.9 | 1.02 | 0.96 |
| par3d_cyl 64 1e-04 smooth | 0.0001 | 77.7 | span-two | 99.7 | 1.28 | 0.75 |
| par3d_cyl 64 1e-04 smooth | 1e-06 | 121 | span-two | 153 | 1.27 | 0.67 |
| par3d_cyl_time 16 1e-03 smooth | 0.01 | 0.09 | span-two | 0.09 | 0.95 | 0.42 |
| par3d_cyl_time 16 1e-03 smooth | 0.0001 | 0.19 | span-two | 0.20 | 1.02 | 0.32 |
| par3d_cyl_time 16 1e-03 smooth | 1e-06 | 0.27 | span-two | 0.29 | 1.05 | 0.30 |
| par3d_cyl_time 32 1e-03 smooth | 0.01 | 1.82 | span-two | 1.39 | 0.77 | 0.32 |
| par3d_cyl_time 32 1e-03 smooth | 0.0001 | 2.97 | span-two | 3.56 | 1.20 | 0.39 |
| par3d_cyl_time 32 1e-03 smooth | 1e-06 | 4.54 | span-two | 5.03 | 1.11 | 0.36 |
| par3d_cyl_time 64 1e-03 smooth | 0.01 | 31.7 | span-two | 28.7 | 0.90 | 1.52 |
| par3d_cyl_time 64 1e-03 smooth | 0.0001 | 48.9 | span-two | 61.7 | 1.26 | 1.13 |
| par3d_cyl_time 64 1e-03 smooth | 1e-06 | 65.8 | span-two | 94.5 | 1.44 | 1.17 |
| par3d_cyl_time 16 1e-04 smooth | 0.01 | 0.16 | span-two | 0.17 | 1.07 | 0.71 |
| par3d_cyl_time 16 1e-04 smooth | 0.0001 | 0.53 | span-two | 0.50 | 0.94 | 0.34 |
| par3d_cyl_time 16 1e-04 smooth | 1e-06 | 0.83 | span-two | 0.84 | 1.01 | 0.25 |
| par3d_cyl_time 32 1e-04 smooth | 0.01 | 2.81 | span-two | 3.02 | 1.07 | 0.35 |
| par3d_cyl_time 32 1e-04 smooth | 0.0001 | 8.66 | span-two | 9.79 | 1.13 | 0.21 |
| par3d_cyl_time 32 1e-04 smooth | 1e-06 | 13.3 | span-two | 17.1 | 1.28 | 0.19 |
| par3d_cyl_time 64 1e-04 smooth | 0.01 | 53.3 | span-two | 57.2 | 1.07 | 1.02 |
| par3d_cyl_time 64 1e-04 smooth | 0.0001 | 119 | span-two | 155 | 1.30 | 0.71 |
| par3d_cyl_time 64 1e-04 smooth | 1e-06 | 178 | span-two | 262 | 1.47 | 0.78 |

### Criterion of the protocol: `span-alt` faster than the best Newton variant for `par3d_term` or `par3d_term_time` on the finest grid, gap 1e-6, both mu

* `par3d_term`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.79 slower, mu = 1e-04: 1.64 faster)
* `par3d_term_time`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.90 tie, mu = 1e-04: 1.24 faster)

Without disturbed runs:

* `par3d_term`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.79 slower, mu = 1e-04: 1.64 faster)
* `par3d_term_time`: **one mu only, mu = 1e-04** (mu = 1e-03: 0.90 tie, mu = 1e-04: 1.24 faster)

All gaps:

| row | 0.01 | 0.0001 | 1e-06 |
|---|---|---|---|
| par3d_term 64 1e-03 smooth | 2.26 faster | 0.54 slower | 0.79 slower |
| par3d_term 64 1e-04 smooth | 3.57 faster | 2.71 faster | 1.64 faster |
| par3d_term_time 64 1e-03 smooth | 2.00 faster | 0.65 slower | 0.90 tie |
| par3d_term_time 64 1e-04 smooth | 1.40 faster | 1.60 faster | 1.24 faster |

## Job `application`

**Complete.** Tasks in the plan: 54; ok: 54.  Processor: Intel(R) Xeon(R) 6530P.  Nodes: hpcc03.

### Disturbance

Rule: a run is disturbed if one of the two probes (memory, arithmetic) before it or before the next task is more than 1.25 times the median of the job.  Medians: 0.00519 s (memory), 0.00571 s (arithmetic), from 54 probes.

Probe / median, quantiles 50, 90, 99, 100 %: memory 1.00 1.02 1.03 1.03; arithmetic 1.00 1.00 1.01 1.01.

Disturbed runs: 0 of 54 (0 %); 0 runs could not be assigned to a probe.  The probes do not see a disturbance that begins and ends within a run.

| pass | runs | disturbed |
|---|---|---|
| 1 | 18 | 0 |
| 2 | 18 | 0 |
| 3 | 18 | 0 |

For the last run (pass3 par_cyl 128 schur,chol1,eta.3 early 0-3 0.05 1.02) there is no probe after it.

### partial obs., 128^2 cells

| variant | class | passes | disturbed | seconds: median [min, max] | max / min | median without disturbed | PDE | products | problems | undecided | wrong | stored | GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spancut,nested | our method | 3 | 0 | 67.3 [67.2, 67.3] | 1.00 | 67.3 | 50.2 | 368 | 27 | 0 | 0 | 21 | 1.7 |
| spancut,nest1,reuse,keep10 | our method | 3 | 0 | 50.7 [50.4, 50.8] | 1.01 | 50.7 | 32.2 | 233 | 27 | 0 | 0 | 19 | 1.3 |
| spancut,nest1,reuse,keep10,ml.5,alt | our method | 3 | 0 | 34.9 [34.9, 35.0] | 1.00 | 34.9 | 19.4 | 141 | 27 | 0 | 0 | 20 | 1.4 |
| spancut,nest1,reuse,keep10,ml.5 | **no guarantee** | 3 | 0 | 28.0 [27.9, 28.1] | 1.00 | 28.0 | 15.1 | 109 | 27 | 0 | 0 | 20 | 1.4 |
| newton,delta,eta.3 | Newton | 3 | 0 | 89.7 [89.6, 89.8] | 1.00 | 89.7 | 71.8 | 534 | 27 | 0 | 0 | 5 | 0.6 |
| newton,delta,eta.1 | Newton | 3 | 0 | 95.0 [95.0, 95.4] | 1.00 | 95.0 | 75.2 | 561 | 27 | 0 | 0 | 5 | 0.6 |
| newton,delta,eta.3,ml.2,finest,ctol1e-1 | Newton | 3 | 0 | 33.8 [33.7, 33.8] | 1.00 | 33.8 | 20.5 | 152 | 27 | 0 | 0 | 5 | 0.6 |

Wrong or undecided decisions: none

Quotients: time of the best Newton variant / time of our method (Best: best variant with guarantee)

| our method | variant | best Newton variant | all runs | without disturbed runs |
|---|---|---|---|---|
| Best | spancut,nest1,reuse,keep10,ml.5,alt | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.97 tie | 0.97 tie |
| Nested | spancut,nested | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.50 slower | 0.50 slower |
| Reuse | spancut,nest1,reuse,keep10 | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.67 slower | 0.67 slower |
| Alt | spancut,nest1,reuse,keep10,ml.5,alt | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.97 tie | 0.97 tie |
| Every (no guarantee) | spancut,nest1,reuse,keep10,ml.5 | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 1.20 faster | 1.20 faster |

### distributed, 128^2 cells

| variant | class | passes | disturbed | seconds: median [min, max] | max / min | median without disturbed | PDE | products | problems | undecided | wrong | stored | GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spancut,nested | our method | 3 | 0 | 65.5 [65.5, 65.6] | 1.00 | 65.5 | 42.8 | 320 | 26 | 0 | 0 | 20 | 2.8 |
| spancut,nest1,reuse,keep10 | our method | 3 | 0 | 57.6 [57.6, 57.9] | 1.01 | 57.6 | 31.4 | 234 | 26 | 0 | 0 | 19 | 2.1 |
| spancut,nest1,reuse,keep10,ml.5,alt | our method | 3 | 0 | 37.4 [37.3, 37.5] | 1.01 | 37.4 | 16.6 | 124 | 26 | 0 | 0 | 20 | 2.2 |
| spancut,nest1,reuse,keep10,ml.5 | **no guarantee** | 3 | 0 | 31.6 [31.5, 31.6] | 1.00 | 31.6 | 13.4 | 100 | 26 | 0 | 0 | 19 | 2.1 |
| newton,delta,eta.3 | Newton | 3 | 0 | 76.2 [76.2, 76.7] | 1.01 | 76.2 | 53.7 | 410 | 26 | 0 | 0 | 5 | 0.9 |
| newton,delta,eta.1 | Newton | 3 | 0 | 92.5 [92.3, 92.6] | 1.00 | 92.5 | 67.7 | 517 | 26 | 0 | 0 | 5 | 0.9 |
| newton,delta,eta.3,ml.2,finest,ctol1e-1 | Newton | 3 | 0 | 37.2 [37.0, 37.8] | 1.02 | 37.2 | 18.8 | 143 | 26 | 0 | 0 | 5 | 0.9 |
| schur,dilu1 | Newton | 3 | 0 | 135 [135, 135] | 1.01 | 135 |  | 1193 | 26 | 0 | 0 | 20 | 1.0 |
| schur,dilu4 | Newton | 3 | 0 | 52.5 [52.5, 52.5] | 1.00 | 52.5 |  | 123 | 26 | 0 | 0 | 20 | 1.0 |
| schur,chol1 | Newton | 3 | 0 | 140 [140, 140] | 1.00 | 140 |  | 125 | 26 | 0 | 0 | 20 | 2.6 |
| schur,chol1,eta.3 | Newton | 3 | 0 | 140 [140, 141] | 1.00 | 140 |  | 125 | 26 | 0 | 0 | 20 | 2.6 |

Wrong or undecided decisions: none

Quotients: time of the best Newton variant / time of our method (Best: best variant with guarantee)

| our method | variant | best Newton variant | all runs | without disturbed runs |
|---|---|---|---|---|
| Best | spancut,nest1,reuse,keep10,ml.5,alt | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.99 tie | 0.99 tie |
| Nested | spancut,nested | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.57 slower | 0.57 slower |
| Reuse | spancut,nest1,reuse,keep10 | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.65 slower | 0.65 slower |
| Alt | spancut,nest1,reuse,keep10,ml.5,alt | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 0.99 tie | 0.99 tie |
| Every (no guarantee) | spancut,nest1,reuse,keep10,ml.5 | newton,delta,eta.3,ml.2,finest,ctol1e-1 | 1.18 tie | 1.18 tie |

The decisions of our method are certified by its own bounds.  Newton's method is judged by the better one of its true gap and its own certificate, off the clock.  Products: with G and its adjoint on the finest grid; for `schur` inner iterations on this grid.

## Comparisons that change when the disturbed runs are left out

`table`: none

`large3d`: none

`application`: none

## All variants of the job `table`

SpanCut variants and what is known: `spancut lu w0 t0`: S, full memory; `spancut lu w10 t10`: S, resets, Ritz vectors kept; `spancut lu w10 t0`: S, resets without Ritz vectors (bound only for windows longer than 2k+1); `spancut amg w0 t0`: S, full memory; `spancut lu nested`: S, full memory, start from the coarser grid; `spancut twolevel ml.5 nested alt`: Q, two-level direction in every other step; `spancut twolevel ml.5 nested`: R, no guarantee; `spancut lu w0 t0 prox`: S, full memory, proximal steps in every other iteration; `spancut lu w5 t10 prox`: S, the same with resets, Ritz vectors kept; `spancut lu nested prox`: S, full memory, proximal steps, start from the coarser grid; `spancut icc w0 t0`: S, full memory; `spancut icc w10 t10`: S, resets, Ritz vectors kept; `spancut icc w0 t0 prox`: S, full memory, proximal steps in every other iteration; `spancut icc w5 t10 prox`: S, the same with resets, Ritz vectors kept.

Products: with G and its adjoint on the finest grid; for `schur-*` Krylov iterations on all grids.

| row | variant | class | passes | disturbed | 1e-2: median [min, max] | 1e-4 | 1e-6 | products | largest last gap | GB |
|---|---|---|---|---|---|---|---|---|---|---|
| par_cyl 64 1e-03 rough | spancut lu w0 t0 | S | 5 | 0 | 0.35 [0.35, 0.35] | 0.52 [0.51, 0.52] | 0.70 [0.69, 0.70] | 20 30 40 |  | 0.51 |
| par_cyl 64 1e-03 rough | spancut lu w10 t10 | S | 5 | 0 | 0.35 [0.35, 0.35] | 0.54 [0.54, 0.55] | 0.70 [0.70, 0.71] | 20 30 40 |  | 0.51 |
| par_cyl 64 1e-03 rough | spancut lu w10 t0 | S | 5 | 0 | 0.35 [0.34, 0.35] | 0.56 [0.56, 0.57] | 0.78 [0.78, 0.79] | 20 36 52 |  | 0.51 |
| par_cyl 64 1e-03 rough | spancut amg w0 t0 | S | 5 | 0 | 1.02 [1.02, 1.02] | 1.55 [1.55, 1.55] | 2.10 [2.10, 2.10] | 20 30 40 |  | 0.51 |
| par_cyl 64 1e-03 rough | spancut lu nested | S | 5 | 0 | 0.26 [0.26, 0.27] | 0.48 [0.48, 0.49] | 0.68 [0.68, 0.69] | 12 26 38 |  | 0.51 |
| par_cyl 64 1e-03 rough | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.17 [0.17, 0.17] | 0.59 [0.59, 0.59] | 0.87 [0.86, 0.87] | 0 0 0 | 7.9e-09 | 0.37 |
| par_cyl 64 1e-03 rough | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 2.24 [2.24, 2.27] | 2.62 [2.61, 2.64] | 2.98 [2.97, 3.00] | 0 0 0 | 5.3e-09 | 0.37 |
| par_cyl 64 1e-03 rough | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.32 [0.32, 0.33] | 0.66 [0.66, 0.67] | 0.66 [0.66, 0.67] | 0 0 0 | 1.8e-07 | 0.37 |
| par_cyl 64 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.27 [0.27, 0.28] | 0.54 [0.54, 0.54] | 0.71 [0.71, 0.72] | 16 52 75 | 7.7e-07 | 0.37 |
| par_cyl 64 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.16 [0.16, 0.16] | 0.34 [0.33, 0.34] | 0.49 [0.49, 0.50] | 6 15 24 | 1.4e-07 | 0.35 |
| par_cyl 64 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.18 [0.17, 0.18] | 0.31 [0.31, 0.31] | 0.43 [0.43, 0.43] | 6 13 20 | 7.4e-07 | 0.35 |
| par_cyl 64 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.14 [0.14, 0.15] | 0.31 [0.31, 0.31] | 0.43 [0.43, 0.44] | 6 18 27 | 4.1e-07 | 0.35 |
| par_cyl 64 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.25 [0.25, 0.25] | 0.33 [0.33, 0.34] | 0.45 [0.45, 0.46] | 9 14 21 | 1.6e-07 | 0.35 |
| par_cyl 64 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.20 [0.20, 0.20] | 0.33 [0.33, 0.34] | 0.40 [0.40, 0.40] | 12 20 24 |  | 0.35 |
| par_cyl 64 1e-03 rough | spancut twolevel ml.5 nested | R | 5 | 0 | 0.11 [0.11, 0.11] | 0.25 [0.25, 0.26] | 0.32 [0.32, 0.33] | 6 14 18 |  | 0.35 |
| par_cyl 64 1e-03 rough | spancut lu w0 t0 prox | S | 5 | 0 | 0.39 [0.38, 0.39] | 0.65 [0.65, 0.65] | 0.88 [0.87, 0.88] | 18 30 40 |  | 0.55 |
| par_cyl 64 1e-03 rough | spancut lu w5 t10 prox | S | 5 | 0 | 0.39 [0.39, 0.40] | 0.67 [0.67, 0.68] | 0.90 [0.90, 0.91] | 18 30 40 |  | 0.55 |
| par_cyl 64 1e-03 rough | spancut lu nested prox | S | 5 | 0 | 0.31 [0.30, 0.31] | 0.60 [0.59, 0.60] | 0.80 [0.79, 0.81] | 12 26 36 |  | 0.55 |
| par_cyl 64 1e-05 rough | spancut lu w0 t0 | S | 5 | 0 | 0.42 [0.41, 0.42] | 0.79 [0.79, 0.80] | 1.32 [1.31, 1.33] | 22 44 72 |  | 0.74 |
| par_cyl 64 1e-05 rough | spancut lu w10 t10 | S | 5 | 0 | 0.39 [0.39, 0.39] | 0.82 [0.82, 0.83] | 1.29 [1.28, 1.29] | 22 44 76 |  | 0.74 |
| par_cyl 64 1e-05 rough | spancut lu w10 t0 | S | 5 | 0 | 0.39 [0.38, 0.39] | 0.79 [0.79, 0.80] | 1.35 [1.35, 1.36] | 22 54 102 |  | 0.74 |
| par_cyl 64 1e-05 rough | spancut amg w0 t0 | S | 5 | 0 | 1.16 [1.16, 1.17] | 2.35 [2.34, 2.36] | 3.92 [3.91, 3.93] | 22 44 72 |  | 0.74 |
| par_cyl 64 1e-05 rough | spancut lu nested | S | 5 | 0 | 0.59 [0.58, 0.59] | 0.98 [0.97, 0.98] | 1.54 [1.53, 1.55] | 18 42 72 |  | 0.74 |
| par_cyl 64 1e-05 rough | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.54 [0.54, 0.54] | 1.26 [1.26, 1.26] | 1.54 [1.54, 1.55] | 0 0 0 | 4.3e-07 | 0.54 |
| par_cyl 64 1e-05 rough | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 1.79 [1.77, 1.80] | 1.98 [1.95, 1.98] | 2.15 [2.12, 2.15] | 0 0 0 | 4.5e-08 | 0.54 |
| par_cyl 64 1e-05 rough | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.81 [0.81, 0.82] | 2.56 [2.56, 2.60] | 3.22 [3.21, 3.26] | 0 0 0 | 7.6e-07 | 0.54 |
| par_cyl 64 1e-05 rough | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 3.35 [3.31, 3.36] | 8.03 [8.00, 8.07] | 9.62 [9.60, 9.67] | 0 0 0 | 4.2e-07 | 0.54 |
| par_cyl 64 1e-05 rough | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 1.49 [1.48, 1.49] | 3.96 [3.95, 3.99] | 5.56 [5.54, 5.60] | 176 517 737 | 5.2e-07 | 0.54 |
| par_cyl 64 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 2.52 [2.48, 2.54] | 15.7 [15.5, 15.9] | -- [--, --] | 44 158 - | 7.9e-06 | 0.44 |
| par_cyl 64 1e-05 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 7.59 [7.50, 7.70] | -- [--, --] | -- [--, --] | 96 - - | 4.7e-04 | 0.44 |
| par_cyl 64 1e-05 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 1.83 [1.82, 1.86] | 6.29 [6.25, 6.35] | 8.42 [8.37, 8.51] | 81 271 361 | 5.2e-07 | 0.44 |
| par_cyl 64 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 1.64 [1.63, 1.66] | 14.6 [14.4, 14.8] | 20.6 [20.3, 20.9] | 33 158 210 | 8.0e-07 | 0.44 |
| par_cyl 64 1e-05 rough | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.33 [0.33, 0.34] | 0.83 [0.83, 0.84] | 1.51 [1.50, 1.52] | 14 34 54 |  | 0.44 |
| par_cyl 64 1e-05 rough | spancut twolevel ml.5 nested | R | 5 | 0 | 0.38 [0.38, 0.38] | 0.88 [0.88, 0.89] | 1.56 [1.55, 1.57] | 12 26 42 |  | 0.44 |
| par_cyl 64 1e-05 rough | spancut lu w0 t0 prox | S | 5 | 0 | 0.46 [0.46, 0.46] | 0.86 [0.85, 0.86] | 1.31 [1.31, 1.32] | 20 40 62 |  | 0.71 |
| par_cyl 64 1e-05 rough | spancut lu w5 t10 prox | S | 5 | 0 | 0.43 [0.42, 0.44] | 0.85 [0.85, 0.86] | 1.38 [1.38, 1.39] | 20 40 66 |  | 0.71 |
| par_cyl 64 1e-05 rough | spancut lu nested prox | S | 5 | 0 | 0.52 [0.51, 0.52] | 0.91 [0.90, 0.92] | 1.46 [1.45, 1.46] | 16 36 62 |  | 0.71 |
| par_cyl 64 1e-03 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.18 [0.18, 0.18] | 0.26 [0.26, 0.27] | 0.34 [0.34, 0.34] | 10 16 22 |  | 0.40 |
| par_cyl 64 1e-03 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.18 [0.17, 0.18] | 0.26 [0.26, 0.26] | 0.33 [0.33, 0.34] | 10 16 22 |  | 0.40 |
| par_cyl 64 1e-03 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.18 [0.17, 0.18] | 0.26 [0.25, 0.26] | 0.33 [0.33, 0.33] | 10 16 22 |  | 0.40 |
| par_cyl 64 1e-03 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.46 [0.46, 0.46] | 0.74 [0.74, 0.74] | 1.17 [1.17, 1.18] | 10 16 26 |  | 0.40 |
| par_cyl 64 1e-03 smooth | spancut lu nested | S | 5 | 0 | 0.11 [0.11, 0.12] | 0.21 [0.21, 0.21] | 0.34 [0.34, 0.34] | 4 12 22 |  | 0.40 |
| par_cyl 64 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.27 [0.27, 0.27] | 0.27 [0.27, 0.27] | 0.51 [0.51, 0.51] | 0 0 0 | 4.2e-08 | 0.36 |
| par_cyl 64 1e-03 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 2.14 [2.13, 2.15] | 2.25 [2.24, 2.26] | 2.44 [2.43, 2.45] | 0 0 0 | 7.3e-07 | 0.36 |
| par_cyl 64 1e-03 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.11 [0.11, 0.11] | 0.37 [0.37, 0.37] | 0.50 [0.50, 0.50] | 0 0 0 | 5.9e-09 | 0.36 |
| par_cyl 64 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.14 [0.14, 0.15] | 0.24 [0.24, 0.24] | 0.39 [0.39, 0.40] | 4 17 38 | 2.8e-07 | 0.36 |
| par_cyl 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.09 [0.09, 0.09] | 0.21 [0.21, 0.21] | 0.32 [0.32, 0.32] | 4 11 18 | 2.9e-09 | 0.33 |
| par_cyl 64 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.09 [0.09, 0.09] | 0.28 [0.28, 0.28] | 0.35 [0.35, 0.36] | 4 16 21 | 1.0e-08 | 0.33 |
| par_cyl 64 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.12 [0.11, 0.12] | 0.24 [0.24, 0.24] | 0.41 [0.41, 0.41] | 6 15 28 | 4.1e-08 | 0.33 |
| par_cyl 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.11 [0.11, 0.11] | 0.25 [0.25, 0.25] | 0.35 [0.35, 0.36] | 4 13 20 | 1.1e-09 | 0.33 |
| par_cyl 64 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.09 [0.09, 0.09] | 0.18 [0.18, 0.18] | 0.24 [0.24, 0.24] | 6 12 16 |  | 0.33 |
| par_cyl 64 1e-03 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.13 [0.13, 0.13] | 0.21 [0.21, 0.21] | 0.24 [0.24, 0.24] | 8 12 14 |  | 0.33 |
| par_cyl 64 1e-03 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.19 [0.19, 0.20] | 0.30 [0.29, 0.30] | 0.36 [0.36, 0.36] | 10 16 20 |  | 0.41 |
| par_cyl 64 1e-03 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.20 [0.20, 0.21] | 0.30 [0.30, 0.30] | 0.36 [0.36, 0.36] | 10 16 20 |  | 0.41 |
| par_cyl 64 1e-03 smooth | spancut lu nested prox | S | 5 | 0 | 0.11 [0.11, 0.11] | 0.24 [0.24, 0.24] | 0.36 [0.36, 0.36] | 4 12 20 |  | 0.41 |
| par_cyl 64 1e-04 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.20 [0.20, 0.21] | 0.43 [0.42, 0.43] | 0.84 [0.84, 0.85] | 10 26 54 |  | 0.61 |
| par_cyl 64 1e-04 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.19 [0.18, 0.19] | 0.43 [0.43, 0.44] | 0.83 [0.83, 0.84] | 10 26 52 |  | 0.61 |
| par_cyl 64 1e-04 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.19 [0.18, 0.19] | 0.41 [0.40, 0.41] | 0.87 [0.86, 0.87] | 10 26 64 |  | 0.61 |
| par_cyl 64 1e-04 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.48 [0.47, 0.48] | 1.75 [1.74, 1.76] | 2.87 [2.86, 2.88] | 10 38 60 |  | 0.61 |
| par_cyl 64 1e-04 smooth | spancut lu nested | S | 5 | 0 | 0.21 [0.20, 0.21] | 0.52 [0.52, 0.53] | 0.93 [0.92, 0.94] | 6 30 56 |  | 0.61 |
| par_cyl 64 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.11 [0.11, 0.12] | 0.38 [0.38, 0.38] | 0.59 [0.59, 0.59] | 0 0 0 | 5.1e-08 | 0.36 |
| par_cyl 64 1e-04 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 1.73 [1.72, 1.74] | 1.80 [1.79, 1.81] | 1.96 [1.95, 1.97] | 0 0 0 | 3.7e-07 | 0.36 |
| par_cyl 64 1e-04 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.43 [0.43, 0.44] | 0.48 [0.48, 0.48] | 0.71 [0.71, 0.72] | 0 0 0 | 1.4e-07 | 0.36 |
| par_cyl 64 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.80 [0.79, 0.81] | 1.55 [1.52, 1.57] | 1.87 [1.84, 1.89] | 71 174 219 | 1.6e-08 | 0.36 |
| par_cyl 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.75 [0.75, 0.75] | 2.05 [2.05, 2.06] | 2.49 [2.48, 2.50] | 20 54 65 | 2.1e-07 | 0.40 |
| par_cyl 64 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 1.67 [1.67, 1.68] | 3.45 [3.43, 3.46] | 3.85 [3.82, 3.85] | 37 81 92 | 6.3e-07 | 0.40 |
| par_cyl 64 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.79 [0.79, 0.80] | 1.10 [1.10, 1.10] | 1.34 [1.33, 1.34] | 41 61 76 | 7.3e-07 | 0.40 |
| par_cyl 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 1.07 [1.07, 1.08] | 1.72 [1.71, 1.72] | 2.20 [2.19, 2.21] | 29 47 60 | 7.4e-07 | 0.40 |
| par_cyl 64 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.13 [0.13, 0.14] | 0.51 [0.51, 0.52] | 0.82 [0.82, 0.82] | 8 28 44 |  | 0.40 |
| par_cyl 64 1e-04 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.21 [0.21, 0.21] | 0.47 [0.47, 0.47] | 0.67 [0.67, 0.67] | 10 20 26 |  | 0.40 |
| par_cyl 64 1e-04 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.22 [0.22, 0.23] | 0.41 [0.41, 0.42] | 0.73 [0.72, 0.74] | 10 22 40 |  | 0.58 |
| par_cyl 64 1e-04 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.21 [0.21, 0.21] | 0.40 [0.39, 0.40] | 0.75 [0.74, 0.75] | 10 22 40 |  | 0.58 |
| par_cyl 64 1e-04 smooth | spancut lu nested prox | S | 5 | 0 | 0.21 [0.21, 0.21] | 0.53 [0.53, 0.53] | 0.99 [0.98, 0.99] | 6 26 50 |  | 0.58 |
| par_cyl 64 1e-05 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.22 [0.22, 0.23] | 0.81 [0.81, 0.81] | 1.79 [1.79, 1.80] | 10 50 98 |  | 0.87 |
| par_cyl 64 1e-05 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.21 [0.21, 0.22] | 0.85 [0.84, 0.85] | 2.06 [2.06, 2.07] | 10 50 126 |  | 0.87 |
| par_cyl 64 1e-05 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.21 [0.21, 0.21] | 0.79 [0.78, 0.79] | 2.26 [2.25, 2.28] | 10 56 180 |  | 0.87 |
| par_cyl 64 1e-05 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.50 [0.50, 0.50] | 2.83 [2.82, 2.83] | 5.36 [5.35, 5.37] | 10 58 102 |  | 0.87 |
| par_cyl 64 1e-05 smooth | spancut lu nested | S | 5 | 0 | 0.36 [0.35, 0.36] | 0.93 [0.92, 0.93] | 2.04 [2.02, 2.04] | 8 46 100 |  | 0.87 |
| par_cyl 64 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.44 [0.44, 0.45] | 0.69 [0.69, 0.69] | 0.97 [0.97, 0.98] | 0 0 0 | 3.1e-07 | 0.37 |
| par_cyl 64 1e-05 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 1.32 [1.30, 1.32] | 1.43 [1.41, 1.43] | 1.65 [1.63, 1.65] | 0 0 0 | 2.0e-08 | 0.37 |
| par_cyl 64 1e-05 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.25 [0.25, 0.25] | 1.18 [1.18, 1.19] | 1.51 [1.50, 1.52] | 0 0 0 | 2.9e-08 | 0.37 |
| par_cyl 64 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 1.23 [1.22, 1.24] | 3.22 [3.22, 3.24] | 4.08 [4.08, 4.10] | 0 0 0 | 1.3e-07 | 0.37 |
| par_cyl 64 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 2.46 [2.44, 2.51] | 4.94 [4.89, 5.03] | 6.50 [6.43, 6.61] | 303 641 857 | 1.4e-07 | 0.37 |
| par_cyl 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 13.9 [13.8, 14.4] | -- [--, --] | -- [--, --] | 113 - - | 1.0e-03 | 0.54 |
| par_cyl 64 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.4e-02 | 0.54 |
| par_cyl 64 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 2.93 [2.91, 2.96] | 6.90 [6.86, 6.97] | 7.95 [7.92, 8.05] | 138 363 431 | 8.0e-07 | 0.54 |
| par_cyl 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 10.3 [10.2, 10.6] | -- [--, --] | -- [--, --] | 89 - - | 8.6e-03 | 0.54 |
| par_cyl 64 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.26 [0.26, 0.26] | 1.77 [1.75, 1.77] | 3.44 [3.42, 3.44] | 12 52 88 |  | 0.54 |
| par_cyl 64 1e-05 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.35 [0.34, 0.35] | 1.67 [1.63, 1.68] | 3.40 [3.30, 3.41] | 12 40 82 |  | 0.54 |
| par_cyl 64 1e-05 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.25 [0.24, 0.25] | 0.63 [0.63, 0.64] | 2.02 [2.01, 2.03] | 10 32 88 |  | 0.83 |
| par_cyl 64 1e-05 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.27 [0.27, 0.28] | 0.60 [0.59, 0.60] | 1.99 [1.98, 1.99] | 12 30 100 |  | 0.83 |
| par_cyl 64 1e-05 smooth | spancut lu nested prox | S | 5 | 0 | 0.27 [0.27, 0.27] | 0.87 [0.86, 0.87] | 2.04 [2.03, 2.04] | 6 40 86 |  | 0.83 |
| par_cyl 64 1e-06 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.47 [0.47, 0.47] | 1.45 [1.44, 1.46] | 3.91 [3.90, 3.93] | 10 66 160 |  | 1.29 |
| par_cyl 64 1e-06 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.37 [0.37, 0.37] | 1.20 [1.20, 1.21] | 4.45 [4.44, 4.47] | 10 62 264 |  | 1.29 |
| par_cyl 64 1e-06 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.37 [0.36, 0.37] | 1.21 [1.20, 1.22] | 4.90 [4.84, 4.93] | 10 76 390 |  | 1.29 |
| par_cyl 64 1e-06 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.72 [0.72, 0.73] | 3.67 [3.66, 3.68] | 9.72 [9.69, 9.74] | 10 68 162 |  | 1.29 |
| par_cyl 64 1e-06 smooth | spancut lu nested | S | 5 | 0 | 0.64 [0.64, 0.64] | 1.37 [1.37, 1.38] | 4.36 [4.35, 4.38] | 8 54 168 |  | 1.29 |
| par_cyl 64 1e-06 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 2.59 [2.58, 2.60] | 5.41 [5.40, 5.42] | -- [--, --] | 0 0 - | 9.1e-05 | 0.45 |
| par_cyl 64 1e-06 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 1.63 [1.60, 1.64] | 1.82 [1.78, 1.82] | 2.04 [2.00, 2.04] | 0 0 0 | 1.4e-08 | 0.45 |
| par_cyl 64 1e-06 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 3.15 [3.15, 3.16] | 7.94 [7.93, 7.96] | 8.28 [8.28, 8.30] | 0 0 0 | 1.6e-08 | 0.45 |
| par_cyl 64 1e-06 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 8.90 [8.74, 8.92] | -- [--, --] | -- [--, --] | 1203 - - | 7.9e-03 | 0.45 |
| par_cyl 64 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 7.4e-02 | 0.81 |
| par_cyl 64 1e-06 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 3.2e-02 | 0.81 |
| par_cyl 64 1e-06 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.2e-02 | 0.81 |
| par_cyl 64 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.7e-02 | 0.81 |
| par_cyl 64 1e-06 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.34 [0.33, 0.34] | 2.39 [2.38, 2.42] | 11.3 [11.2, 11.4] | 12 60 178 |  | 0.81 |
| par_cyl 64 1e-06 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.48 [0.47, 0.48] | 3.89 [3.85, 3.93] | 15.8 [15.6, 15.9] | 12 62 186 |  | 0.81 |
| par_cyl 64 1e-06 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.45 [0.45, 0.45] | 0.88 [0.88, 0.89] | 3.41 [3.40, 3.42] | 10 32 120 |  | 1.22 |
| par_cyl 64 1e-06 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.38 [0.38, 0.39] | 0.82 [0.82, 0.83] | 3.75 [3.74, 3.77] | 10 32 176 |  | 1.22 |
| par_cyl 64 1e-06 smooth | spancut lu nested prox | S | 5 | 0 | 0.40 [0.40, 0.40] | 1.06 [1.05, 1.07] | 3.38 [3.37, 3.39] | 6 42 120 |  | 1.22 |
| par3d_cyl 16 1e-03 smooth | spancut icc w0 t0 | S | 5 | 0 | 0.08 [0.08, 0.08] | 0.12 [0.12, 0.12] | 0.17 [0.17, 0.17] | 14 22 32 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut icc w10 t10 | S | 5 | 0 | 0.07 [0.07, 0.08] | 0.11 [0.11, 0.11] | 0.17 [0.17, 0.17] | 14 22 32 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.09 [0.09, 0.10] | 0.13 [0.13, 0.14] | 0.18 [0.18, 0.19] | 14 20 28 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.21 [0.21, 0.22] | 0.33 [0.33, 0.33] | 0.50 [0.50, 0.51] | 14 22 34 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut lu nested | S | 5 | 0 | 0.07 [0.07, 0.08] | 0.14 [0.13, 0.14] | 0.20 [0.19, 0.21] | 10 20 30 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0 0 0 | 4.0e-09 | 0.26 |
| par3d_cyl 16 1e-03 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 0.13 [0.12, 0.13] | 0.14 [0.13, 0.14] | 0.15 [0.15, 0.15] | 0 0 0 | 2.3e-07 | 0.26 |
| par3d_cyl 16 1e-03 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 0.05 [0.05, 0.05] | 0 0 0 | 7.4e-08 | 0.26 |
| par3d_cyl 16 1e-03 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 0.19 [0.19, 0.20] | 0.27 [0.27, 0.27] | 0.36 [0.36, 0.36] | 0 0 0 | 9.2e-08 | 0.26 |
| par3d_cyl 16 1e-03 smooth | reduced-ssn-cg lu eta0.3 | N | 5 | 0 | 0.23 [0.23, 0.25] | 0.35 [0.35, 0.38] | 0.43 [0.43, 0.47] | 47 71 88 | 3.7e-07 | 0.26 |
| par3d_cyl 16 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.22 [0.21, 0.23] | 0.37 [0.37, 0.40] | 0.47 [0.47, 0.51] | 39 71 92 | 4.5e-08 | 0.26 |
| par3d_cyl 16 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.21 [0.21, 0.21] | 0.26 [0.26, 0.26] | 0.35 [0.35, 0.36] | 33 42 57 | 6.8e-08 | 0.25 |
| par3d_cyl 16 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.21 [0.21, 0.21] | 0.30 [0.30, 0.30] | 0.30 [0.30, 0.30] | 32 47 47 | 3.8e-07 | 0.25 |
| par3d_cyl 16 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.23 [0.23, 0.23] | 0.31 [0.31, 0.31] | 0.40 [0.39, 0.40] | 39 52 67 | 6.8e-08 | 0.25 |
| par3d_cyl 16 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.22 [0.22, 0.22] | 0.26 [0.26, 0.26] | 0.34 [0.34, 0.34] | 33 40 53 | 1.3e-07 | 0.25 |
| par3d_cyl 16 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.08 [0.08, 0.08] | 0.13 [0.13, 0.13] | 0.21 [0.21, 0.21] | 12 20 32 |  | 0.25 |
| par3d_cyl 16 1e-03 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.08 [0.08, 0.08] | 0.14 [0.14, 0.14] | 0.18 [0.18, 0.18] | 12 20 26 |  | 0.25 |
| par3d_cyl 16 1e-03 smooth | spancut icc w0 t0 prox | S | 5 | 0 | 0.06 [0.06, 0.06] | 0.10 [0.10, 0.10] | 0.16 [0.16, 0.16] | 10 18 28 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut icc w5 t10 prox | S | 5 | 0 | 0.06 [0.06, 0.06] | 0.10 [0.10, 0.11] | 0.16 [0.16, 0.17] | 10 18 28 |  | 0.27 |
| par3d_cyl 16 1e-03 smooth | spancut lu nested prox | S | 5 | 0 | 0.08 [0.08, 0.08] | 0.13 [0.13, 0.14] | 0.17 [0.17, 0.17] | 10 18 24 |  | 0.27 |
| par3d_cyl 16 1e-05 smooth | spancut icc w0 t0 | S | 5 | 0 | 0.21 [0.20, 0.21] | 1.03 [1.02, 1.04] | 1.74 [1.73, 1.76] | 26 136 208 |  | 0.52 |
| par3d_cyl 16 1e-05 smooth | spancut icc w10 t10 | S | 5 | 0 | 0.18 [0.18, 0.18] | 0.87 [0.87, 0.88] | 1.67 [1.66, 1.68] | 26 144 290 |  | 0.52 |
| par3d_cyl 16 1e-05 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.19 [0.19, 0.19] | 1.05 [1.05, 1.06] | 1.78 [1.77, 1.80] | 20 130 206 |  | 0.52 |
| par3d_cyl 16 1e-05 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.42 [0.42, 0.42] | 2.34 [2.33, 2.35] | 3.77 [3.77, 3.81] | 24 136 208 |  | 0.52 |
| par3d_cyl 16 1e-05 smooth | spancut lu nested | S | 5 | 0 | 0.27 [0.27, 0.28] | 1.07 [1.07, 1.08] | 2.06 [2.05, 2.06] | 26 128 226 |  | 0.52 |
| par3d_cyl 16 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 0.34 [0.33, 0.34] | 0.39 [0.39, 0.40] | -- [--, --] | 0 0 - | 7.4e-06 | 0.27 |
| par3d_cyl 16 1e-05 smooth | schur-pcg dilu1 eta0.3 path | N | 5 | 0 | 0.32 [0.32, 0.32] | 0.33 [0.33, 0.33] | 0.34 [0.34, 0.34] | 0 0 0 | 5.0e-07 | 0.27 |
| par3d_cyl 16 1e-05 smooth | schur-pcg dilu1 eta0.1 | N | 5 | 0 | 0.36 [0.36, 0.37] | 0.45 [0.45, 0.46] | 0.47 [0.47, 0.47] | 0 0 0 | 6.2e-09 | 0.27 |
| par3d_cyl 16 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 2.49 [2.48, 2.50] | -- [--, --] | -- [--, --] | 0 - - | 3.2e-03 | 0.27 |
| par3d_cyl 16 1e-05 smooth | reduced-ssn-cg lu eta0.3 | N | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.8e-02 | 0.27 |
| par3d_cyl 16 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 3.4e-02 | 0.27 |
| par3d_cyl 16 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.3e-02 | 0.40 |
| par3d_cyl 16 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.1e-02 | 0.40 |
| par3d_cyl 16 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 3.32 [3.32, 3.32] | -- [--, --] | -- [--, --] | 555 - - | 5.3e-03 | 0.40 |
| par3d_cyl 16 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.3e-02 | 0.40 |
| par3d_cyl 16 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.23 [0.22, 0.23] | 1.07 [1.07, 1.07] | 2.25 [2.25, 2.27] | 28 128 232 |  | 0.40 |
| par3d_cyl 16 1e-05 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.22 [0.22, 0.22] | 1.09 [1.09, 1.09] | 2.57 [2.57, 2.60] | 24 122 234 |  | 0.40 |
| par3d_cyl 16 1e-05 smooth | spancut icc w0 t0 prox | S | 5 | 0 | 0.15 [0.15, 0.15] | 0.39 [0.38, 0.39] | 0.74 [0.74, 0.75] | 16 52 96 |  | 0.49 |
| par3d_cyl 16 1e-05 smooth | spancut icc w5 t10 prox | S | 5 | 0 | 0.12 [0.12, 0.12] | 0.37 [0.37, 0.37] | 0.69 [0.69, 0.70] | 16 54 104 |  | 0.49 |
| par3d_cyl 16 1e-05 smooth | spancut lu nested prox | S | 5 | 0 | 0.19 [0.19, 0.19] | 0.53 [0.53, 0.54] | 0.90 [0.90, 0.91] | 20 64 102 |  | 0.49 |
| par_partial 64 1e-03 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.16 [0.16, 0.16] | 0.23 [0.22, 0.23] | 0.27 [0.26, 0.27] | 10 16 20 |  | 0.31 |
| par_partial 64 1e-03 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.16 [0.16, 0.16] | 0.22 [0.22, 0.22] | 0.25 [0.25, 0.26] | 10 16 20 |  | 0.31 |
| par_partial 64 1e-03 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.15 [0.15, 0.16] | 0.21 [0.21, 0.22] | 0.25 [0.25, 0.26] | 10 16 20 |  | 0.31 |
| par_partial 64 1e-03 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.50 [0.49, 0.50] | 0.76 [0.76, 0.76] | 0.94 [0.94, 0.94] | 10 16 20 |  | 0.31 |
| par_partial 64 1e-03 smooth | spancut lu nested | S | 5 | 0 | 0.09 [0.09, 0.10] | 0.15 [0.15, 0.16] | 0.21 [0.21, 0.22] | 4 10 16 |  | 0.31 |
| par_partial 64 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 5 | 0 | 0.31 [0.31, 0.31] | 0.67 [0.67, 0.67] | 1.01 [1.01, 1.01] | 0 0 0 | 8.1e-08 | 0.41 |
| par_partial 64 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 5 | 0 | 0.43 [0.43, 0.44] | 0.80 [0.80, 0.81] | 1.13 [1.13, 1.13] | 0 0 0 | 7.1e-07 | 0.41 |
| par_partial 64 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 5 | 0 | 0.37 [0.35, 0.37] | 0.76 [0.73, 0.76] | 1.36 [1.33, 1.37] | 0 0 0 | 2.2e-08 | 0.41 |
| par_partial 64 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.11 [0.11, 0.11] | 0.21 [0.20, 0.21] | 0.36 [0.36, 0.37] | 4 19 43 | 7.3e-10 | 0.41 |
| par_partial 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.07 [0.06, 0.07] | 0.18 [0.18, 0.19] | 0.29 [0.29, 0.30] | 4 14 23 | 6.8e-10 | 0.29 |
| par_partial 64 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.08 [0.08, 0.08] | 0.22 [0.22, 0.23] | 0.22 [0.22, 0.23] | 4 16 16 | 4.0e-07 | 0.29 |
| par_partial 64 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.08 [0.08, 0.08] | 0.22 [0.22, 0.22] | 0.33 [0.33, 0.34] | 6 20 31 | 6.8e-10 | 0.29 |
| par_partial 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.09 [0.09, 0.09] | 0.23 [0.23, 0.23] | 0.23 [0.23, 0.23] | 4 16 16 | 2.4e-07 | 0.29 |
| par_partial 64 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.07 [0.07, 0.07] | 0.11 [0.11, 0.11] | 0.18 [0.18, 0.18] | 6 10 16 |  | 0.29 |
| par_partial 64 1e-03 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.10 [0.10, 0.10] | 0.15 [0.15, 0.15] | 0.20 [0.20, 0.20] | 8 12 16 |  | 0.29 |
| par_partial 64 1e-03 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.17 [0.17, 0.17] | 0.22 [0.22, 0.22] | 0.26 [0.26, 0.27] | 10 14 18 |  | 0.33 |
| par_partial 64 1e-03 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.16 [0.16, 0.17] | 0.21 [0.21, 0.21] | 0.26 [0.26, 0.26] | 10 14 18 |  | 0.33 |
| par_partial 64 1e-03 smooth | spancut lu nested prox | S | 5 | 0 | 0.10 [0.09, 0.10] | 0.18 [0.17, 0.18] | 0.24 [0.24, 0.24] | 4 10 16 |  | 0.33 |
| par_partial 64 1e-05 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.23 [0.22, 0.23] | 0.31 [0.31, 0.32] | 0.49 [0.48, 0.49] | 10 18 36 |  | 0.38 |
| par_partial 64 1e-05 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.17 [0.17, 0.17] | 0.25 [0.24, 0.25] | 0.41 [0.41, 0.41] | 10 18 34 |  | 0.38 |
| par_partial 64 1e-05 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.17 [0.17, 0.17] | 0.24 [0.24, 0.24] | 0.44 [0.44, 0.45] | 10 18 40 |  | 0.38 |
| par_partial 64 1e-05 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.55 [0.54, 0.55] | 0.90 [0.90, 0.90] | 1.87 [1.86, 1.87] | 10 18 40 |  | 0.38 |
| par_partial 64 1e-05 smooth | spancut lu nested | S | 5 | 0 | 0.16 [0.16, 0.17] | 0.27 [0.27, 0.27] | 0.49 [0.49, 0.49] | 4 14 38 |  | 0.38 |
| par_partial 64 1e-05 smooth | prox-schur-pcg dilu4 g0.3 | N | 5 | 0 | 1.05 [1.05, 1.05] | 4.49 [4.48, 4.49] | -- [--, --] | 0 0 - | 1.5e-04 | 0.42 |
| par_partial 64 1e-05 smooth | prox-schur-pcg chol1 g0.3 | N | 5 | 0 | 1.14 [1.12, 1.14] | -- [--, --] | -- [--, --] | 0 - - | 3.8e-04 | 0.42 |
| par_partial 64 1e-05 smooth | prox-schur-pcg chol1 g0.1 | N | 5 | 0 | 1.06 [1.06, 1.07] | 5.77 [5.76, 5.79] | -- [--, --] | 0 0 - | 8.1e-05 | 0.42 |
| par_partial 64 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.33 [0.32, 0.33] | 1.11 [1.10, 1.13] | 2.25 [2.24, 2.31] | 28 145 323 | 2.6e-07 | 0.42 |
| par_partial 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.51 [0.50, 0.54] | 4.77 [4.75, 4.87] | -- [--, --] | 19 153 - | 1.4e-06 | 0.32 |
| par_partial 64 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.65 [0.64, 0.65] | 6.68 [6.63, 6.74] | -- [--, --] | 31 227 - | 4.0e-06 | 0.32 |
| par_partial 64 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.30 [0.29, 0.31] | 2.82 [2.82, 2.85] | 12.9 [12.9, 13.0] | 19 181 521 | 6.0e-07 | 0.32 |
| par_partial 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.35 [0.34, 0.35] | 3.03 [3.02, 3.07] | -- [--, --] | 13 115 - | 2.0e-06 | 0.32 |
| par_partial 64 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.08 [0.08, 0.08] | 0.23 [0.23, 0.23] | 0.63 [0.63, 0.63] | 6 16 36 |  | 0.32 |
| par_partial 64 1e-05 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.09 [0.09, 0.09] | 0.24 [0.24, 0.24] | 0.94 [0.93, 0.94] | 6 14 32 |  | 0.32 |
| par_partial 64 1e-05 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.22 [0.21, 0.22] | 0.31 [0.31, 0.31] | 0.47 [0.47, 0.48] | 10 18 32 |  | 0.36 |
| par_partial 64 1e-05 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.19 [0.19, 0.19] | 0.28 [0.28, 0.28] | 0.47 [0.47, 0.48] | 10 18 32 |  | 0.36 |
| par_partial 64 1e-05 smooth | spancut lu nested prox | S | 5 | 0 | 0.16 [0.16, 0.16] | 0.29 [0.29, 0.29] | 0.50 [0.49, 0.50] | 4 14 32 |  | 0.36 |
| par_term_var 64 1e-03 rough | spancut lu w0 t0 | S | 5 | 0 | 0.12 [0.12, 0.13] | 0.18 [0.18, 0.18] | 0.22 [0.22, 0.23] | 10 14 18 |  | 0.28 |
| par_term_var 64 1e-03 rough | spancut lu w10 t10 | S | 5 | 0 | 0.14 [0.14, 0.15] | 0.20 [0.19, 0.20] | 0.24 [0.24, 0.24] | 10 14 18 |  | 0.28 |
| par_term_var 64 1e-03 rough | spancut lu w10 t0 | S | 5 | 0 | 0.14 [0.14, 0.15] | 0.20 [0.19, 0.20] | 0.24 [0.24, 0.24] | 10 14 18 |  | 0.28 |
| par_term_var 64 1e-03 rough | spancut amg w0 t0 | S | 5 | 0 | 0.47 [0.46, 0.47] | 0.67 [0.66, 0.67] | 0.86 [0.84, 0.86] | 10 14 18 |  | 0.28 |
| par_term_var 64 1e-03 rough | spancut lu nested | S | 5 | 0 | 0.07 [0.06, 0.07] | 0.11 [0.11, 0.11] | 0.17 [0.17, 0.17] | 4 8 14 |  | 0.28 |
| par_term_var 64 1e-03 rough | prox-schur-pcg dilu4 g0.3 | N | 5 | 0 | 0.87 [0.87, 0.87] | 2.79 [2.78, 2.79] | 9.34 [9.31, 9.36] | 0 0 0 | 7.3e-08 | 0.41 |
| par_term_var 64 1e-03 rough | prox-schur-pcg chol1 g0.3 | N | 5 | 0 | 0.65 [0.64, 0.65] | 1.36 [1.32, 1.36] | 1.72 [1.67, 1.72] | 0 0 0 | 4.7e-07 | 0.41 |
| par_term_var 64 1e-03 rough | prox-schur-pcg chol1 g0.1 | N | 5 | 0 | 0.62 [0.62, 0.64] | 1.33 [1.32, 1.35] | 1.67 [1.64, 1.69] | 0 0 0 | 6.7e-07 | 0.41 |
| par_term_var 64 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.10 [0.10, 0.10] | 0.14 [0.14, 0.15] | 0.21 [0.21, 0.22] | 4 11 22 | 4.0e-07 | 0.41 |
| par_term_var 64 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.03 [0.03, 0.03] | 0.06 [0.06, 0.06] | 0.13 [0.13, 0.13] | 1 4 13 | 4.0e-07 | 0.27 |
| par_term_var 64 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.04 [0.04, 0.04] | 0.08 [0.08, 0.08] | 0.16 [0.16, 0.16] | 1 6 15 | 9.4e-07 | 0.27 |
| par_term_var 64 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.03 [0.03, 0.03] | 0.13 [0.13, 0.13] | 0.20 [0.20, 0.20] | 1 13 22 | 9.5e-08 | 0.27 |
| par_term_var 64 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.16 [0.16, 0.16] | 1 4 13 | 4.8e-07 | 0.27 |
| par_term_var 64 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.08 [0.08, 0.08] | 0.10 [0.10, 0.10] | 0.15 [0.15, 0.15] | 8 10 16 |  | 0.27 |
| par_term_var 64 1e-03 rough | spancut twolevel ml.5 nested | R | 5 | 0 | 0.06 [0.06, 0.06] | 0.10 [0.10, 0.10] | 0.12 [0.12, 0.12] | 6 10 12 |  | 0.27 |
| par_term_var 64 1e-03 rough | spancut lu w0 t0 prox | S | 5 | 0 | 0.15 [0.15, 0.15] | 0.21 [0.20, 0.21] | 0.26 [0.25, 0.26] | 10 14 18 |  | 0.29 |
| par_term_var 64 1e-03 rough | spancut lu w5 t10 prox | S | 5 | 0 | 0.17 [0.17, 0.17] | 0.22 [0.22, 0.23] | 0.27 [0.27, 0.28] | 10 14 18 |  | 0.29 |
| par_term_var 64 1e-03 rough | spancut lu nested prox | S | 5 | 0 | 0.07 [0.07, 0.07] | 0.12 [0.12, 0.13] | 0.21 [0.21, 0.21] | 4 8 14 |  | 0.29 |
| par_term_var 64 1e-03 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.21 [0.21, 0.21] | 0.58 [0.57, 0.58] | 1.16 [1.13, 1.17] | 16 42 74 |  | 0.50 |
| par_term_var 64 1e-03 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.22 [0.22, 0.22] | 0.60 [0.58, 0.60] | 1.10 [1.07, 1.10] | 16 42 74 |  | 0.50 |
| par_term_var 64 1e-03 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.22 [0.21, 0.22] | 0.55 [0.54, 0.56] | 1.04 [1.02, 1.05] | 16 46 92 |  | 0.50 |
| par_term_var 64 1e-03 smooth | spancut amg w0 t0 | S | 5 | 0 | 0.68 [0.67, 0.68] | 2.03 [1.99, 2.04] | 3.64 [3.58, 3.66] | 16 46 78 |  | 0.50 |
| par_term_var 64 1e-03 smooth | spancut lu nested | S | 5 | 0 | 0.13 [0.13, 0.13] | 0.32 [0.32, 0.33] | 0.80 [0.79, 0.80] | 4 22 54 |  | 0.50 |
| par_term_var 64 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 5 | 0 | 0.53 [0.52, 0.53] | 0.98 [0.97, 0.98] | 1.75 [1.74, 1.75] | 0 0 0 | 2.0e-07 | 0.38 |
| par_term_var 64 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 5 | 0 | 0.62 [0.61, 0.62] | 1.23 [1.19, 1.23] | 1.87 [1.81, 1.88] | 0 0 0 | 6.8e-07 | 0.38 |
| par_term_var 64 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 5 | 0 | 1.25 [1.21, 1.25] | 1.91 [1.85, 1.92] | 2.15 [2.08, 2.17] | 0 0 0 | 9.8e-07 | 0.38 |
| par_term_var 64 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.30 [0.30, 0.31] | 0.55 [0.55, 0.56] | 0.92 [0.92, 0.93] | 14 57 120 | 4.3e-09 | 0.38 |
| par_term_var 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.08 [0.08, 0.08] | 0.47 [0.47, 0.47] | 1.16 [1.16, 1.17] | 1 21 40 | 5.2e-09 | 0.29 |
| par_term_var 64 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.11 [0.11, 0.11] | 0.37 [0.37, 0.37] | 1.10 [1.10, 1.11] | 1 12 35 | 2.1e-08 | 0.29 |
| par_term_var 64 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.08 [0.08, 0.08] | 0.38 [0.37, 0.38] | 0.74 [0.74, 0.75] | 1 27 56 | 2.7e-09 | 0.29 |
| par_term_var 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.14 [0.14, 0.14] | 0.63 [0.63, 0.63] | 1.47 [1.47, 1.48] | 1 23 46 | 2.3e-09 | 0.29 |
| par_term_var 64 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.06 [0.06, 0.06] | 0.28 [0.28, 0.29] | 0.52 [0.51, 0.52] | 6 26 42 |  | 0.29 |
| par_term_var 64 1e-03 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.06 [0.06, 0.07] | 0.29 [0.29, 0.29] | 0.50 [0.49, 0.50] | 6 22 34 |  | 0.29 |
| par_term_var 64 1e-03 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.30 [0.30, 0.31] | 0.86 [0.86, 0.87] | 1.94 [1.93, 1.95] | 16 40 72 |  | 0.61 |
| par_term_var 64 1e-03 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.31 [0.30, 0.31] | 0.88 [0.87, 0.89] | 1.69 [1.66, 1.69] | 16 40 74 |  | 0.61 |
| par_term_var 64 1e-03 smooth | spancut lu nested prox | S | 5 | 0 | 0.17 [0.17, 0.17] | 0.47 [0.47, 0.48] | 1.32 [1.31, 1.33] | 4 22 54 |  | 0.61 |
| par_term_var 64 1e-04 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.50 [0.49, 0.53] | 2.13 [2.08, 2.15] | 4.14 [4.04, 4.26] | 36 114 176 |  | 0.82 |
| par_term_var 64 1e-04 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.51 [0.50, 0.51] | 1.81 [1.78, 1.82] | 3.30 [3.24, 3.32] | 36 124 228 |  | 0.82 |
| par_term_var 64 1e-04 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.52 [0.51, 0.52] | 1.91 [1.89, 1.92] | 3.60 [3.56, 3.62] | 42 172 330 |  | 0.82 |
| par_term_var 64 1e-04 smooth | spancut amg w0 t0 | S | 5 | 0 | 1.84 [1.81, 1.85] | 5.71 [5.59, 5.73] | 9.78 [9.53, 9.80] | 42 114 176 |  | 0.82 |
| par_term_var 64 1e-04 smooth | spancut lu nested | S | 5 | 0 | 0.38 [0.38, 0.38] | 1.33 [1.31, 1.34] | 2.99 [2.95, 3.01] | 12 76 138 |  | 0.82 |
| par_term_var 64 1e-04 smooth | prox-schur-pcg dilu4 g0.3 | N | 5 | 0 | 0.78 [0.78, 0.78] | 1.90 [1.88, 1.90] | 3.57 [3.54, 3.57] | 0 0 0 | 9.5e-07 | 0.39 |
| par_term_var 64 1e-04 smooth | prox-schur-pcg chol1 g0.3 | N | 5 | 0 | 1.76 [1.70, 1.76] | 2.09 [2.01, 2.09] | 3.93 [3.77, 3.95] | 0 0 0 | 7.1e-07 | 0.39 |
| par_term_var 64 1e-04 smooth | prox-schur-pcg chol1 g0.1 | N | 5 | 0 | 1.79 [1.74, 1.81] | 2.98 [2.87, 3.00] | 4.01 [3.84, 4.03] | 0 0 0 | 9.9e-07 | 0.39 |
| par_term_var 64 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.91 [0.89, 0.92] | 2.47 [2.42, 2.48] | 3.41 [3.35, 3.42] | 38 304 465 | 2.3e-08 | 0.39 |
| par_term_var 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 2.21 [2.17, 2.23] | 4.60 [4.52, 4.64] | 10.6 [10.5, 10.8] | 32 77 138 | 1.0e-07 | 0.50 |
| par_term_var 64 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 2.72 [2.68, 2.77] | 5.25 [5.17, 5.36] | 11.2 [11.0, 11.5] | 40 83 148 | 5.4e-08 | 0.50 |
| par_term_var 64 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.73 [0.72, 0.74] | 1.27 [1.26, 1.27] | 2.70 [2.67, 2.72] | 32 77 148 | 8.1e-08 | 0.50 |
| par_term_var 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 1.92 [1.89, 1.95] | 3.25 [3.19, 3.29] | 7.86 [7.77, 8.02] | 30 71 130 | 1.3e-07 | 0.50 |
| par_term_var 64 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.23 [0.23, 0.23] | 1.04 [1.02, 1.05] | 2.18 [2.12, 2.19] | 16 78 140 |  | 0.50 |
| par_term_var 64 1e-04 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.23 [0.22, 0.23] | 0.94 [0.93, 0.95] | 2.07 [2.01, 2.09] | 12 52 92 |  | 0.50 |
| par_term_var 64 1e-04 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.77 [0.76, 0.77] | 4.32 [4.30, 4.32] | 8.80 [8.77, 8.81] | 36 118 172 |  | 1.08 |
| par_term_var 64 1e-04 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.77 [0.77, 0.78] | 3.20 [3.19, 3.24] | 5.85 [5.84, 5.93] | 36 136 246 |  | 1.08 |
| par_term_var 64 1e-04 smooth | spancut lu nested prox | S | 5 | 0 | 0.58 [0.57, 0.58] | 2.32 [2.32, 2.32] | 5.95 [5.95, 5.96] | 10 74 136 |  | 1.08 |
| par_bdry 64 1e-03 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.44 [0.44, 0.45] | 0.81 [0.81, 0.82] | 1.10 [1.08, 1.11] | 40 66 84 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.46 [0.45, 0.46] | 0.88 [0.87, 0.88] | 1.23 [1.21, 1.23] | 40 72 100 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut lu w10 t0 | S | 5 | 0 | 0.55 [0.54, 0.55] | 1.21 [1.20, 1.22] | 1.82 [1.80, 1.82] | 52 116 174 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut amg w0 t0 | S | 5 | 0 | 2.35 [2.32, 2.36] | 4.06 [3.97, 4.07] | 5.28 [5.16, 5.29] | 40 66 84 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut lu nested | S | 5 | 0 | 0.18 [0.18, 0.18] | 0.42 [0.42, 0.42] | 0.69 [0.69, 0.70] | 10 32 54 |  | 0.58 |
| par_bdry 64 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 1.64 [1.63, 1.65] | 1.64 [1.63, 1.65] | 3.28 [3.26, 3.29] | 0 0 0 | 1.9e-07 | 0.31 |
| par_bdry 64 1e-03 smooth | schur-pcg dilu4 eta0.3 | N | 5 | 0 | 1.59 [1.58, 1.60] | 1.59 [1.58, 1.60] | 3.35 [3.33, 3.39] | 0 0 0 | 5.3e-09 | 0.31 |
| par_bdry 64 1e-03 smooth | schur-pcg chol1 eta0.3 | N | 5 | 0 | 0.56 [0.55, 0.57] | 0.56 [0.55, 0.57] | 0.94 [0.93, 0.95] | 0 0 0 | 5.7e-07 | 0.31 |
| par_bdry 64 1e-03 smooth | schur-pcg chol1 eta0.1 | N | 5 | 0 | 0.59 [0.59, 0.60] | 0.59 [0.59, 0.60] | 0.99 [0.99, 1.01] | 0 0 0 | 2.7e-07 | 0.31 |
| par_bdry 64 1e-03 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 1.28 [1.27, 1.28] | 1.78 [1.76, 1.79] | 2.08 [2.06, 2.09] | 0 0 0 | 2.7e-07 | 0.31 |
| par_bdry 64 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 0.81 [0.81, 0.82] | 1.16 [1.16, 1.17] | 1.56 [1.55, 1.57] | 56 99 148 | 2.7e-07 | 0.31 |
| par_bdry 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 0.55 [0.55, 0.56] | 1.00 [0.99, 1.01] | 1.73 [1.71, 1.74] | 13 22 41 | 9.2e-09 | 0.33 |
| par_bdry 64 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | 0.62 [0.61, 0.62] | 1.30 [1.30, 1.32] | 1.30 [1.30, 1.32] | 15 32 32 | 1.6e-07 | 0.33 |
| par_bdry 64 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 0.29 [0.29, 0.29] | 0.62 [0.62, 0.63] | 0.92 [0.91, 0.93] | 11 30 47 | 4.8e-08 | 0.33 |
| par_bdry 64 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | 0.56 [0.56, 0.57] | 1.14 [1.13, 1.16] | 1.14 [1.13, 1.16] | 13 26 26 | 6.9e-07 | 0.33 |
| par_bdry 64 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.16 [0.15, 0.16] | 0.39 [0.39, 0.40] | 0.61 [0.60, 0.61] | 8 22 32 |  | 0.33 |
| par_bdry 64 1e-03 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.16 [0.15, 0.16] | 0.35 [0.34, 0.35] | 0.56 [0.54, 0.56] | 8 18 28 |  | 0.33 |
| par_bdry 64 1e-03 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.24 [0.24, 0.24] | 0.48 [0.48, 0.48] | 0.76 [0.75, 0.76] | 22 42 62 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.24 [0.24, 0.24] | 0.50 [0.50, 0.50] | 0.83 [0.83, 0.84] | 22 42 66 |  | 0.58 |
| par_bdry 64 1e-03 smooth | spancut lu nested prox | S | 5 | 0 | 0.19 [0.19, 0.19] | 0.41 [0.41, 0.41] | 0.72 [0.72, 0.72] | 10 30 54 |  | 0.58 |
| par_bdry 64 1e-04 smooth | spancut lu w0 t0 | S | 5 | 0 | 0.84 [0.83, 0.85] | 2.09 [2.03, 2.09] | 2.76 [2.66, 2.76] | 66 132 162 |  | 0.94 |
| par_bdry 64 1e-04 smooth | spancut lu w10 t10 | S | 5 | 0 | 0.86 [0.83, 0.86] | 2.28 [2.21, 2.29] | 3.55 [3.44, 3.56] | 68 180 280 |  | 0.94 |
| par_bdry 64 1e-04 smooth | spancut lu w10 t0 | S | 5 | 0 | 1.12 [1.09, 1.12] | 3.45 [3.38, 3.46] | -- [--, --] | 104 328 - |  | 0.94 |
| par_bdry 64 1e-04 smooth | spancut amg w0 t0 | S | 5 | 0 | 4.34 [4.24, 4.35] | 9.48 [9.22, 9.49] | 11.8 [11.5, 11.9] | 66 132 162 |  | 0.94 |
| par_bdry 64 1e-04 smooth | spancut lu nested | S | 5 | 0 | 0.41 [0.41, 0.42] | 1.05 [1.02, 1.05] | 1.72 [1.66, 1.72] | 20 68 108 |  | 0.94 |
| par_bdry 64 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 2.96 [2.93, 3.02] | 3.77 [3.75, 3.84] | 5.13 [5.11, 5.21] | 0 0 0 | 9.7e-07 | 0.36 |
| par_bdry 64 1e-04 smooth | schur-pcg dilu4 eta0.3 | N | 5 | 0 | 3.04 [3.04, 3.06] | 4.78 [4.77, 4.79] | 6.12 [6.12, 6.13] | 0 0 0 | 2.9e-07 | 0.36 |
| par_bdry 64 1e-04 smooth | schur-pcg chol1 eta0.3 | N | 5 | 0 | 2.36 [2.35, 2.39] | 2.36 [2.35, 2.39] | 2.64 [2.62, 2.67] | 0 0 0 | 1.4e-07 | 0.36 |
| par_bdry 64 1e-04 smooth | schur-pcg chol1 eta0.1 | N | 5 | 0 | 2.62 [2.58, 2.65] | 2.62 [2.58, 2.65] | 2.93 [2.90, 2.97] | 0 0 0 | 2.0e-07 | 0.36 |
| par_bdry 64 1e-04 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | 3.41 [3.33, 3.43] | 3.71 [3.62, 3.73] | 4.15 [4.06, 4.18] | 0 0 0 | 1.7e-07 | 0.36 |
| par_bdry 64 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | 4.95 [4.93, 5.00] | 8.37 [8.35, 8.45] | 9.63 [9.60, 9.73] | 523 948 1105 | 2.9e-09 | 0.36 |
| par_bdry 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | 21.2 [21.1, 21.8] | -- [--, --] | -- [--, --] | 131 - - | 9.3e-03 | 0.46 |
| par_bdry 64 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.6e-01 | 0.46 |
| par_bdry 64 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | 6.42 [6.35, 6.53] | 8.34 [8.24, 8.46] | 9.95 [9.82, 10.1] | 241 329 400 | 4.3e-08 | 0.46 |
| par_bdry 64 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.4e-02 | 0.46 |
| par_bdry 64 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 0.66 [0.65, 0.67] | 2.11 [2.07, 2.14] | 3.62 [3.52, 3.67] | 20 62 100 |  | 0.46 |
| par_bdry 64 1e-04 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 0.70 [0.70, 0.71] | 1.79 [1.76, 1.81] | 2.93 [2.86, 2.97] | 14 52 84 |  | 0.46 |
| par_bdry 64 1e-04 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.33 [0.33, 0.34] | 0.71 [0.70, 0.71] | 1.50 [1.49, 1.50] | 30 58 102 |  | 0.93 |
| par_bdry 64 1e-04 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.35 [0.35, 0.36] | 0.78 [0.77, 0.78] | 1.72 [1.70, 1.72] | 30 62 132 |  | 0.93 |
| par_bdry 64 1e-04 smooth | spancut lu nested prox | S | 5 | 0 | 0.36 [0.36, 0.36] | 1.01 [1.01, 1.02] | 1.79 [1.79, 1.81] | 18 66 110 |  | 0.93 |
| par_bdry 64 1e-05 smooth | spancut lu w0 t0 | S | 5 | 0 | 1.17 [1.14, 1.18] | 5.13 [4.93, 5.16] | 7.38 [7.10, 7.42] | 84 242 300 |  | 1.64 |
| par_bdry 64 1e-05 smooth | spancut lu w10 t10 | S | 5 | 0 | 1.21 [1.19, 1.22] | -- [--, --] | -- [--, --] | 94 - - |  | 1.64 |
| par_bdry 64 1e-05 smooth | spancut lu w10 t0 | S | 5 | 0 | 1.60 [1.56, 1.60] | -- [--, --] | -- [--, --] | 148 - - |  | 1.64 |
| par_bdry 64 1e-05 smooth | spancut amg w0 t0 | S | 5 | 0 | 5.71 [5.68, 5.72] | 19.6 [19.4, 19.6] | 25.5 [25.3, 25.5] | 84 242 300 |  | 1.64 |
| par_bdry 64 1e-05 smooth | spancut lu nested | S | 5 | 0 | 1.10 [1.08, 1.11] | 3.19 [3.10, 3.20] | 5.37 [5.20, 5.37] | 42 154 234 |  | 1.64 |
| par_bdry 64 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 5 | 0 | 5.66 [5.66, 5.69] | 9.12 [9.10, 9.16] | 9.12 [9.10, 9.16] | 0 0 0 | 5.5e-07 | 0.52 |
| par_bdry 64 1e-05 smooth | schur-pcg dilu4 eta0.3 | N | 5 | 0 | 10.5 [10.5, 10.5] | 13.0 [13.0, 13.1] | -- [--, --] | 0 0 - | 3.0e-05 | 0.52 |
| par_bdry 64 1e-05 smooth | schur-pcg chol1 eta0.3 | N | 5 | 0 | 10.6 [10.4, 10.6] | -- [--, --] | -- [--, --] | 0 - - | 2.4e-03 | 0.52 |
| par_bdry 64 1e-05 smooth | schur-pcg chol1 eta0.1 | N | 5 | 0 | 7.95 [7.83, 7.99] | 8.40 [8.29, 8.44] | 8.40 [8.29, 8.44] | 0 0 0 | 6.1e-07 | 0.52 |
| par_bdry 64 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.6e-02 | 0.52 |
| par_bdry 64 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.6e-02 | 0.52 |
| par_bdry 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.6e+00 | 1.05 |
| par_bdry 64 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 3.2e+00 | 1.05 |
| par_bdry 64 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 5.2e-01 | 1.05 |
| par_bdry 64 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 5 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.7e+00 | 1.05 |
| par_bdry 64 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 5 | 0 | 1.77 [1.75, 1.80] | 8.26 [8.08, 8.36] | 14.6 [14.3, 14.7] | 38 180 298 |  | 1.05 |
| par_bdry 64 1e-05 smooth | spancut twolevel ml.5 nested | R | 5 | 0 | 1.81 [1.80, 1.84] | 14.3 [14.0, 14.4] | 29.7 [29.3, 30.0] | 26 196 374 |  | 1.05 |
| par_bdry 64 1e-05 smooth | spancut lu w0 t0 prox | S | 5 | 0 | 0.39 [0.39, 0.39] | 1.15 [1.14, 1.15] | 2.89 [2.86, 2.89] | 34 82 154 |  | 1.62 |
| par_bdry 64 1e-05 smooth | spancut lu w5 t10 prox | S | 5 | 0 | 0.41 [0.41, 0.42] | 1.31 [1.31, 1.32] | 3.42 [3.41, 3.42] | 34 100 250 |  | 1.62 |
| par_bdry 64 1e-05 smooth | spancut lu nested prox | S | 5 | 0 | 0.62 [0.62, 0.63] | 1.99 [1.98, 2.00] | 3.99 [3.97, 4.01] | 26 110 188 |  | 1.62 |
| par_cyl 32 1e-03 rough | spancut lu w0 t0 | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.08 [0.08, 0.08] | 20 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu w10 t10 | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.08 [0.08, 0.08] | 20 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu w10 t0 | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.09 [0.09, 0.09] | 20 36 52 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut amg w0 t0 | S | 3 | 0 | 0.11 [0.11, 0.11] | 0.17 [0.17, 0.17] | 0.23 [0.23, 0.23] | 20 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu nested | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.10 [0.10, 0.10] | 18 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0 0 0 | 4.4e-08 | 0.23 |
| par_cyl 32 1e-03 rough | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.10 [0.10, 0.11] | 0.12 [0.12, 0.12] | 0.12 [0.12, 0.12] | 0 0 0 | 8.5e-07 | 0.23 |
| par_cyl 32 1e-03 rough | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0 0 0 | 1.2e-08 | 0.23 |
| par_cyl 32 1e-03 rough | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 0.12 [0.12, 0.13] | 94 128 147 | 5.3e-07 | 0.23 |
| par_cyl 32 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.08 [0.08, 0.09] | 0.11 [0.11, 0.11] | 0.13 [0.13, 0.13] | 46 78 97 | 5.5e-08 | 0.23 |
| par_cyl 32 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.06 [0.06, 0.07] | 0.12 [0.11, 0.12] | 0.15 [0.15, 0.15] | 15 31 42 | 4.8e-08 | 0.23 |
| par_cyl 32 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 0.16 [0.16, 0.16] | 19 28 41 | 6.6e-07 | 0.23 |
| par_cyl 32 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 0.11 [0.11, 0.11] | 17 26 45 | 9.6e-07 | 0.23 |
| par_cyl 32 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.07 [0.07, 0.07] | 0.10 [0.10, 0.10] | 0.16 [0.16, 0.16] | 15 22 42 | 6.3e-08 | 0.23 |
| par_cyl 32 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.08 [0.08, 0.08] | 12 24 32 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 0.03 [0.03, 0.03] | 0.06 [0.05, 0.06] | 0.07 [0.07, 0.07] | 10 18 24 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu w0 t0 prox | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.07 [0.07, 0.07] | 0.09 [0.09, 0.09] | 18 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu w5 t10 prox | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.07 [0.07, 0.07] | 0.10 [0.10, 0.10] | 18 30 40 |  | 0.23 |
| par_cyl 32 1e-03 rough | spancut lu nested prox | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.09 [0.08, 0.09] | 0.11 [0.11, 0.11] | 16 28 38 |  | 0.23 |
| par_cyl 32 1e-05 rough | spancut lu w0 t0 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.14 [0.14, 0.14] | 0.24 [0.24, 0.24] | 24 64 106 |  | 0.30 |
| par_cyl 32 1e-05 rough | spancut lu w10 t10 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.14 [0.14, 0.14] | 0.24 [0.24, 0.24] | 24 66 124 |  | 0.30 |
| par_cyl 32 1e-05 rough | spancut lu w10 t0 | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.14 [0.14, 0.14] | 0.27 [0.26, 0.27] | 24 86 180 |  | 0.30 |
| par_cyl 32 1e-05 rough | spancut amg w0 t0 | S | 3 | 0 | 0.14 [0.14, 0.15] | 0.38 [0.38, 0.38] | 0.63 [0.63, 0.63] | 24 64 104 |  | 0.30 |
| par_cyl 32 1e-05 rough | spancut lu nested | S | 3 | 0 | 0.17 [0.17, 0.17] | 0.26 [0.26, 0.26] | 0.34 [0.34, 0.35] | 22 64 102 |  | 0.30 |
| par_cyl 32 1e-05 rough | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.07 [0.07, 0.07] | 0.15 [0.15, 0.15] | 0.19 [0.18, 0.19] | 0 0 0 | 5.9e-07 | 0.25 |
| par_cyl 32 1e-05 rough | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.19 [0.19, 0.19] | 0.21 [0.21, 0.21] | 0.23 [0.23, 0.23] | 0 0 0 | 4.6e-09 | 0.25 |
| par_cyl 32 1e-05 rough | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.12 [0.12, 0.12] | 0.21 [0.21, 0.21] | 0.29 [0.29, 0.29] | 0 0 0 | 2.6e-07 | 0.25 |
| par_cyl 32 1e-05 rough | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 0.72 [0.72, 0.72] | 1.39 [1.38, 1.39] | 1.50 [1.49, 1.50] | 0 0 0 | 8.2e-07 | 0.25 |
| par_cyl 32 1e-05 rough | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.31 [0.31, 0.31] | 0.71 [0.71, 0.72] | 0.91 [0.91, 0.92] | 372 862 1113 | 3.3e-07 | 0.25 |
| par_cyl 32 1e-05 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.42 [0.42, 0.42] | -- [--, --] | -- [--, --] | 446 - - | 6.0e-04 | 0.25 |
| par_cyl 32 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 2.31 [2.31, 2.32] | -- [--, --] | -- [--, --] | 211 - - | 2.3e-04 | 0.27 |
| par_cyl 32 1e-05 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 5.39 [5.38, 5.41] | -- [--, --] | -- [--, --] | 429 - - | 1.8e-04 | 0.27 |
| par_cyl 32 1e-05 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.88 [0.87, 0.88] | -- [--, --] | -- [--, --] | 281 - - | 8.7e-04 | 0.27 |
| par_cyl 32 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 3.08 [3.07, 3.11] | -- [--, --] | -- [--, --] | 290 - - | 2.5e-04 | 0.27 |
| par_cyl 32 1e-05 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.12 [0.12, 0.12] | 0.28 [0.28, 0.28] | 0.55 [0.55, 0.55] | 22 58 98 |  | 0.27 |
| par_cyl 32 1e-05 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 0.14 [0.14, 0.14] | 0.34 [0.33, 0.34] | 0.62 [0.62, 0.62] | 18 48 86 |  | 0.27 |
| par_cyl 32 1e-05 rough | spancut lu w0 t0 prox | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.12 [0.12, 0.12] | 0.19 [0.19, 0.19] | 20 46 72 |  | 0.28 |
| par_cyl 32 1e-05 rough | spancut lu w5 t10 prox | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.11 [0.11, 0.12] | 0.18 [0.18, 0.18] | 20 46 76 |  | 0.28 |
| par_cyl 32 1e-05 rough | spancut lu nested prox | S | 3 | 0 | 0.13 [0.13, 0.13] | 0.19 [0.19, 0.19] | 0.25 [0.25, 0.25] | 20 46 70 |  | 0.28 |
| par_cyl 32 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 10 16 22 |  | 0.22 |
| par_cyl 32 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 10 16 22 |  | 0.22 |
| par_cyl 32 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 10 16 22 |  | 0.22 |
| par_cyl 32 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.09 [0.08, 0.09] | 0.13 [0.13, 0.13] | 10 16 26 |  | 0.22 |
| par_cyl 32 1e-03 smooth | spancut lu nested | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 6 16 28 |  | 0.22 |
| par_cyl 32 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.01 [0.01, 0.01] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0 0 0 | 1.2e-07 | 0.23 |
| par_cyl 32 1e-03 smooth | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.09 [0.09, 0.09] | 0.10 [0.10, 0.10] | 0.10 [0.10, 0.10] | 0 0 0 | 3.0e-07 | 0.23 |
| par_cyl 32 1e-03 smooth | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0 0 0 | 2.4e-07 | 0.23 |
| par_cyl 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 40 57 78 | 1.6e-08 | 0.23 |
| par_cyl 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.05 [0.05, 0.05] | 0.06 [0.06, 0.06] | 0.08 [0.08, 0.08] | 26 41 68 | 8.3e-10 | 0.23 |
| par_cyl 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 11 18 25 | 1.2e-07 | 0.23 |
| par_cyl 32 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.09] | 0.10 [0.10, 0.10] | 15 29 36 | 2.9e-08 | 0.23 |
| par_cyl 32 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.04 [0.04, 0.04] | 0.07 [0.06, 0.07] | 0.09 [0.08, 0.09] | 17 31 42 | 1.4e-08 | 0.23 |
| par_cyl 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.04 [0.04, 0.04] | 0.07 [0.06, 0.07] | 0.07 [0.06, 0.07] | 11 20 20 | 6.6e-07 | 0.23 |
| par_cyl 32 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.05 [0.04, 0.05] | 8 16 20 |  | 0.23 |
| par_cyl 32 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 10 14 18 |  | 0.23 |
| par_cyl 32 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 10 16 20 |  | 0.23 |
| par_cyl 32 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 10 16 20 |  | 0.23 |
| par_cyl 32 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 6 14 22 |  | 0.23 |
| par_cyl 32 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.03 [0.02, 0.03] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 10 28 54 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 10 28 54 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 10 28 66 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.05 [0.05, 0.06] | 0.19 [0.19, 0.19] | 0.33 [0.33, 0.33] | 10 36 62 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut lu nested | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.09 [0.09, 0.09] | 0.14 [0.14, 0.14] | 8 36 62 |  | 0.24 |
| par_cyl 32 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 0 0 0 | 3.1e-08 | 0.23 |
| par_cyl 32 1e-04 smooth | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.10 [0.10, 0.10] | 0.11 [0.11, 0.11] | 0.12 [0.12, 0.12] | 0 0 0 | 2.5e-07 | 0.23 |
| par_cyl 32 1e-04 smooth | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.03 [0.03, 0.03] | 0.07 [0.07, 0.07] | 0.07 [0.07, 0.07] | 0 0 0 | 3.6e-08 | 0.23 |
| par_cyl 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.10 [0.10, 0.10] | 0.15 [0.15, 0.15] | 0.21 [0.21, 0.21] | 115 173 247 | 2.8e-08 | 0.23 |
| par_cyl 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.17 [0.17, 0.18] | 0.25 [0.25, 0.26] | 0.31 [0.30, 0.31] | 145 240 308 | 3.5e-07 | 0.23 |
| par_cyl 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.43 [0.43, 0.44] | 0.89 [0.89, 0.90] | 1.16 [1.16, 1.16] | 60 126 158 | 1.2e-08 | 0.24 |
| par_cyl 32 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.89 [0.89, 0.90] | 1.28 [1.28, 1.28] | 1.63 [1.63, 1.63] | 113 164 208 | 2.3e-08 | 0.24 |
| par_cyl 32 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.20 [0.20, 0.20] | 0.35 [0.35, 0.35] | 0.41 [0.41, 0.41] | 76 127 152 | 1.1e-07 | 0.24 |
| par_cyl 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.37 [0.37, 0.37] | 0.73 [0.73, 0.73] | 1.01 [1.01, 1.01] | 52 96 132 | 5.9e-09 | 0.24 |
| par_cyl 32 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.03 [0.03, 0.03] | 0.08 [0.08, 0.08] | 0.14 [0.14, 0.14] | 10 32 58 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.03 [0.03, 0.03] | 0.09 [0.09, 0.09] | 0.17 [0.17, 0.17] | 10 22 44 |  | 0.24 |
| par_cyl 32 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.08 [0.08, 0.08] | 10 20 42 |  | 0.23 |
| par_cyl 32 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.09 [0.08, 0.09] | 10 20 42 |  | 0.23 |
| par_cyl 32 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.08 [0.08, 0.08] | 0.13 [0.13, 0.13] | 8 32 54 |  | 0.23 |
| par_cyl 32 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.12 [0.12, 0.12] | 0.23 [0.23, 0.23] | 12 56 106 |  | 0.29 |
| par_cyl 32 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.11 [0.11, 0.11] | 0.25 [0.25, 0.25] | 12 56 136 |  | 0.29 |
| par_cyl 32 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.11 [0.11, 0.11] | 0.28 [0.28, 0.28] | 12 66 196 |  | 0.29 |
| par_cyl 32 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.33 [0.33, 0.33] | 0.61 [0.61, 0.61] | 12 60 106 |  | 0.29 |
| par_cyl 32 1e-05 smooth | spancut lu nested | S | 3 | 0 | 0.10 [0.10, 0.10] | 0.20 [0.19, 0.20] | 0.31 [0.31, 0.31] | 8 58 108 |  | 0.29 |
| par_cyl 32 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.07 [0.07, 0.07] | 0.15 [0.15, 0.15] | 0.16 [0.16, 0.16] | 0 0 0 | 5.8e-07 | 0.24 |
| par_cyl 32 1e-05 smooth | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.15 [0.15, 0.15] | 0.16 [0.15, 0.16] | 0.16 [0.16, 0.16] | 0 0 0 | 8.1e-07 | 0.24 |
| par_cyl 32 1e-05 smooth | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.18 [0.18, 0.18] | 0.19 [0.19, 0.19] | 0 0 0 | 2.2e-07 | 0.24 |
| par_cyl 32 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 0.39 [0.39, 0.39] | 0.87 [0.87, 0.88] | 0.91 [0.91, 0.91] | 0 0 0 | 6.4e-07 | 0.24 |
| par_cyl 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.16 [0.16, 0.16] | 0.72 [0.72, 0.72] | 0.84 [0.84, 0.84] | 190 873 1021 | 1.9e-07 | 0.24 |
| par_cyl 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.34 [0.33, 0.34] | 0.76 [0.75, 0.76] | -- [--, --] | 361 879 - | 3.2e-06 | 0.24 |
| par_cyl 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 3.88 [3.87, 3.98] | 7.45 [7.44, 7.66] | -- [--, --] | 311 565 - | 2.1e-05 | 0.27 |
| par_cyl 32 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 4.09 [4.09, 4.20] | 13.0 [12.9, 13.3] | 15.1 [15.1, 15.5] | 341 977 1142 | 1.7e-07 | 0.27 |
| par_cyl 32 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 1.17 [1.17, 1.20] | 2.42 [2.42, 2.47] | -- [--, --] | 350 885 - | 4.0e-05 | 0.27 |
| par_cyl 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 3.90 [3.85, 3.95] | 7.36 [7.27, 7.46] | 9.12 [9.01, 9.24] | 305 559 692 | 8.6e-07 | 0.27 |
| par_cyl 32 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.04 [0.04, 0.05] | 0.23 [0.23, 0.24] | 0.53 [0.52, 0.54] | 14 56 106 |  | 0.27 |
| par_cyl 32 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.06 [0.06, 0.06] | 0.30 [0.30, 0.30] | 0.72 [0.72, 0.73] | 14 50 106 |  | 0.27 |
| par_cyl 32 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.03 [0.03, 0.04] | 0.07 [0.07, 0.07] | 0.18 [0.18, 0.18] | 10 28 72 |  | 0.28 |
| par_cyl 32 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.07 [0.07, 0.07] | 0.17 [0.17, 0.18] | 10 28 78 |  | 0.28 |
| par_cyl 32 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 0.06 [0.06, 0.07] | 0.14 [0.14, 0.15] | 0.24 [0.23, 0.24] | 8 44 80 |  | 0.28 |
| par_cyl 32 1e-06 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.21 [0.21, 0.21] | 0.52 [0.52, 0.53] | 12 72 182 |  | 0.40 |
| par_cyl 32 1e-06 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.17 [0.17, 0.17] | 0.59 [0.58, 0.59] | 12 72 312 |  | 0.40 |
| par_cyl 32 1e-06 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.05 [0.04, 0.05] | 0.17 [0.17, 0.17] | -- [--, --] | 12 92 - |  | 0.40 |
| par_cyl 32 1e-06 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.46 [0.46, 0.46] | 1.17 [1.17, 1.17] | 10 74 178 |  | 0.40 |
| par_cyl 32 1e-06 smooth | spancut lu nested | S | 3 | 0 | 0.33 [0.33, 0.33] | 0.48 [0.48, 0.48] | 0.80 [0.80, 0.81] | 8 70 184 |  | 0.40 |
| par_cyl 32 1e-06 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.26 [0.26, 0.26] | -- [--, --] | -- [--, --] | 0 - - | 1.1e-02 | 0.24 |
| par_cyl 32 1e-06 smooth | schur-pcg dilu1 eta0.3 path | N | 3 | 0 | 0.25 [0.25, 0.25] | 0.26 [0.26, 0.26] | 0.27 [0.27, 0.27] | 0 0 0 | 7.5e-08 | 0.24 |
| par_cyl 32 1e-06 smooth | schur-pcg dilu1 eta0.1 | N | 3 | 0 | 0.25 [0.25, 0.25] | -- [--, --] | -- [--, --] | 0 - - | 1.4e-02 | 0.24 |
| par_cyl 32 1e-06 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.07 [0.07, 0.07] | -- [--, --] | -- [--, --] | 71 - - | 1.9e-02 | 0.24 |
| par_cyl 32 1e-06 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.8e-02 | 0.24 |
| par_cyl 32 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 6.01 [6.00, 6.06] | -- [--, --] | -- [--, --] | 473 - - | 8.8e-03 | 0.32 |
| par_cyl 32 1e-06 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 9.31 [9.31, 9.36] | -- [--, --] | -- [--, --] | 678 - - | 4.7e-02 | 0.32 |
| par_cyl 32 1e-06 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 2.63 [2.63, 2.64] | -- [--, --] | -- [--, --] | 749 - - | 2.1e-02 | 0.32 |
| par_cyl 32 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.87 [0.87, 0.87] | -- [--, --] | -- [--, --] | 101 - - | 2.1e-02 | 0.32 |
| par_cyl 32 1e-06 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.07 [0.07, 0.07] | 0.38 [0.38, 0.38] | 1.26 [1.25, 1.26] | 14 68 192 |  | 0.32 |
| par_cyl 32 1e-06 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.08 [0.08, 0.08] | 0.43 [0.43, 0.44] | 2.08 [2.07, 2.10] | 14 60 206 |  | 0.32 |
| par_cyl 32 1e-06 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.07 [0.06, 0.07] | 0.15 [0.15, 0.15] | 0.34 [0.33, 0.34] | 10 38 102 |  | 0.33 |
| par_cyl 32 1e-06 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.12 [0.12, 0.12] | 0.35 [0.35, 0.35] | 10 40 144 |  | 0.33 |
| par_cyl 32 1e-06 smooth | spancut lu nested prox | S | 3 | 0 | 0.15 [0.15, 0.15] | 0.26 [0.26, 0.27] | 0.42 [0.42, 0.43] | 8 48 102 |  | 0.33 |
| par_partial 32 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 10 16 20 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 10 16 20 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 10 16 20 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.09 [0.09, 0.09] | 0.11 [0.11, 0.11] | 10 16 20 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut lu nested | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 4 12 18 |  | 0.21 |
| par_partial 32 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 0.07 [0.06, 0.07] | 0.09 [0.09, 0.09] | 0.12 [0.12, 0.12] | 0 0 0 | 6.2e-07 | 0.23 |
| par_partial 32 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.15 [0.15, 0.15] | 0.21 [0.21, 0.21] | 0 0 0 | 3.2e-07 | 0.23 |
| par_partial 32 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 0.10 [0.10, 0.10] | 0.14 [0.14, 0.14] | 0.17 [0.17, 0.17] | 0 0 0 | 7.7e-08 | 0.23 |
| par_partial 32 1e-03 smooth | minres dilu2 gam.1 eta.01 | N | 3 | 0 | 0.20 [0.20, 0.20] | 0.36 [0.36, 0.36] | 0.41 [0.41, 0.41] | 0 0 0 | 1.2e-09 | 0.23 |
| par_partial 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 18 49 64 | 1.4e-09 | 0.23 |
| par_partial 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 4 26 54 | 1.2e-09 | 0.23 |
| par_partial 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.02 [0.02, 0.03] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 11 18 27 | 9.0e-08 | 0.22 |
| par_partial 32 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.03 [0.03, 0.03] | 0.07 [0.06, 0.07] | 0.07 [0.06, 0.07] | 13 29 29 | 3.7e-07 | 0.22 |
| par_partial 32 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.02 [0.02, 0.02] | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 11 27 42 | 1.2e-09 | 0.22 |
| par_partial 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.02 [0.02, 0.02] | 0.05 [0.04, 0.05] | 0.07 [0.07, 0.07] | 4 18 29 | 1.4e-09 | 0.22 |
| par_partial 32 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 8 14 20 |  | 0.22 |
| par_partial 32 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 8 12 18 |  | 0.22 |
| par_partial 32 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.02, 0.03] | 0.03 [0.03, 0.03] | 10 14 18 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.02, 0.03] | 0.03 [0.03, 0.03] | 10 14 18 |  | 0.21 |
| par_partial 32 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 4 12 18 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0.09 [0.09, 0.09] | 10 18 50 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.03] | 0.04 [0.04, 0.04] | 0.08 [0.08, 0.08] | 10 20 50 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.10 [0.10, 0.10] | 10 20 68 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.07 [0.07, 0.07] | 0.12 [0.12, 0.12] | 0.33 [0.33, 0.33] | 10 18 56 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu nested | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.12 [0.12, 0.12] | 6 22 52 |  | 0.21 |
| par_partial 32 1e-05 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 0.17 [0.17, 0.17] | -- [--, --] | -- [--, --] | 0 - - | 2.0e-03 | 0.24 |
| par_partial 32 1e-05 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 0.29 [0.29, 0.29] | -- [--, --] | -- [--, --] | 0 - - | 1.2e-03 | 0.24 |
| par_partial 32 1e-05 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 0.31 [0.31, 0.31] | -- [--, --] | -- [--, --] | 0 - - | 4.1e-03 | 0.24 |
| par_partial 32 1e-05 smooth | minres dilu2 gam.1 eta.01 | N | 3 | 0 | 1.65 [1.65, 1.65] | -- [--, --] | -- [--, --] | 0 - - | 3.0e-03 | 0.24 |
| par_partial 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.20 [0.20, 0.20] | 0.30 [0.30, 0.30] | 49 244 378 | 1.2e-07 | 0.24 |
| par_partial 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.05 [0.05, 0.05] | 0.22 [0.22, 0.22] | 0.32 [0.32, 0.32] | 22 234 360 | 6.2e-07 | 0.24 |
| par_partial 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.15 [0.15, 0.15] | 2.41 [2.40, 2.43] | -- [--, --] | 44 394 - | 2.9e-06 | 0.23 |
| par_partial 32 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.08 [0.08, 0.08] | 5.52 [5.51, 5.55] | -- [--, --] | 29 741 - | 2.5e-06 | 0.23 |
| par_partial 32 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.06 [0.06, 0.06] | 1.03 [1.02, 1.04] | 1.85 [1.85, 1.86] | 27 400 640 | 1.1e-07 | 0.23 |
| par_partial 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.04 [0.04, 0.04] | 3.05 [3.04, 3.07] | 6.19 [6.16, 6.22] | 4 404 675 | 7.9e-07 | 0.23 |
| par_partial 32 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.03 [0.03, 0.03] | 0.06 [0.06, 0.06] | 0.19 [0.19, 0.19] | 8 20 52 |  | 0.23 |
| par_partial 32 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.03 [0.03, 0.03] | 0.07 [0.07, 0.08] | 0.28 [0.28, 0.29] | 8 20 52 |  | 0.23 |
| par_partial 32 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 10 20 38 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 0.07 [0.07, 0.07] | 10 18 36 |  | 0.21 |
| par_partial 32 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 6 20 42 |  | 0.21 |
| par_term_var 32 1e-03 rough | spancut lu w0 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut amg w0 t0 | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut lu nested | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.03 [0.03, 0.03] | 6 10 16 |  | 0.20 |
| par_term_var 32 1e-03 rough | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 0.09 [0.09, 0.09] | 0.11 [0.11, 0.11] | 0.19 [0.19, 0.19] | 0 0 0 | 1.1e-08 | 0.23 |
| par_term_var 32 1e-03 rough | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 0.19 [0.19, 0.19] | 0.26 [0.26, 0.26] | 0.36 [0.36, 0.36] | 0 0 0 | 5.8e-07 | 0.23 |
| par_term_var 32 1e-03 rough | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 0.24 [0.23, 0.24] | 0.31 [0.31, 0.31] | 0.41 [0.41, 0.41] | 0 0 0 | 1.9e-07 | 0.23 |
| par_term_var 32 1e-03 rough | minres dilu2 gam.1 eta.01 | N | 3 | 0 | 0.83 [0.83, 0.83] | 1.25 [1.24, 1.25] | 1.37 [1.36, 1.37] | 0 0 0 | 8.1e-08 | 0.23 |
| par_term_var 32 1e-03 rough | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 53 64 100 | 8.1e-07 | 0.23 |
| par_term_var 32 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 13 22 45 | 4.0e-07 | 0.23 |
| par_term_var 32 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.02 [0.02, 0.02] | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 4 18 32 | 7.7e-07 | 0.22 |
| par_term_var 32 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.02 [0.02, 0.02] | 0.05 [0.05, 0.05] | 0.09 [0.09, 0.09] | 1 24 54 | 1.9e-07 | 0.22 |
| par_term_var 32 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 4 13 27 | 5.7e-07 | 0.22 |
| par_term_var 32 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 4 11 28 | 3.0e-07 | 0.22 |
| par_term_var 32 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 8 12 20 |  | 0.22 |
| par_term_var 32 1e-03 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 0.01 [0.01, 0.01] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 6 12 16 |  | 0.22 |
| par_term_var 32 1e-03 rough | spancut lu w0 t0 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut lu w5 t10 prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 10 14 20 |  | 0.20 |
| par_term_var 32 1e-03 rough | spancut lu nested prox | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.03 [0.03, 0.03] | 0.04 [0.04, 0.04] | 6 10 18 |  | 0.20 |
| par_term_var 32 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.02 [0.02, 0.03] | 0.07 [0.07, 0.07] | 0.14 [0.13, 0.14] | 16 42 74 |  | 0.24 |
| par_term_var 32 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.02 [0.02, 0.03] | 0.07 [0.07, 0.07] | 0.13 [0.12, 0.13] | 16 42 74 |  | 0.24 |
| par_term_var 32 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.02 [0.02, 0.03] | 0.06 [0.06, 0.07] | 0.13 [0.13, 0.13] | 16 46 96 |  | 0.24 |
| par_term_var 32 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.24 [0.23, 0.24] | 0.42 [0.42, 0.43] | 16 46 78 |  | 0.24 |
| par_term_var 32 1e-03 smooth | spancut lu nested | S | 3 | 0 | 0.02 [0.02, 0.02] | 0.07 [0.07, 0.07] | 0.13 [0.13, 0.13] | 4 38 66 |  | 0.24 |
| par_term_var 32 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 0.07 [0.07, 0.07] | 0.12 [0.12, 0.12] | 0.18 [0.18, 0.18] | 0 0 0 | 5.9e-07 | 0.23 |
| par_term_var 32 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 0.15 [0.15, 0.15] | 0.18 [0.18, 0.19] | 0.31 [0.31, 0.31] | 0 0 0 | 2.8e-07 | 0.23 |
| par_term_var 32 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 0.14 [0.14, 0.14] | 0.21 [0.21, 0.21] | 0.27 [0.27, 0.27] | 0 0 0 | 1.7e-07 | 0.23 |
| par_term_var 32 1e-03 smooth | minres dilu2 gam.1 eta.01 | N | 3 | 0 | 0.55 [0.55, 0.55] | 0.64 [0.64, 0.64] | 0.73 [0.73, 0.73] | 0 0 0 | 2.6e-09 | 0.23 |
| par_term_var 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.16 [0.16, 0.16] | 0.22 [0.22, 0.22] | 0.22 [0.22, 0.22] | 211 303 303 | 4.1e-07 | 0.23 |
| par_term_var 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.11 [0.10, 0.11] | 0.15 [0.15, 0.15] | 28 67 126 | 2.2e-08 | 0.23 |
| par_term_var 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.07 [0.07, 0.07] | 0.13 [0.13, 0.13] | 0.23 [0.23, 0.24] | 18 37 64 | 1.1e-07 | 0.22 |
| par_term_var 32 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.09 [0.09, 0.09] | 0.18 [0.18, 0.18] | 0.35 [0.35, 0.35] | 22 45 82 | 1.6e-08 | 0.22 |
| par_term_var 32 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.17 [0.17, 0.17] | 16 35 101 | 3.2e-08 | 0.22 |
| par_term_var 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.08 [0.08, 0.08] | 0.14 [0.14, 0.14] | 0.26 [0.26, 0.27] | 18 37 64 | 5.3e-08 | 0.22 |
| par_term_var 32 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.02 [0.02, 0.02] | 0.06 [0.06, 0.06] | 0.09 [0.09, 0.09] | 8 32 56 |  | 0.22 |
| par_term_var 32 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.01 [0.01, 0.02] | 0.07 [0.07, 0.07] | 0.11 [0.11, 0.11] | 6 28 44 |  | 0.22 |
| par_term_var 32 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.09 [0.09, 0.09] | 0.20 [0.20, 0.20] | 16 42 72 |  | 0.25 |
| par_term_var 32 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.09 [0.09, 0.09] | 0.18 [0.18, 0.18] | 16 40 76 |  | 0.25 |
| par_term_var 32 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.10 [0.10, 0.10] | 0.20 [0.20, 0.20] | 4 38 68 |  | 0.25 |
| par_term_var 32 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.25 [0.24, 0.25] | 0.43 [0.43, 0.44] | 36 114 170 |  | 0.31 |
| par_term_var 32 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.22 [0.22, 0.22] | 0.37 [0.37, 0.38] | 36 124 218 |  | 0.31 |
| par_term_var 32 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.22 [0.22, 0.23] | 0.42 [0.42, 0.42] | 44 170 324 |  | 0.31 |
| par_term_var 32 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.21 [0.21, 0.21] | 0.66 [0.66, 0.66] | 1.06 [1.06, 1.06] | 42 114 170 |  | 0.31 |
| par_term_var 32 1e-04 smooth | spancut lu nested | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.24 [0.24, 0.24] | 0.43 [0.43, 0.43] | 32 102 162 |  | 0.31 |
| par_term_var 32 1e-04 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 0.32 [0.32, 0.32] | 0.37 [0.37, 0.37] | 0.59 [0.59, 0.59] | 0 0 0 | 7.9e-07 | 0.24 |
| par_term_var 32 1e-04 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 0.50 [0.50, 0.50] | 0.53 [0.53, 0.53] | 0.67 [0.67, 0.67] | 0 0 0 | 9.3e-07 | 0.24 |
| par_term_var 32 1e-04 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 0.43 [0.42, 0.43] | 0.48 [0.48, 0.48] | 0.68 [0.67, 0.68] | 0 0 0 | 9.4e-07 | 0.24 |
| par_term_var 32 1e-04 smooth | minres dilu2 gam.1 eta.01 | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.9e+00 | 0.24 |
| par_term_var 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.72 [0.71, 0.72] | 0.93 [0.92, 0.93] | 1.14 [1.12, 1.14] | 990 1282 1575 | 1.0e-07 | 0.24 |
| par_term_var 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.26 [0.25, 0.26] | 0.41 [0.41, 0.42] | 0.55 [0.55, 0.56] | 206 425 619 | 1.5e-08 | 0.24 |
| par_term_var 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 1.21 [1.21, 1.27] | 1.86 [1.85, 1.94] | 2.41 [2.40, 2.52] | 212 357 440 | 5.5e-09 | 0.26 |
| par_term_var 32 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 1.35 [1.35, 1.43] | 2.20 [2.20, 2.32] | 2.76 [2.75, 2.91] | 239 387 478 | 2.9e-09 | 0.26 |
| par_term_var 32 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.33 [0.33, 0.34] | 0.50 [0.50, 0.51] | 0.61 [0.61, 0.63] | 188 302 375 | 6.2e-07 | 0.26 |
| par_term_var 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.71 [0.70, 0.74] | 0.96 [0.95, 1.00] | 1.23 [1.22, 1.29] | 143 208 267 | 6.0e-07 | 0.26 |
| par_term_var 32 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.05 [0.05, 0.05] | 0.16 [0.16, 0.17] | 0.31 [0.31, 0.32] | 30 100 164 |  | 0.26 |
| par_term_var 32 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.07 [0.07, 0.07] | 0.17 [0.17, 0.18] | 0.32 [0.32, 0.33] | 28 78 130 |  | 0.26 |
| par_term_var 32 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.08 [0.08, 0.08] | 0.41 [0.41, 0.41] | 0.76 [0.75, 0.76] | 36 116 166 |  | 0.34 |
| par_term_var 32 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.08 [0.08, 0.09] | 0.34 [0.34, 0.35] | 0.60 [0.60, 0.60] | 36 136 238 |  | 0.34 |
| par_term_var 32 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 0.11 [0.11, 0.11] | 0.41 [0.41, 0.41] | 0.79 [0.78, 0.80] | 28 108 164 |  | 0.34 |
| par_bdry 32 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.06 [0.05, 0.06] | 0.10 [0.10, 0.10] | 0.13 [0.13, 0.13] | 40 66 82 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.11 [0.11, 0.11] | 0.15 [0.15, 0.15] | 40 72 100 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.07 [0.07, 0.07] | 0.14 [0.14, 0.15] | 0.22 [0.21, 0.22] | 52 116 174 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.32 [0.32, 0.32] | 0.54 [0.54, 0.54] | 0.68 [0.68, 0.68] | 40 66 82 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut lu nested | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 16 40 58 |  | 0.24 |
| par_bdry 32 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.12 [0.12, 0.12] | 0 0 0 | 3.8e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 0.08 [0.08, 0.09] | 0.08 [0.08, 0.09] | 0.14 [0.14, 0.14] | 0 0 0 | 8.8e-07 | 0.23 |
| par_bdry 32 1e-03 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 0.10 [0.10, 0.11] | 0.12 [0.12, 0.12] | 0.15 [0.15, 0.15] | 0 0 0 | 9.2e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.11] | 0 0 0 | 9.1e-07 | 0.23 |
| par_bdry 32 1e-03 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 0.12 [0.12, 0.12] | 0.20 [0.20, 0.20] | 0.24 [0.24, 0.24] | 0 0 0 | 3.4e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 0.27 [0.27, 0.27] | 0.33 [0.33, 0.34] | 0.37 [0.37, 0.38] | 313 385 432 | 2.7e-07 | 0.23 |
| par_bdry 32 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.17 [0.17, 0.17] | 0.24 [0.24, 0.24] | 0.29 [0.29, 0.30] | 101 183 244 | 1.0e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.28 [0.27, 0.28] | 0.37 [0.36, 0.37] | 0.57 [0.56, 0.57] | 46 61 88 | 9.9e-09 | 0.23 |
| par_bdry 32 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.52 [0.52, 0.53] | 0.52 [0.52, 0.53] | 0.72 [0.72, 0.73] | 78 78 107 | 1.8e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.10 [0.10, 0.10] | 0.19 [0.19, 0.19] | 0.30 [0.29, 0.30] | 30 67 108 | 2.7e-08 | 0.23 |
| par_bdry 32 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.28 [0.28, 0.29] | 0.44 [0.44, 0.45] | 0.44 [0.44, 0.45] | 45 66 66 | 6.3e-07 | 0.23 |
| par_bdry 32 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.05 [0.05, 0.05] | 0.11 [0.11, 0.11] | 0.17 [0.17, 0.17] | 14 32 56 |  | 0.23 |
| par_bdry 32 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.11] | 0.16 [0.16, 0.16] | 10 28 40 |  | 0.23 |
| par_bdry 32 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.06 [0.06, 0.06] | 0.09 [0.09, 0.10] | 22 42 62 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.03 [0.03, 0.03] | 0.06 [0.06, 0.06] | 0.10 [0.10, 0.10] | 22 42 66 |  | 0.24 |
| par_bdry 32 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.08 [0.08, 0.08] | 0.11 [0.11, 0.12] | 16 40 58 |  | 0.24 |
| par_bdry 32 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.11 [0.11, 0.11] | 0.24 [0.24, 0.24] | 0.31 [0.31, 0.31] | 66 130 158 |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.11 [0.11, 0.11] | 0.28 [0.27, 0.28] | 0.42 [0.42, 0.42] | 68 180 280 |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.14 [0.14, 0.14] | 0.41 [0.40, 0.41] | -- [--, --] | 104 324 - |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.57 [0.57, 0.57] | 1.19 [1.19, 1.19] | 1.46 [1.46, 1.46] | 66 130 158 |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut lu nested | S | 3 | 0 | 0.12 [0.12, 0.12] | 0.21 [0.21, 0.21] | 0.27 [0.27, 0.27] | 34 86 116 |  | 0.30 |
| par_bdry 32 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.17 [0.17, 0.17] | 0.23 [0.23, 0.23] | 0.29 [0.29, 0.29] | 0 0 0 | 3.9e-09 | 0.24 |
| par_bdry 32 1e-04 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 0.21 [0.21, 0.21] | 0.28 [0.28, 0.28] | 0.32 [0.32, 0.32] | 0 0 0 | 5.3e-07 | 0.24 |
| par_bdry 32 1e-04 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 0.28 [0.28, 0.28] | 0.32 [0.32, 0.32] | 0.33 [0.33, 0.33] | 0 0 0 | 9.9e-07 | 0.24 |
| par_bdry 32 1e-04 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 0.31 [0.31, 0.31] | 0.33 [0.33, 0.33] | 0.37 [0.37, 0.37] | 0 0 0 | 9.2e-07 | 0.24 |
| par_bdry 32 1e-04 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 0.55 [0.54, 0.55] | 0.60 [0.60, 0.60] | 0.64 [0.63, 0.64] | 0 0 0 | 6.8e-08 | 0.24 |
| par_bdry 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | 1.21 [1.20, 1.22] | 1.50 [1.49, 1.52] | 1.65 [1.63, 1.67] | 1418 1765 1941 | 2.4e-08 | 0.24 |
| par_bdry 32 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.92 [0.90, 0.92] | 1.19 [1.17, 1.19] | 1.33 [1.31, 1.33] | 926 1250 1411 | 7.4e-09 | 0.24 |
| par_bdry 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 5.43 [5.39, 5.48] | 7.83 [7.77, 7.90] | 8.59 [8.51, 8.66] | 386 595 656 | 6.5e-07 | 0.30 |
| par_bdry 32 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 10.7 [10.7, 10.9] | 12.2 [12.2, 12.4] | 13.3 [13.3, 13.5] | 761 879 966 | 4.2e-09 | 0.30 |
| par_bdry 32 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 2.04 [2.03, 2.04] | 2.61 [2.59, 2.61] | 2.89 [2.87, 2.89] | 613 837 944 | 6.3e-08 | 0.30 |
| par_bdry 32 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 4.38 [4.37, 4.42] | 7.03 [7.02, 7.08] | 7.94 [7.93, 7.99] | 311 536 609 | 1.9e-07 | 0.30 |
| par_bdry 32 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.16 [0.16, 0.16] | 0.45 [0.45, 0.45] | 0.69 [0.69, 0.69] | 28 90 144 |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.18 [0.18, 0.18] | 0.46 [0.46, 0.46] | 0.83 [0.83, 0.83] | 28 82 138 |  | 0.30 |
| par_bdry 32 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.09 [0.09, 0.09] | 0.18 [0.18, 0.18] | 28 56 96 |  | 0.31 |
| par_bdry 32 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.05 [0.05, 0.05] | 0.10 [0.10, 0.10] | 0.20 [0.20, 0.20] | 28 60 120 |  | 0.31 |
| par_bdry 32 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 0.09 [0.09, 0.09] | 0.17 [0.17, 0.17] | 0.25 [0.25, 0.25] | 26 72 108 |  | 0.31 |
| par_bdry 32 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 0.17 [0.17, 0.17] | 0.62 [0.62, 0.62] | 0.81 [0.81, 0.81] | 84 240 288 |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 0.17 [0.17, 0.17] | -- [--, --] | -- [--, --] | 94 - - |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 0.21 [0.21, 0.22] | -- [--, --] | -- [--, --] | 152 - - |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 0.78 [0.78, 0.78] | 2.49 [2.49, 2.50] | 3.06 [3.06, 3.06] | 84 240 288 |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut lu nested | S | 3 | 0 | 0.34 [0.34, 0.35] | 0.63 [0.63, 0.64] | 0.81 [0.81, 0.82] | 62 178 234 |  | 0.39 |
| par_bdry 32 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.33 [0.33, 0.33] | -- [--, --] | -- [--, --] | 0 - - | 4.5e-03 | 0.25 |
| par_bdry 32 1e-05 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.2e-01 | 0.25 |
| par_bdry 32 1e-05 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.3e+00 | 0.25 |
| par_bdry 32 1e-05 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 1.00 [1.00, 1.00] | 1.05 [1.05, 1.05] | 1.05 [1.05, 1.05] | 0 0 0 | 1.5e-07 | 0.25 |
| par_bdry 32 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 6.2e-01 | 0.25 |
| par_bdry 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.4e-01 | 0.25 |
| par_bdry 32 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.9e-02 | 0.25 |
| par_bdry 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.9e-01 | 0.33 |
| par_bdry 32 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.6e-01 | 0.33 |
| par_bdry 32 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 7.8e-02 | 0.33 |
| par_bdry 32 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.9e-01 | 0.33 |
| par_bdry 32 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.42 [0.42, 0.42] | 1.43 [1.43, 1.44] | 2.31 [2.31, 2.31] | 56 216 338 |  | 0.33 |
| par_bdry 32 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 0.47 [0.47, 0.47] | 2.68 [2.67, 2.68] | 4.69 [4.69, 4.69] | 44 252 402 |  | 0.33 |
| par_bdry 32 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.16 [0.16, 0.16] | 0.29 [0.29, 0.30] | 34 80 130 |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 0.06 [0.06, 0.07] | 0.17 [0.17, 0.18] | 0.34 [0.34, 0.34] | 34 96 196 |  | 0.39 |
| par_bdry 32 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 0.17 [0.17, 0.17] | 0.34 [0.34, 0.34] | 0.49 [0.49, 0.49] | 30 108 158 |  | 0.39 |
| par_cyl 128 1e-03 rough | spancut lu w0 t0 | S | 3 | 0 | 4.89 [4.85, 4.90] | 7.28 [7.22, 7.28] | 9.76 [9.69, 9.77] | 20 30 40 |  | 2.62 |
| par_cyl 128 1e-03 rough | spancut lu w10 t10 | S | 3 | 0 | 4.75 [4.71, 4.76] | 7.34 [7.29, 7.35] | 9.65 [9.57, 9.67] | 20 30 40 |  | 2.62 |
| par_cyl 128 1e-03 rough | spancut lu w10 t0 | S | 3 | 0 | 4.74 [4.69, 4.77] | 7.76 [7.67, 7.77] | 11.7 [11.6, 11.7] | 20 34 52 |  | 2.62 |
| par_cyl 128 1e-03 rough | spancut amg w0 t0 | S | 3 | 0 | 8.22 [8.14, 8.27] | 12.7 [12.6, 12.8] | 17.4 [17.2, 17.5] | 20 30 40 |  | 2.62 |
| par_cyl 128 1e-03 rough | spancut lu nested | S | 3 | 0 | 2.31 [2.28, 2.32] | 5.45 [5.40, 5.46] | 8.06 [8.01, 8.07] | 8 22 34 |  | 2.62 |
| par_cyl 128 1e-03 rough | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.92 [0.91, 0.92] | 20.3 [20.0, 20.5] | 20.3 [20.0, 20.5] | 0 0 0 | 6.6e-07 | 2.49 |
| par_cyl 128 1e-03 rough | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 1.45 [1.43, 1.45] | 5.14 [5.09, 5.15] | 10.0 [9.95, 10.1] | 0 0 0 | 1.3e-09 | 2.49 |
| par_cyl 128 1e-03 rough | schur-pcg chol1 eta0.3 | N | 3 | 0 | 3.92 [3.83, 3.93] | 10.4 [10.2, 10.4] | 16.8 [16.5, 16.8] | 0 0 0 | 1.3e-08 | 2.49 |
| par_cyl 128 1e-03 rough | schur-pcg chol1 eta0.1 | N | 3 | 0 | 3.76 [3.67, 3.76] | 10.2 [9.98, 10.2] | 16.6 [16.2, 16.6] | 0 0 0 | 9.6e-09 | 2.49 |
| par_cyl 128 1e-03 rough | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 3.32 [3.19, 3.41] | 7.66 [7.47, 7.74] | 12.1 [11.8, 12.2] | 0 0 0 | 1.2e-09 | 2.49 |
| par_cyl 128 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 3.17 [3.14, 3.18] | 6.97 [6.92, 7.02] | 12.8 [12.7, 12.9] | 14 40 80 | 7.3e-09 | 2.49 |
| par_cyl 128 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 1.14 [1.14, 1.18] | 2.61 [2.59, 2.70] | 4.23 [4.19, 4.38] | 4 11 19 | 3.2e-09 | 1.26 |
| par_cyl 128 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 1.04 [1.04, 1.08] | 2.51 [2.48, 2.59] | 3.59 [3.55, 3.71] | 4 11 16 | 2.6e-08 | 1.26 |
| par_cyl 128 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 1.14 [1.12, 1.17] | 4.29 [4.24, 4.42] | 6.09 [6.01, 6.28] | 4 20 29 | 1.4e-08 | 1.26 |
| par_cyl 128 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 1.43 [1.42, 1.46] | 3.35 [3.31, 3.44] | 3.35 [3.31, 3.44] | 4 13 13 | 2.3e-07 | 1.26 |
| par_cyl 128 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 2.12 [2.11, 2.19] | 3.87 [3.83, 4.00] | 5.28 [5.23, 5.45] | 10 18 24 |  | 1.26 |
| par_cyl 128 1e-03 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 1.25 [1.24, 1.29] | 2.17 [2.15, 2.24] | 3.12 [3.10, 3.21] | 6 10 14 |  | 1.26 |
| par_cyl 128 1e-03 rough | spancut lu w0 t0 prox | S | 3 | 0 | 4.97 [4.97, 4.98] | 8.41 [8.39, 8.43] | 11.6 [11.5, 11.6] | 18 30 40 |  | 2.79 |
| par_cyl 128 1e-03 rough | spancut lu w5 t10 prox | S | 3 | 0 | 5.03 [5.02, 5.07] | 8.65 [8.59, 8.65] | 11.6 [11.6, 11.7] | 18 30 40 |  | 2.79 |
| par_cyl 128 1e-03 rough | spancut lu nested prox | S | 3 | 0 | 2.50 [2.48, 2.51] | 5.56 [5.49, 5.58] | 8.73 [8.66, 8.77] | 8 20 32 |  | 2.79 |
| par_cyl 128 1e-05 rough | spancut lu w0 t0 | S | 3 | 0 | 5.50 [5.47, 5.50] | 9.37 [9.30, 9.39] | 14.5 [14.3, 14.5] | 22 38 60 |  | 3.50 |
| par_cyl 128 1e-05 rough | spancut lu w10 t10 | S | 3 | 0 | 5.25 [5.20, 5.28] | 9.18 [9.11, 9.24] | 14.7 [14.6, 14.8] | 22 38 62 |  | 3.50 |
| par_cyl 128 1e-05 rough | spancut lu w10 t0 | S | 3 | 0 | 5.26 [5.23, 5.28] | 10.2 [10.1, 10.2] | 17.1 [17.0, 17.2] | 22 46 82 |  | 3.50 |
| par_cyl 128 1e-05 rough | spancut amg w0 t0 | S | 3 | 0 | 9.57 [9.56, 9.60] | 17.0 [17.0, 17.1] | 27.0 [26.9, 27.1] | 22 38 60 |  | 3.50 |
| par_cyl 128 1e-05 rough | spancut lu nested | S | 3 | 0 | 4.47 [4.44, 4.48] | 9.11 [8.99, 9.12] | 13.6 [13.4, 13.6] | 14 34 54 |  | 3.50 |
| par_cyl 128 1e-05 rough | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 1.81 [1.81, 1.82] | 16.5 [16.1, 16.6] | 21.4 [20.9, 21.4] | 0 0 0 | 4.9e-07 | 2.72 |
| par_cyl 128 1e-05 rough | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 9.88 [9.85, 9.93] | 16.9 [16.8, 17.0] | 27.7 [27.5, 27.8] | 0 0 0 | 1.1e-07 | 2.72 |
| par_cyl 128 1e-05 rough | schur-pcg chol1 eta0.3 | N | 3 | 0 | 20.4 [19.9, 20.6] | 56.3 [55.0, 56.5] | 78.1 [76.3, 78.4] | 0 0 0 | 4.5e-07 | 2.72 |
| par_cyl 128 1e-05 rough | schur-pcg chol1 eta0.1 | N | 3 | 0 | 10.4 [10.1, 10.4] | 60.9 [59.3, 61.1] | 82.2 [79.9, 82.4] | 0 0 0 | 8.1e-07 | 2.72 |
| par_cyl 128 1e-05 rough | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 25.5 [24.9, 25.6] | 44.6 [43.8, 44.7] | 58.7 [57.6, 58.7] | 0 0 0 | 8.7e-07 | 2.72 |
| par_cyl 128 1e-05 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 19.8 [19.5, 19.8] | 48.2 [47.5, 48.3] | 65.1 [64.0, 65.1] | 118 311 425 | 2.7e-07 | 2.72 |
| par_cyl 128 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 33.7 [33.2, 34.1] | 77.6 [76.4, 78.6] | 104 [103, 106] | 48 109 148 | 1.7e-07 | 1.59 |
| par_cyl 128 1e-05 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 51.3 [50.7, 52.1] | 125 [123, 127] | -- [--, --] | 66 154 - | 8.8e-05 | 1.59 |
| par_cyl 128 1e-05 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 14.5 [14.3, 14.5] | 31.6 [31.1, 31.6] | 42.1 [41.4, 42.1] | 54 128 172 | 9.8e-07 | 1.59 |
| par_cyl 128 1e-05 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 23.2 [22.8, 23.4] | 78.7 [77.3, 79.5] | 120 [118, 121] | 32 114 169 | 2.5e-07 | 1.59 |
| par_cyl 128 1e-05 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 2.24 [2.22, 2.25] | 5.93 [5.89, 5.97] | 9.96 [9.90, 10.0] | 10 24 38 |  | 1.59 |
| par_cyl 128 1e-05 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 2.84 [2.82, 2.85] | 6.24 [6.18, 6.24] | 9.85 [9.77, 9.86] | 10 20 30 |  | 1.59 |
| par_cyl 128 1e-05 rough | spancut lu w0 t0 prox | S | 3 | 0 | 5.64 [5.60, 5.69] | 10.0 [9.96, 10.1] | 15.4 [15.4, 15.5] | 20 36 56 |  | 3.54 |
| par_cyl 128 1e-05 rough | spancut lu w5 t10 prox | S | 3 | 0 | 5.58 [5.54, 5.61] | 10.5 [10.5, 10.6] | 16.4 [16.4, 16.5] | 20 38 60 |  | 3.54 |
| par_cyl 128 1e-05 rough | spancut lu nested prox | S | 3 | 0 | 4.03 [4.03, 4.05] | 9.32 [9.30, 9.35] | 14.0 [14.0, 14.1] | 12 32 50 |  | 3.54 |
| par_cyl 128 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 2.47 [2.46, 2.47] | 3.69 [3.68, 3.70] | 4.88 [4.86, 4.88] | 10 16 22 |  | 1.84 |
| par_cyl 128 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 2.36 [2.34, 2.37] | 3.57 [3.54, 3.58] | 4.75 [4.71, 4.77] | 10 16 22 |  | 1.84 |
| par_cyl 128 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 2.36 [2.35, 2.37] | 3.57 [3.56, 3.58] | 4.75 [4.73, 4.76] | 10 16 22 |  | 1.84 |
| par_cyl 128 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 3.81 [3.79, 3.82] | 5.99 [5.95, 6.01] | 9.46 [9.41, 9.52] | 10 16 26 |  | 1.84 |
| par_cyl 128 1e-03 smooth | spancut lu nested | S | 3 | 0 | 1.21 [1.21, 1.23] | 2.71 [2.69, 2.73] | 3.93 [3.90, 3.95] | 4 12 18 |  | 1.84 |
| par_cyl 128 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.88 [0.84, 0.88] | 9.44 [9.23, 9.46] | 9.44 [9.23, 9.46] | 0 0 0 | 6.9e-07 | 1.27 |
| par_cyl 128 1e-03 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 1.43 [1.43, 1.43] | 4.62 [4.60, 4.62] | 4.62 [4.60, 4.62] | 0 0 0 | 3.0e-07 | 1.27 |
| par_cyl 128 1e-03 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 2.28 [2.26, 2.28] | 6.21 [6.14, 6.21] | 10.1 [9.97, 10.1] | 0 0 0 | 7.3e-10 | 1.27 |
| par_cyl 128 1e-03 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 2.59 [2.55, 2.70] | 2.59 [2.55, 2.70] | 6.83 [6.74, 6.97] | 0 0 0 | 1.1e-08 | 1.27 |
| par_cyl 128 1e-03 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 2.29 [2.25, 2.42] | 4.67 [4.61, 4.84] | 4.67 [4.61, 4.84] | 0 0 0 | 2.8e-07 | 1.27 |
| par_cyl 128 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 1.21 [1.19, 1.21] | 3.11 [3.09, 3.11] | 3.11 [3.09, 3.11] | 4 17 17 | 4.1e-07 | 1.27 |
| par_cyl 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.95 [0.93, 0.95] | 1.96 [1.93, 1.96] | 1.96 [1.93, 1.96] | 4 9 9 | 3.7e-07 | 1.06 |
| par_cyl 128 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 1.29 [1.28, 1.30] | 2.33 [2.31, 2.34] | 2.92 [2.89, 2.94] | 6 11 14 | 2.8e-07 | 1.06 |
| par_cyl 128 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 1.35 [1.33, 1.35] | 3.11 [3.07, 3.12] | 4.88 [4.82, 4.89] | 6 15 24 | 7.8e-10 | 1.06 |
| par_cyl 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 1.23 [1.21, 1.23] | 1.23 [1.21, 1.23] | 2.69 [2.65, 2.69] | 4 4 11 | 2.5e-07 | 1.06 |
| par_cyl 128 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.60 [1.58, 1.60] | 2.45 [2.42, 2.46] | 3.29 [3.24, 3.30] | 8 12 16 |  | 1.06 |
| par_cyl 128 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 1.73 [1.71, 1.73] | 2.19 [2.17, 2.19] | 3.58 [3.55, 3.59] | 8 10 16 |  | 1.06 |
| par_cyl 128 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 2.60 [2.58, 2.61] | 4.00 [3.98, 4.01] | 4.91 [4.88, 4.91] | 10 16 20 |  | 1.81 |
| par_cyl 128 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 2.66 [2.66, 2.67] | 4.03 [4.02, 4.03] | 4.94 [4.93, 4.94] | 10 16 20 |  | 1.81 |
| par_cyl 128 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 1.26 [1.26, 1.26] | 2.61 [2.59, 2.61] | 4.38 [4.36, 4.38] | 4 10 18 |  | 1.81 |
| par_cyl 128 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 2.65 [2.65, 2.67] | 5.96 [5.92, 5.97] | 11.6 [11.5, 11.7] | 10 26 52 |  | 3.31 |
| par_cyl 128 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 2.52 [2.50, 2.54] | 6.02 [5.94, 6.04] | 11.8 [11.6, 11.8] | 10 26 52 |  | 3.31 |
| par_cyl 128 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 2.53 [2.51, 2.55] | 5.86 [5.79, 5.88] | 12.6 [12.4, 12.7] | 10 26 62 |  | 3.31 |
| par_cyl 128 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 4.00 [3.98, 4.02] | 13.5 [13.4, 13.6] | 23.2 [23.0, 23.2] | 10 36 60 |  | 3.31 |
| par_cyl 128 1e-04 smooth | spancut lu nested | S | 3 | 0 | 2.07 [2.05, 2.09] | 5.18 [5.11, 5.19] | 10.3 [10.2, 10.3] | 6 22 46 |  | 3.31 |
| par_cyl 128 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 0.96 [0.91, 0.96] | 9.25 [9.19, 9.40] | 12.2 [12.0, 12.3] | 0 0 0 | 8.1e-08 | 1.34 |
| par_cyl 128 1e-04 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 1.53 [1.52, 1.53] | 5.70 [5.64, 5.71] | 7.45 [7.36, 7.45] | 0 0 0 | 4.0e-08 | 1.34 |
| par_cyl 128 1e-04 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 2.95 [2.92, 2.96] | 8.22 [8.13, 8.24] | 11.7 [11.6, 11.7] | 0 0 0 | 9.1e-07 | 1.34 |
| par_cyl 128 1e-04 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 3.20 [3.17, 3.20] | 8.82 [8.77, 8.84] | 13.6 [13.5, 13.7] | 0 0 0 | 1.9e-08 | 1.34 |
| par_cyl 128 1e-04 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 2.55 [2.52, 2.64] | 7.32 [7.21, 7.41] | 10.5 [10.3, 10.6] | 0 0 0 | 3.6e-09 | 1.34 |
| par_cyl 128 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 7.37 [7.34, 7.39] | 18.0 [18.0, 18.0] | 24.0 [23.9, 24.0] | 34 107 148 | 1.4e-08 | 1.34 |
| par_cyl 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 3.80 [3.75, 3.82] | 9.31 [9.19, 9.37] | 11.4 [11.2, 11.5] | 14 36 43 | 4.5e-08 | 1.44 |
| par_cyl 128 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 6.75 [6.67, 6.79] | 12.7 [12.5, 12.7] | 16.3 [16.1, 16.4] | 22 43 57 | 1.4e-07 | 1.44 |
| par_cyl 128 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 3.80 [3.72, 3.80] | 9.28 [9.13, 9.31] | 11.3 [11.1, 11.3] | 16 42 51 | 3.5e-07 | 1.44 |
| par_cyl 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 4.78 [4.72, 4.81] | 7.88 [7.78, 7.93] | 9.07 [8.94, 9.12] | 14 26 31 | 4.1e-07 | 1.44 |
| par_cyl 128 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.70 [1.69, 1.71] | 5.46 [5.43, 5.48] | 7.40 [7.36, 7.42] | 8 24 32 |  | 1.44 |
| par_cyl 128 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 2.43 [2.42, 2.44] | 4.05 [4.03, 4.07] | 5.77 [5.73, 5.79] | 10 16 22 |  | 1.44 |
| par_cyl 128 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 2.78 [2.76, 2.79] | 5.49 [5.47, 5.49] | 10.4 [10.3, 10.4] | 10 22 42 |  | 3.09 |
| par_cyl 128 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 2.72 [2.71, 2.73] | 5.42 [5.41, 5.42] | 10.5 [10.5, 10.5] | 10 22 42 |  | 3.09 |
| par_cyl 128 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 2.21 [2.20, 2.21] | 5.73 [5.71, 5.73] | 11.0 [11.0, 11.0] | 6 22 44 |  | 3.09 |
| par_cyl 128 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 3.25 [3.24, 3.29] | 11.8 [11.8, 12.0] | 25.9 [25.6, 26.4] | 10 50 102 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 3.08 [3.06, 3.12] | 12.0 [11.9, 12.2] | 29.7 [29.4, 30.2] | 10 50 128 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 3.08 [3.07, 3.10] | 12.2 [12.2, 12.3] | 37.3 [37.2, 37.7] | 10 56 188 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 4.57 [4.55, 4.58] | 22.3 [22.2, 22.3] | 44.5 [44.3, 44.6] | 10 56 104 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut lu nested | S | 3 | 0 | 2.53 [2.51, 2.58] | 10.3 [10.2, 10.5] | 23.5 [23.3, 23.8] | 6 42 94 |  | 5.45 |
| par_cyl 128 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 1.54 [1.53, 1.54] | 11.9 [11.9, 12.0] | 17.6 [17.6, 17.8] | 0 0 0 | 3.5e-07 | 1.39 |
| par_cyl 128 1e-05 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 3.47 [3.45, 3.48] | 10.3 [10.3, 10.3] | 15.8 [15.7, 15.8] | 0 0 0 | 4.6e-07 | 1.39 |
| par_cyl 128 1e-05 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 4.95 [4.80, 4.96] | 16.5 [16.2, 16.6] | 25.6 [25.2, 25.6] | 0 0 0 | 6.3e-08 | 1.39 |
| par_cyl 128 1e-05 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 5.91 [5.86, 5.95] | 13.2 [13.1, 13.3] | 23.6 [23.4, 23.7] | 0 0 0 | 5.9e-07 | 1.39 |
| par_cyl 128 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 5.56 [5.47, 5.57] | 15.2 [15.0, 15.3] | 18.7 [18.5, 18.8] | 0 0 0 | 8.7e-07 | 1.39 |
| par_cyl 128 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 26.2 [26.0, 26.2] | 73.1 [72.4, 73.2] | 101 [99.8, 101] | 160 482 673 | 8.1e-07 | 1.39 |
| par_cyl 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 45.8 [45.0, 45.8] | 114 [112, 114] | -- [--, --] | 51 113 - | 3.5e-06 | 2.68 |
| par_cyl 128 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 87.6 [86.2, 87.8] | -- [--, --] | -- [--, --] | 83 - - | 6.6e-04 | 2.68 |
| par_cyl 128 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 19.9 [19.7, 19.9] | 43.4 [42.8, 43.4] | 53.4 [52.6, 53.4] | 71 169 213 | 1.0e-07 | 2.68 |
| par_cyl 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 37.6 [37.0, 37.6] | 95.1 [93.5, 95.1] | 119 [117, 119] | 47 91 119 | 2.9e-07 | 2.68 |
| par_cyl 128 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 2.27 [2.26, 2.28] | 17.0 [16.8, 17.0] | 25.4 [25.2, 25.4] | 10 52 72 |  | 2.68 |
| par_cyl 128 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 4.71 [4.67, 4.71] | 12.8 [12.7, 12.8] | 21.6 [21.5, 21.6] | 14 34 56 |  | 2.68 |
| par_cyl 128 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 4.01 [4.00, 4.03] | 8.14 [8.13, 8.15] | 26.3 [26.2, 26.3] | 12 30 88 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 3.84 [3.83, 3.85] | 8.23 [8.22, 8.25] | 27.0 [26.9, 27.0] | 12 30 100 |  | 5.45 |
| par_cyl 128 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 2.59 [2.59, 2.62] | 10.1 [10.1, 10.2] | 24.3 [24.2, 24.3] | 6 38 84 |  | 5.45 |
| par_cyl 128 1e-06 smooth | spancut lu w0 t0 | S | 3 | 0 | 4.13 [4.06, 4.13] | 15.3 [15.2, 15.3] | 47.3 [46.5, 47.6] | 10 60 162 |  | 8.55 |
| par_cyl 128 1e-06 smooth | spancut lu w10 t10 | S | 3 | 0 | 3.91 [3.90, 3.93] | 15.5 [15.5, 15.5] | 62.4 [62.2, 62.6] | 10 62 268 |  | 8.55 |
| par_cyl 128 1e-06 smooth | spancut lu w10 t0 | S | 3 | 0 | 3.89 [3.87, 3.91] | 16.0 [16.0, 16.0] | 77.7 [77.5, 77.7] | 10 72 394 |  | 8.55 |
| par_cyl 128 1e-06 smooth | spancut amg w0 t0 | S | 3 | 0 | 5.87 [5.82, 5.89] | 27.1 [27.0, 27.2] | 78.5 [78.3, 79.4] | 10 64 162 |  | 8.55 |
| par_cyl 128 1e-06 smooth | spancut lu nested | S | 3 | 0 | 2.96 [2.96, 2.98] | 13.7 [13.6, 13.7] | 44.8 [44.3, 45.0] | 6 54 156 |  | 8.55 |
| par_cyl 128 1e-06 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 3.66 [3.59, 3.68] | 41.2 [41.2, 41.3] | 53.7 [53.6, 53.7] | 0 0 0 | 3.7e-07 | 1.75 |
| par_cyl 128 1e-06 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 15.6 [15.6, 15.6] | 51.5 [51.4, 51.6] | 56.7 [56.6, 56.8] | 0 0 0 | 2.9e-07 | 1.75 |
| par_cyl 128 1e-06 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 10.9 [10.7, 10.9] | 76.5 [75.7, 76.5] | 92.5 [91.6, 92.5] | 0 0 0 | 1.6e-07 | 1.75 |
| par_cyl 128 1e-06 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 14.9 [14.9, 15.0] | 79.1 [78.5, 79.2] | 89.4 [88.7, 89.5] | 0 0 0 | 9.7e-08 | 1.75 |
| par_cyl 128 1e-06 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 11.4 [11.2, 11.4] | 56.7 [56.2, 56.7] | 64.8 [64.3, 64.8] | 0 0 0 | 7.0e-07 | 1.75 |
| par_cyl 128 1e-06 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 91.2 [91.2, 91.9] | -- [--, --] | -- [--, --] | 609 - - | 4.5e-04 | 1.75 |
| par_cyl 128 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 5.5e-02 | 4.65 |
| par_cyl 128 1e-06 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.2e-02 | 4.65 |
| par_cyl 128 1e-06 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 39.1 [38.8, 39.2] | -- [--, --] | -- [--, --] | 103 - - | 6.5e-03 | 4.65 |
| par_cyl 128 1e-06 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 1.0e-01 | 4.65 |
| par_cyl 128 1e-06 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 2.32 [2.30, 2.34] | 27.3 [27.0, 27.4] | 74.2 [73.3, 74.4] | 10 68 150 |  | 4.65 |
| par_cyl 128 1e-06 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 4.37 [4.28, 4.38] | 34.6 [34.1, 34.7] | 82.4 [81.2, 82.7] | 12 60 142 |  | 4.65 |
| par_cyl 128 1e-06 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 5.10 [5.07, 5.10] | 10.8 [10.8, 10.9] | 42.5 [42.4, 42.5] | 12 36 124 |  | 8.44 |
| par_cyl 128 1e-06 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 4.68 [4.65, 4.68] | 10.7 [10.6, 10.7] | 52.2 [52.0, 52.3] | 12 36 188 |  | 8.44 |
| par_cyl 128 1e-06 smooth | spancut lu nested prox | S | 3 | 0 | 2.84 [2.82, 2.87] | 10.9 [10.9, 10.9] | 38.7 [38.7, 38.9] | 6 40 120 |  | 8.44 |
| par_partial 128 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 2.16 [2.12, 2.18] | 3.21 [3.16, 3.24] | 3.90 [3.83, 3.93] | 10 16 20 |  | 1.08 |
| par_partial 128 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 2.20 [2.19, 2.22] | 3.25 [3.21, 3.26] | 3.93 [3.89, 3.95] | 10 16 20 |  | 1.08 |
| par_partial 128 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 2.19 [2.15, 2.21] | 3.23 [3.17, 3.26] | 3.92 [3.85, 3.95] | 10 16 20 |  | 1.08 |
| par_partial 128 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 4.14 [4.11, 4.18] | 6.38 [6.34, 6.43] | 7.87 [7.82, 7.91] | 10 16 20 |  | 1.08 |
| par_partial 128 1e-03 smooth | spancut lu nested | S | 3 | 0 | 1.06 [1.05, 1.06] | 1.42 [1.40, 1.42] | 2.45 [2.40, 2.45] | 4 6 12 |  | 1.08 |
| par_partial 128 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 2.49 [2.46, 2.49] | 13.5 [13.3, 13.5] | 13.5 [13.3, 13.5] | 0 0 0 | 5.8e-07 | 2.36 |
| par_partial 128 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 3.87 [3.79, 3.89] | 9.96 [9.76, 9.98] | 14.2 [14.0, 14.3] | 0 0 0 | 5.8e-07 | 2.36 |
| par_partial 128 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 3.23 [3.16, 3.25] | 9.58 [9.40, 9.65] | 13.7 [13.5, 13.9] | 0 0 0 | 7.9e-07 | 2.36 |
| par_partial 128 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 1.08 [1.06, 1.08] | 1.08 [1.06, 1.08] | 3.18 [3.12, 3.18] | 4 4 19 | 2.8e-08 | 2.36 |
| par_partial 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.79 [0.79, 0.80] | 1.65 [1.63, 1.66] | 2.85 [2.82, 2.87] | 4 9 16 | 1.2e-09 | 0.76 |
| par_partial 128 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 1.15 [1.14, 1.16] | 2.00 [1.99, 2.01] | 3.20 [3.17, 3.22] | 6 11 18 | 8.0e-10 | 0.76 |
| par_partial 128 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.81 [0.80, 0.81] | 1.95 [1.92, 1.96] | 1.95 [1.92, 1.96] | 4 11 11 | 3.2e-07 | 0.76 |
| par_partial 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.87 [0.87, 0.88] | 1.73 [1.73, 1.74] | 2.93 [2.93, 2.95] | 4 9 16 | 1.1e-09 | 0.76 |
| par_partial 128 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.01 [1.01, 1.01] | 1.71 [1.71, 1.71] | 2.77 [2.77, 2.78] | 6 10 16 |  | 0.76 |
| par_partial 128 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 1.07 [1.06, 1.08] | 1.46 [1.45, 1.46] | 2.55 [2.53, 2.55] | 6 8 14 |  | 0.76 |
| par_partial 128 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 2.36 [2.35, 2.37] | 3.11 [3.10, 3.12] | 3.87 [3.86, 3.88] | 10 14 18 |  | 1.34 |
| par_partial 128 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 2.33 [2.33, 2.34] | 3.09 [3.08, 3.09] | 3.84 [3.84, 3.85] | 10 14 18 |  | 1.34 |
| par_partial 128 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 1.08 [1.07, 1.08] | 1.52 [1.51, 1.52] | 2.61 [2.61, 2.62] | 4 6 12 |  | 1.34 |
| par_partial 128 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 2.34 [2.32, 2.36] | 3.71 [3.68, 3.74] | 5.04 [5.00, 5.09] | 10 18 26 |  | 1.35 |
| par_partial 128 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 2.36 [2.34, 2.37] | 3.72 [3.69, 3.74] | 5.20 [5.15, 5.22] | 10 18 26 |  | 1.35 |
| par_partial 128 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 2.37 [2.34, 2.38] | 3.72 [3.69, 3.73] | 5.44 [5.42, 5.47] | 10 18 28 |  | 1.35 |
| par_partial 128 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 4.34 [4.32, 4.34] | 7.30 [7.29, 7.31] | 10.9 [10.9, 10.9] | 10 18 28 |  | 1.35 |
| par_partial 128 1e-05 smooth | spancut lu nested | S | 3 | 0 | 1.31 [1.31, 1.31] | 1.98 [1.97, 1.98] | 4.61 [4.57, 4.62] | 4 8 24 |  | 1.35 |
| par_partial 128 1e-05 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 8.88 [8.85, 8.90] | 39.4 [39.2, 39.7] | 92.3 [91.5, 92.7] | 0 0 0 | 8.5e-07 | 2.44 |
| par_partial 128 1e-05 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 13.2 [12.6, 13.3] | 51.0 [49.7, 51.2] | 82.0 [80.1, 82.5] | 0 0 0 | 2.1e-07 | 2.44 |
| par_partial 128 1e-05 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 11.7 [11.2, 11.8] | 43.3 [42.3, 43.7] | 75.8 [74.1, 76.5] | 0 0 0 | 3.6e-07 | 2.44 |
| par_partial 128 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 1.48 [1.46, 1.49] | 8.37 [8.27, 8.42] | 16.9 [16.5, 17.0] | 4 53 113 | 3.5e-07 | 2.44 |
| par_partial 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 1.31 [1.25, 1.31] | 6.94 [6.83, 6.99] | 20.7 [20.5, 21.0] | 4 30 70 | 4.6e-07 | 0.83 |
| par_partial 128 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 2.16 [2.13, 2.18] | 13.8 [13.7, 14.0] | 34.4 [34.1, 34.9] | 8 59 113 | 3.7e-07 | 0.83 |
| par_partial 128 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 1.47 [1.45, 1.48] | 6.33 [6.30, 6.41] | 21.0 [20.8, 21.2] | 6 34 106 | 9.9e-08 | 0.83 |
| par_partial 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 1.75 [1.73, 1.76] | 6.80 [6.73, 6.85] | 20.7 [20.6, 21.0] | 4 28 68 | 2.9e-07 | 0.83 |
| par_partial 128 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.02 [1.00, 1.02] | 2.16 [2.14, 2.17] | 4.18 [4.16, 4.20] | 6 12 22 |  | 0.83 |
| par_partial 128 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 1.07 [1.05, 1.07] | 2.31 [2.28, 2.33] | 4.22 [4.18, 4.24] | 6 12 20 |  | 0.83 |
| par_partial 128 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 2.52 [2.51, 2.52] | 4.04 [4.04, 4.05] | 5.54 [5.54, 5.57] | 10 18 26 |  | 1.52 |
| par_partial 128 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 2.53 [2.53, 2.55] | 4.00 [3.99, 4.02] | 5.70 [5.69, 5.72] | 10 18 26 |  | 1.52 |
| par_partial 128 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 1.32 [1.29, 1.32] | 2.45 [2.44, 2.46] | 5.46 [5.44, 5.48] | 4 10 26 |  | 1.52 |
| par_term_var 128 1e-03 rough | spancut lu w0 t0 | S | 3 | 0 | 1.96 [1.95, 1.97] | 2.79 [2.78, 2.80] | 3.58 [3.58, 3.60] | 10 14 18 |  | 0.93 |
| par_term_var 128 1e-03 rough | spancut lu w10 t10 | S | 3 | 0 | 2.14 [2.13, 2.14] | 2.95 [2.94, 2.96] | 3.75 [3.74, 3.76] | 10 14 18 |  | 0.93 |
| par_term_var 128 1e-03 rough | spancut lu w10 t0 | S | 3 | 0 | 2.12 [2.09, 2.12] | 2.93 [2.89, 2.94] | 3.72 [3.68, 3.74] | 10 14 18 |  | 0.93 |
| par_term_var 128 1e-03 rough | spancut amg w0 t0 | S | 3 | 0 | 3.84 [3.83, 3.85] | 5.53 [5.53, 5.55] | 7.24 [7.23, 7.26] | 10 14 18 |  | 0.93 |
| par_term_var 128 1e-03 rough | spancut lu nested | S | 3 | 0 | 0.79 [0.78, 0.79] | 1.18 [1.17, 1.18] | 1.92 [1.91, 1.94] | 4 6 10 |  | 0.93 |
| par_term_var 128 1e-03 rough | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 17.7 [17.6, 17.8] | -- [--, --] | -- [--, --] | 0 - - | 1.9e-03 | 2.36 |
| par_term_var 128 1e-03 rough | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 4.71 [4.71, 4.76] | 11.6 [11.5, 11.8] | 11.6 [11.5, 11.8] | 0 0 0 | 8.9e-07 | 2.36 |
| par_term_var 128 1e-03 rough | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 4.48 [4.46, 4.55] | 11.3 [11.3, 11.5] | 19.5 [19.5, 19.9] | 0 0 0 | 7.4e-09 | 2.36 |
| par_term_var 128 1e-03 rough | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 0.85 [0.84, 0.85] | 2.03 [2.02, 2.05] | 2.03 [2.02, 2.05] | 4 13 13 | 4.3e-07 | 2.36 |
| par_term_var 128 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.24 [0.24, 0.24] | 0.68 [0.68, 0.69] | 1.70 [1.70, 1.73] | 1 4 11 | 2.8e-08 | 0.59 |
| par_term_var 128 1e-03 rough | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.23 [0.23, 0.23] | 0.67 [0.67, 0.68] | 1.69 [1.68, 1.72] | 1 4 11 | 4.5e-08 | 0.59 |
| par_term_var 128 1e-03 rough | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.24 [0.24, 0.24] | 0.68 [0.68, 0.69] | 1.95 [1.94, 1.98] | 1 4 13 | 6.7e-08 | 0.59 |
| par_term_var 128 1e-03 rough | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 0.33 [0.32, 0.33] | 0.77 [0.76, 0.77] | 1.76 [1.76, 1.78] | 1 4 11 | 4.4e-08 | 0.59 |
| par_term_var 128 1e-03 rough | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.95 [0.95, 0.96] | 1.55 [1.55, 1.57] | 1.87 [1.86, 1.89] | 6 10 12 |  | 0.59 |
| par_term_var 128 1e-03 rough | spancut twolevel ml.5 nested | R | 3 | 0 | 0.95 [0.94, 0.95] | 1.26 [1.25, 1.27] | 1.57 [1.56, 1.58] | 6 8 10 |  | 0.59 |
| par_term_var 128 1e-03 rough | spancut lu w0 t0 prox | S | 3 | 0 | 2.15 [2.14, 2.16] | 2.99 [2.98, 3.00] | 3.78 [3.77, 3.80] | 10 14 18 |  | 0.94 |
| par_term_var 128 1e-03 rough | spancut lu w5 t10 prox | S | 3 | 0 | 2.35 [2.30, 2.35] | 3.18 [3.14, 3.19] | 3.97 [3.91, 3.98] | 10 14 18 |  | 0.94 |
| par_term_var 128 1e-03 rough | spancut lu nested prox | S | 3 | 0 | 0.81 [0.80, 0.81] | 1.27 [1.27, 1.28] | 2.15 [2.15, 2.16] | 4 6 10 |  | 0.94 |
| par_term_var 128 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 3.23 [3.23, 3.24] | 8.78 [8.77, 8.84] | 16.9 [16.9, 17.0] | 16 42 74 |  | 2.63 |
| par_term_var 128 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 3.26 [3.23, 3.27] | 8.41 [8.40, 8.47] | 16.1 [16.1, 16.3] | 16 40 74 |  | 2.63 |
| par_term_var 128 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 3.24 [3.21, 3.25] | 8.61 [8.58, 8.67] | 16.7 [16.6, 16.8] | 16 46 92 |  | 2.63 |
| par_term_var 128 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 5.74 [5.70, 5.75] | 17.0 [16.9, 17.0] | 29.9 [29.8, 30.1] | 16 46 76 |  | 2.63 |
| par_term_var 128 1e-03 smooth | spancut lu nested | S | 3 | 0 | 1.18 [1.16, 1.19] | 3.25 [3.24, 3.27] | 10.4 [10.3, 10.5] | 4 16 50 |  | 2.63 |
| par_term_var 128 1e-03 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 7.38 [7.38, 7.45] | 144 [144, 145] | 290 [290, 292] | 0 0 0 | 7.5e-07 | 2.03 |
| par_term_var 128 1e-03 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 11.0 [10.9, 11.0] | 15.4 [15.3, 15.5] | 25.3 [25.1, 25.4] | 0 0 0 | 5.1e-07 | 2.03 |
| par_term_var 128 1e-03 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 12.9 [12.6, 13.0] | 18.2 [17.9, 18.3] | 29.3 [28.8, 29.3] | 0 0 0 | 1.8e-07 | 2.03 |
| par_term_var 128 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 3.08 [3.06, 3.11] | 8.48 [8.43, 8.50] | 15.9 [15.9, 16.0] | 12 53 110 | 4.1e-09 | 2.03 |
| par_term_var 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 0.61 [0.61, 0.61] | 1.28 [1.28, 1.28] | 4.45 [4.44, 4.45] | 1 4 15 | 4.7e-08 | 0.75 |
| par_term_var 128 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 0.48 [0.48, 0.48] | 2.88 [2.87, 2.88] | 7.79 [7.77, 7.80] | 1 10 27 | 1.6e-09 | 0.75 |
| par_term_var 128 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 0.61 [0.61, 0.61] | 1.74 [1.73, 1.74] | 5.02 [4.98, 5.02] | 1 8 27 | 4.7e-09 | 0.75 |
| par_term_var 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 1.06 [1.06, 1.07] | 1.70 [1.70, 1.70] | 4.15 [4.13, 4.16] | 1 4 13 | 2.2e-07 | 0.75 |
| par_term_var 128 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 0.95 [0.94, 0.96] | 3.02 [2.98, 3.02] | 5.67 [5.57, 5.67] | 6 18 32 |  | 0.75 |
| par_term_var 128 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 1.06 [1.05, 1.07] | 2.48 [2.45, 2.49] | 4.06 [4.01, 4.07] | 6 14 22 |  | 0.75 |
| par_term_var 128 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 4.03 [4.02, 4.07] | 11.3 [11.2, 11.3] | 24.3 [24.3, 24.3] | 16 40 74 |  | 3.43 |
| par_term_var 128 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 4.11 [4.08, 4.12] | 11.4 [11.3, 11.5] | 21.9 [21.7, 22.0] | 16 40 74 |  | 3.43 |
| par_term_var 128 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 1.32 [1.30, 1.32] | 4.02 [4.01, 4.03] | 14.6 [14.6, 14.6] | 4 16 50 |  | 3.43 |
| par_term_var 128 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 7.60 [7.50, 7.61] | 28.8 [28.4, 28.9] | 53.3 [52.7, 53.6] | 36 112 178 |  | 5.23 |
| par_term_var 128 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 7.61 [7.53, 7.64] | 27.2 [27.0, 27.3] | 50.2 [49.7, 50.4] | 36 124 230 |  | 5.23 |
| par_term_var 128 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 7.61 [7.61, 7.68] | 30.6 [30.4, 30.7] | 58.6 [58.3, 59.0] | 40 170 330 |  | 5.23 |
| par_term_var 128 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 14.7 [14.7, 14.8] | 48.5 [48.4, 48.8] | 82.6 [82.3, 83.1] | 40 114 176 |  | 5.23 |
| par_term_var 128 1e-04 smooth | spancut lu nested | S | 3 | 0 | 2.87 [2.84, 2.90] | 12.5 [12.5, 12.6] | 33.9 [33.6, 34.1] | 8 56 128 |  | 5.23 |
| par_term_var 128 1e-04 smooth | prox-schur-pcg dilu4 g0.3 | N | 3 | 0 | 8.32 [8.29, 8.35] | 93.4 [92.8, 93.5] | 154 [153, 154] | 0 0 0 | 9.7e-07 | 2.14 |
| par_term_var 128 1e-04 smooth | prox-schur-pcg chol1 g0.3 | N | 3 | 0 | 10.4 [10.2, 10.5] | 19.3 [19.0, 19.4] | 49.9 [49.3, 50.3] | 0 0 0 | 9.2e-07 | 2.14 |
| par_term_var 128 1e-04 smooth | prox-schur-pcg chol1 g0.1 | N | 3 | 0 | 17.3 [17.2, 17.4] | 27.4 [27.2, 27.4] | 48.9 [48.5, 49.1] | 0 0 0 | 7.6e-07 | 2.14 |
| par_term_var 128 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 8.79 [8.71, 8.83] | 23.7 [23.4, 23.7] | 44.8 [44.2, 44.9] | 34 147 308 | 9.8e-08 | 2.14 |
| par_term_var 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 11.7 [11.7, 11.7] | 33.9 [33.7, 34.0] | 56.7 [56.6, 57.0] | 18 51 86 | 3.7e-08 | 1.48 |
| par_term_var 128 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 21.1 [21.1, 21.2] | 58.1 [58.0, 58.5] | 58.1 [58.0, 58.5] | 30 69 69 | 7.8e-08 | 1.48 |
| par_term_var 128 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 4.46 [4.44, 4.48] | 18.9 [18.9, 19.1] | 18.9 [18.9, 19.1] | 18 98 98 | 2.7e-07 | 1.48 |
| par_term_var 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 10.9 [10.9, 10.9] | 28.6 [28.6, 28.9] | 59.3 [59.1, 59.8] | 16 41 72 | 1.7e-08 | 1.48 |
| par_term_var 128 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.84 [1.83, 1.85] | 10.5 [10.5, 10.6] | 22.2 [22.1, 22.3] | 8 52 96 |  | 1.48 |
| par_term_var 128 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 2.04 [2.03, 2.05] | 9.87 [9.83, 9.89] | 16.5 [16.4, 16.5] | 8 38 60 |  | 1.48 |
| par_term_var 128 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 9.24 [9.22, 9.29] | 48.5 [48.4, 48.6] | 92.2 [92.1, 92.4] | 34 116 174 |  | 7.27 |
| par_term_var 128 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 9.35 [9.33, 9.41] | 41.6 [41.4, 41.7] | 76.8 [76.4, 76.9] | 34 136 248 |  | 7.27 |
| par_term_var 128 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 3.65 [3.61, 3.65] | 20.6 [20.6, 20.6] | 60.0 [60.0, 60.1] | 6 62 132 |  | 7.27 |
| par_bdry 128 1e-03 smooth | spancut lu w0 t0 | S | 3 | 0 | 7.11 [7.07, 7.14] | 13.0 [12.9, 13.0] | 16.5 [16.3, 16.5] | 40 68 84 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut lu w10 t10 | S | 3 | 0 | 7.24 [7.19, 7.25] | 13.6 [13.5, 13.6] | 19.4 [19.2, 19.4] | 40 72 102 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut lu w10 t0 | S | 3 | 0 | 8.99 [8.97, 9.12] | 20.4 [20.4, 20.7] | 30.9 [30.7, 31.2] | 52 118 178 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut amg w0 t0 | S | 3 | 0 | 18.5 [18.5, 18.5] | 33.1 [33.1, 33.3] | 41.8 [41.7, 41.9] | 40 68 84 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut lu nested | S | 3 | 0 | 1.44 [1.44, 1.46] | 4.89 [4.87, 4.93] | 8.64 [8.60, 8.71] | 6 26 46 |  | 3.31 |
| par_bdry 128 1e-03 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 2.08 [2.05, 2.09] | 25.2 [25.0, 25.5] | 95.3 [94.9, 96.4] | 0 0 0 | 7.6e-08 | 0.88 |
| par_bdry 128 1e-03 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 32.1 [32.0, 32.5] | 32.1 [32.0, 32.5] | 87.8 [87.2, 88.8] | 0 0 0 | 1.4e-08 | 0.88 |
| par_bdry 128 1e-03 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 9.01 [9.01, 9.10] | 9.01 [9.01, 9.10] | 24.1 [24.0, 24.3] | 0 0 0 | 6.0e-09 | 0.88 |
| par_bdry 128 1e-03 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 10.0 [9.97, 10.0] | 10.0 [9.97, 10.0] | 20.1 [20.1, 20.2] | 0 0 0 | 2.3e-07 | 0.88 |
| par_bdry 128 1e-03 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 10.6 [10.5, 10.6] | 10.6 [10.5, 10.6] | 23.8 [23.7, 23.9] | 0 0 0 | 2.9e-09 | 0.88 |
| par_bdry 128 1e-03 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 7.74 [7.70, 7.77] | 16.0 [15.9, 16.1] | 16.0 [15.9, 16.1] | 37 92 92 | 4.3e-07 | 0.88 |
| par_bdry 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 3.36 [3.36, 3.41] | 3.36 [3.36, 3.41] | 6.09 [6.07, 6.14] | 11 11 20 | 3.6e-08 | 0.87 |
| par_bdry 128 1e-03 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 1.65 [1.62, 1.66] | 3.66 [3.62, 3.67] | 7.16 [7.16, 7.21] | 6 13 24 | 4.1e-09 | 0.87 |
| par_bdry 128 1e-03 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 3.45 [3.41, 3.46] | 6.39 [6.34, 6.39] | 6.39 [6.34, 6.39] | 13 26 26 | 3.7e-07 | 0.87 |
| par_bdry 128 1e-03 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 3.49 [3.47, 3.49] | 3.49 [3.47, 3.49] | 6.61 [6.58, 6.62] | 11 11 22 | 3.2e-09 | 0.87 |
| par_bdry 128 1e-03 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 1.72 [1.71, 1.72] | 3.51 [3.47, 3.51] | 5.35 [5.29, 5.35] | 8 16 24 |  | 0.87 |
| par_bdry 128 1e-03 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 1.79 [1.79, 1.79] | 2.84 [2.83, 2.84] | 4.49 [4.48, 4.49] | 8 12 18 |  | 0.87 |
| par_bdry 128 1e-03 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 3.80 [3.76, 3.80] | 7.55 [7.48, 7.58] | 11.6 [11.5, 11.7] | 22 42 62 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 3.84 [3.83, 3.84] | 7.77 [7.74, 7.77] | 12.8 [12.7, 12.8] | 22 42 66 |  | 3.31 |
| par_bdry 128 1e-03 smooth | spancut lu nested prox | S | 3 | 0 | 1.44 [1.43, 1.45] | 4.95 [4.94, 4.95] | 9.17 [9.17, 9.18] | 6 26 48 |  | 3.31 |
| par_bdry 128 1e-04 smooth | spancut lu w0 t0 | S | 3 | 0 | 12.7 [12.6, 12.7] | 28.5 [28.4, 28.5] | 37.0 [37.0, 37.1] | 66 132 164 |  | 6.17 |
| par_bdry 128 1e-04 smooth | spancut lu w10 t10 | S | 3 | 0 | 13.0 [13.0, 13.1] | 35.0 [34.9, 35.2] | 55.1 [55.0, 55.4] | 68 180 282 |  | 6.17 |
| par_bdry 128 1e-04 smooth | spancut lu w10 t0 | S | 3 | 0 | 18.2 [18.0, 18.2] | 55.7 [55.4, 55.8] | -- [--, --] | 104 320 - |  | 6.17 |
| par_bdry 128 1e-04 smooth | spancut amg w0 t0 | S | 3 | 0 | 34.6 [34.6, 34.8] | 75.4 [75.2, 75.8] | 95.5 [95.4, 96.1] | 66 132 164 |  | 6.17 |
| par_bdry 128 1e-04 smooth | spancut lu nested | S | 3 | 0 | 3.40 [3.39, 3.42] | 11.2 [11.2, 11.3] | 21.8 [21.8, 22.1] | 14 56 104 |  | 6.17 |
| par_bdry 128 1e-04 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 27.5 [27.1, 27.7] | 51.2 [50.4, 51.4] | 92.0 [91.2, 92.6] | 0 0 0 | 3.6e-07 | 1.23 |
| par_bdry 128 1e-04 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 56.0 [55.4, 56.1] | 59.0 [58.3, 59.0] | 93.3 [92.3, 93.3] | 0 0 0 | 3.5e-07 | 1.23 |
| par_bdry 128 1e-04 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 45.9 [45.7, 46.4] | 55.2 [54.9, 55.8] | 67.1 [66.7, 67.8] | 0 0 0 | 1.5e-09 | 1.23 |
| par_bdry 128 1e-04 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 42.2 [42.0, 42.7] | 47.9 [47.7, 48.5] | 53.2 [52.9, 53.8] | 0 0 0 | 4.6e-08 | 1.23 |
| par_bdry 128 1e-04 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 18.6 [18.3, 18.6] | 28.1 [27.8, 28.2] | 33.8 [33.4, 33.8] | 0 0 0 | 7.0e-08 | 1.23 |
| par_bdry 128 1e-04 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 19.3 [19.2, 19.4] | 74.5 [74.1, 75.0] | 106 [105, 107] | 86 452 662 | 6.4e-08 | 1.23 |
| par_bdry 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | 98.5 [98.5, 99.0] | -- [--, --] | -- [--, --] | 81 - - | 6.3e-04 | 1.54 |
| par_bdry 128 1e-04 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | 92.7 [92.4, 93.2] | 124 [123, 124] | -- [--, --] | 93 116 - | 2.0e-05 | 1.54 |
| par_bdry 128 1e-04 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | 34.1 [33.9, 34.1] | 47.4 [47.2, 47.5] | 58.0 [57.8, 58.1] | 118 165 199 | 2.1e-07 | 1.54 |
| par_bdry 128 1e-04 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | 63.0 [62.9, 63.1] | 88.9 [88.6, 88.9] | 88.9 [88.6, 88.9] | 58 79 79 | 7.7e-07 | 1.54 |
| par_bdry 128 1e-04 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 5.19 [5.18, 5.19] | 13.0 [13.0, 13.1] | 20.5 [20.5, 20.6] | 18 44 66 |  | 1.54 |
| par_bdry 128 1e-04 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 4.13 [4.12, 4.13] | 11.3 [11.3, 11.3] | 17.4 [17.3, 17.4] | 12 30 44 |  | 1.54 |
| par_bdry 128 1e-04 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 5.23 [5.21, 5.24] | 10.7 [10.7, 10.7] | 21.4 [21.4, 21.4] | 30 58 104 |  | 6.13 |
| par_bdry 128 1e-04 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 5.41 [5.40, 5.42] | 11.7 [11.6, 11.7] | 26.1 [26.0, 26.1] | 30 62 132 |  | 6.13 |
| par_bdry 128 1e-04 smooth | spancut lu nested prox | S | 3 | 0 | 3.37 [3.37, 3.39] | 11.7 [11.7, 11.8] | 22.7 [22.7, 22.8] | 14 58 106 |  | 6.13 |
| par_bdry 128 1e-05 smooth | spancut lu w0 t0 | S | 3 | 0 | 16.7 [16.5, 16.9] | 61.9 [61.5, 62.8] | 84.9 [84.4, 86.1] | 84 244 304 |  | 11.43 |
| par_bdry 128 1e-05 smooth | spancut lu w10 t10 | S | 3 | 0 | 17.8 [17.7, 17.9] | -- [--, --] | -- [--, --] | 92 - - |  | 11.43 |
| par_bdry 128 1e-05 smooth | spancut lu w10 t0 | S | 3 | 0 | 26.0 [26.0, 26.5] | -- [--, --] | -- [--, --] | 150 - - |  | 11.43 |
| par_bdry 128 1e-05 smooth | spancut amg w0 t0 | S | 3 | 0 | 45.9 [45.7, 46.1] | 158 [158, 160] | 207 [206, 209] | 84 244 304 |  | 11.43 |
| par_bdry 128 1e-05 smooth | spancut lu nested | S | 3 | 0 | 8.30 [8.30, 8.45] | 29.3 [29.2, 29.9] | 54.0 [53.7, 54.9] | 30 126 212 |  | 11.43 |
| par_bdry 128 1e-05 smooth | schur-pcg dilu1 eta0.3 | N | 3 | 0 | 81.0 [81.0, 82.3] | 124 [124, 126] | 182 [182, 186] | 0 0 0 | 1.3e-07 | 2.48 |
| par_bdry 128 1e-05 smooth | schur-pcg dilu4 eta0.3 | N | 3 | 0 | 152 [152, 154] | 206 [206, 209] | 290 [290, 294] | 0 0 0 | 2.0e-08 | 2.48 |
| par_bdry 128 1e-05 smooth | schur-pcg chol1 eta0.3 | N | 3 | 0 | 168 [168, 171] | 176 [176, 179] | 184 [184, 187] | 0 0 0 | 5.4e-09 | 2.48 |
| par_bdry 128 1e-05 smooth | schur-pcg chol1 eta0.1 | N | 3 | 0 | 122 [121, 123] | 132 [131, 133] | 139 [139, 140] | 0 0 0 | 8.5e-09 | 2.48 |
| par_bdry 128 1e-05 smooth | schur-pcg hypre1 eta0.3 | N | 3 | 0 | 103 [102, 104] | 115 [114, 116] | 129 [127, 129] | 0 0 0 | 8.9e-09 | 2.48 |
| par_bdry 128 1e-05 smooth | reduced-ssn-cg lu eta0.3 nested | N | 3 | 0 | 506 [501, 511] | -- [--, --] | -- [--, --] | 3282 - - | 2.4e-03 | 2.48 |
| par_bdry 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 3.6e+00 | 4.46 |
| par_bdry 128 1e-05 smooth | newton twolevel eta0.1 ml0.2 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 3.9e+00 | 4.46 |
| par_bdry 128 1e-05 smooth | newton twolevel eta0.3 ml0.5 ctol0.1 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 2.2e+00 | 4.46 |
| par_bdry 128 1e-05 smooth | newton twolevel eta0.3 ml0.2 ctol0.01 | P | 3 | 0 | -- [--, --] | -- [--, --] | -- [--, --] | - - - | 4.1e+00 | 4.46 |
| par_bdry 128 1e-05 smooth | spancut twolevel ml.5 nested alt | Q | 3 | 0 | 15.9 [15.8, 16.2] | 73.5 [72.9, 74.4] | 132 [131, 134] | 32 140 246 |  | 4.46 |
| par_bdry 128 1e-05 smooth | spancut twolevel ml.5 nested | R | 3 | 0 | 19.9 [19.9, 20.0] | 87.2 [86.6, 87.7] | 163 [162, 165] | 20 112 222 |  | 4.46 |
| par_bdry 128 1e-05 smooth | spancut lu w0 t0 prox | S | 3 | 0 | 5.99 [5.99, 6.04] | 16.2 [16.2, 16.3] | 36.3 [36.3, 36.5] | 34 82 156 |  | 11.44 |
| par_bdry 128 1e-05 smooth | spancut lu w5 t10 prox | S | 3 | 0 | 6.23 [6.16, 6.24] | 19.5 [19.3, 19.5] | 53.3 [52.9, 53.4] | 34 100 262 |  | 11.44 |
| par_bdry 128 1e-05 smooth | spancut lu nested prox | S | 3 | 0 | 5.79 [5.78, 5.79] | 26.3 [26.3, 26.4] | 52.5 [52.4, 52.7] | 22 116 206 |  | 11.44 |

## All variants of the job `large3d`

SpanCut variants and what is known: `span`: S, residuals, 10 Ritz vectors, nested start; `span-alt`: Q, two-level direction in every other step, 10 Ritz vectors, nested start; `span-two`: R, no guarantee.

Products: with G and its adjoint on the finest grid; for `schur-*` Krylov iterations on all grids.

| row | variant | class | passes | disturbed | 1e-2: median [min, max] | 1e-4 | 1e-6 | products | largest last gap | GB |
|---|---|---|---|---|---|---|---|---|---|---|
| par3d_term 16 1e-03 smooth | span | S | 3 | 0 | 0.04 [0.04, 0.04] | 0.14 [0.14, 0.14] | 0.24 [0.24, 0.24] | 10 36 60 | 9.1e-07 | 0.24 |
| par3d_term 16 1e-03 smooth | span-alt | Q | 3 | 0 | 0.04 [0.04, 0.04] | 0.13 [0.13, 0.13] | 0.20 [0.20, 0.20] | 10 32 48 | 8.1e-07 | 0.24 |
| par3d_term 16 1e-03 smooth | span-two | R | 3 | 0 | 0.04 [0.04, 0.04] | 0.11 [0.11, 0.11] | 0.17 [0.17, 0.17] | 8 24 38 | 6.7e-07 | 0.24 |
| par3d_term 16 1e-03 smooth | newton | N | 3 | 0 | 0.22 [0.22, 0.22] | 0.36 [0.36, 0.36] | 0.56 [0.56, 0.57] | 56 95 152 | 2.4e-10 | 0.22 |
| par3d_term 16 1e-03 smooth | newton-two-a | P | 3 | 0 | 0.11 [0.11, 0.11] | 0.21 [0.21, 0.21] | 0.35 [0.35, 0.35] | 21 42 71 | 4.8e-10 | 0.22 |
| par3d_term 16 1e-03 smooth | newton-two-b | P | 3 | 0 | 0.14 [0.14, 0.14] | 0.22 [0.22, 0.22] | 0.36 [0.36, 0.36] | 27 44 73 | 4.1e-09 | 0.22 |
| par3d_term 16 1e-03 smooth | schur-prox | N | 3 | 0 | 0.16 [0.16, 0.16] | 0.26 [0.26, 0.26] | 0.35 [0.34, 0.35] | 98 108 118 | 3.8e-07 | 0.23 |
| par3d_term 32 1e-03 smooth | span | S | 3 | 0 | 0.48 [0.48, 0.48] | 2.56 [2.52, 2.57] | 5.17 [5.09, 5.19] | 6 32 62 | 7.6e-07 | 0.61 |
| par3d_term 32 1e-03 smooth | span-alt | Q | 3 | 0 | 0.49 [0.49, 0.49] | 1.65 [1.64, 1.65] | 3.35 [3.32, 3.36] | 6 20 40 | 5.2e-07 | 0.62 |
| par3d_term 32 1e-03 smooth | span-two | R | 3 | 0 | 0.51 [0.51, 0.52] | 1.20 [1.18, 1.21] | 2.25 [2.21, 2.28] | 6 14 26 | 4.3e-07 | 0.49 |
| par3d_term 32 1e-03 smooth | newton | N | 3 | 0 | 0.83 [0.82, 0.83] | 6.64 [6.60, 6.66] | 10.5 [10.4, 10.5] | 8 82 131 | 1.3e-08 | 0.34 |
| par3d_term 32 1e-03 smooth | newton-two-a | P | 3 | 0 | 0.74 [0.72, 0.74] | 1.93 [1.89, 1.95] | 3.54 [3.45, 3.59] | 6 19 36 | 3.4e-09 | 0.35 |
| par3d_term 32 1e-03 smooth | newton-two-b | P | 3 | 0 | 1.19 [1.18, 1.19] | 2.16 [2.13, 2.16] | 3.95 [3.89, 3.95] | 10 21 40 | 1.5e-09 | 0.35 |
| par3d_term 32 1e-03 smooth | schur-prox | N | 3 | 0 | 1.64 [1.63, 1.66] | 2.42 [2.40, 2.44] | 5.03 [5.00, 5.08] | 129 133 147 | 4.6e-07 | 0.52 |
| par3d_term 64 1e-03 smooth | span | S | 1 | 0 | 9.60 [9.60, 9.60] | 50.1 [50.1, 50.1] | 105 [105, 105] | 6 30 60 | 7.7e-07 | 6.04 |
| par3d_term 64 1e-03 smooth | span-alt | Q | 3 | 0 | 6.63 [6.63, 6.85] | 27.8 [27.7, 28.8] | 42.4 [42.3, 44.2] | 4 16 24 | 9.1e-07 | 4.08 |
| par3d_term 64 1e-03 smooth | span-two | R | 3 | 0 | 10.3 [10.3, 10.5] | 21.3 [21.2, 21.7] | 28.8 [28.6, 29.3] | 6 12 16 | 3.0e-07 | 3.22 |
| par3d_term 64 1e-03 smooth | newton-two-a | P | 3 | 0 | 15.0 [14.9, 15.2] | 15.0 [14.9, 15.2] | 33.4 [33.4, 34.1] | 6 6 15 | 3.6e-08 | 2.19 |
| par3d_term 64 1e-03 smooth | newton-two-b | P | 3 | 0 | 17.2 [17.0, 17.5] | 17.2 [17.0, 17.5] | 47.3 [46.7, 48.0] | 6 6 21 | 5.5e-09 | 2.19 |
| par3d_term 64 1e-03 smooth | schur-prox | N | 3 | 0 | 19.9 [19.6, 20.1] | 132 [130, 133] | 309 [303, 311] | 156 193 254 | 4.5e-07 | 4.75 |
| par3d_term 16 1e-04 smooth | span | S | 3 | 0 | 0.10 [0.10, 0.10] | 0.29 [0.29, 0.29] | 0.52 [0.52, 0.52] | 24 70 126 | 9.5e-07 | 0.24 |
| par3d_term 16 1e-04 smooth | span-alt | Q | 3 | 0 | 0.07 [0.07, 0.07] | 0.22 [0.22, 0.22] | 0.41 [0.41, 0.42] | 16 52 96 | 7.5e-07 | 0.24 |
| par3d_term 16 1e-04 smooth | span-two | R | 3 | 0 | 0.07 [0.07, 0.07] | 0.17 [0.17, 0.17] | 0.29 [0.29, 0.29] | 14 38 64 | 4.8e-07 | 0.24 |
| par3d_term 16 1e-04 smooth | newton | N | 3 | 0 | 2.70 [2.68, 2.71] | 3.01 [2.98, 3.02] | 3.46 [3.43, 3.47] | 739 824 949 | 3.6e-08 | 0.22 |
| par3d_term 16 1e-04 smooth | newton-two-a | P | 3 | 0 | 1.85 [1.83, 1.86] | 2.01 [2.00, 2.03] | 2.21 [2.20, 2.23] | 371 406 449 | 1.4e-07 | 0.22 |
| par3d_term 16 1e-04 smooth | newton-two-b | P | 3 | 0 | 1.88 [1.88, 1.88] | 2.16 [2.16, 2.16] | 2.16 [2.16, 2.16] | 385 446 446 | 1.5e-07 | 0.22 |
| par3d_term 16 1e-04 smooth | schur-prox | N | 3 | 0 | 0.49 [0.49, 0.50] | 0.57 [0.57, 0.57] | 0.82 [0.82, 0.82] | 381 389 415 | 6.6e-07 | 0.23 |
| par3d_term 32 1e-04 smooth | span | S | 3 | 0 | 1.16 [1.13, 1.16] | 7.46 [7.27, 7.48] | 14.6 [14.2, 14.6] | 14 88 170 | 9.3e-07 | 0.62 |
| par3d_term 32 1e-04 smooth | span-alt | Q | 3 | 0 | 0.84 [0.83, 0.84] | 4.14 [4.09, 4.16] | 8.29 [8.19, 8.34] | 10 48 94 | 9.4e-07 | 0.64 |
| par3d_term 32 1e-04 smooth | span-two | R | 3 | 0 | 1.05 [1.04, 1.06] | 2.74 [2.71, 2.76] | 5.30 [5.25, 5.32] | 12 32 60 | 9.7e-07 | 0.62 |
| par3d_term 32 1e-04 smooth | newton | N | 3 | 0 | 24.3 [23.8, 24.4] | 57.7 [56.6, 58.0] | 66.9 [65.5, 67.2] | 281 702 817 | 3.3e-08 | 0.34 |
| par3d_term 32 1e-04 smooth | newton-two-a | P | 3 | 0 | 11.4 [11.4, 11.5] | 15.1 [15.1, 15.3] | 18.7 [18.7, 19.0] | 90 126 159 | 2.3e-07 | 0.35 |
| par3d_term 32 1e-04 smooth | newton-two-b | P | 3 | 0 | 14.1 [14.1, 14.1] | 18.4 [18.4, 18.4] | 18.4 [18.4, 18.4] | 115 156 156 | 4.6e-08 | 0.35 |
| par3d_term 32 1e-04 smooth | schur-prox | N | 3 | 0 | 5.47 [5.45, 5.50] | 9.44 [9.41, 9.51] | 12.8 [12.7, 12.9] | 429 450 468 | 4.3e-07 | 0.52 |
| par3d_term 64 1e-04 smooth | span | S | 1 | 0 | 20.4 [20.4, 20.4] | 155 [155, 155] | 327 [327, 327] | 12 86 180 | 9.7e-07 | 6.05 |
| par3d_term 64 1e-04 smooth | span-alt | Q | 3 | 0 | 14.1 [14.0, 14.2] | 66.6 [65.9, 67.1] | 144 [143, 145] | 8 36 76 | 8.3e-07 | 6.42 |
| par3d_term 64 1e-04 smooth | span-two | R | 3 | 0 | 11.1 [10.9, 11.2] | 45.2 [44.4, 45.4] | 85.7 [84.1, 86.2] | 6 24 44 | 9.5e-07 | 6.06 |
| par3d_term 64 1e-04 smooth | newton-two-a | P | 3 | 0 | 50.9 [50.1, 51.3] | 181 [177, 181] | 236 [232, 237] | 10 70 93 | 9.9e-09 | 2.20 |
| par3d_term 64 1e-04 smooth | newton-two-b | P | 3 | 0 | 108 [107, 108] | 188 [188, 189] | 251 [251, 252] | 42 78 105 | 3.4e-10 | 2.20 |
| par3d_term 64 1e-04 smooth | schur-prox | N | 3 | 0 | 50.3 [50.1, 50.7] | 222 [220, 224] | 383 [380, 386] | 483 538 592 | 4.3e-07 | 4.75 |
| par3d_term_time 16 1e-03 smooth | span | S | 3 | 0 | 0.09 [0.09, 0.09] | 0.29 [0.29, 0.29] | 0.50 [0.50, 0.50] | 14 48 82 | 7.7e-07 | 0.25 |
| par3d_term_time 16 1e-03 smooth | span-alt | Q | 3 | 0 | 0.08 [0.08, 0.08] | 0.25 [0.25, 0.25] | 0.43 [0.43, 0.44] | 12 40 68 | 7.4e-07 | 0.25 |
| par3d_term_time 16 1e-03 smooth | span-two | R | 3 | 0 | 0.07 [0.07, 0.07] | 0.25 [0.24, 0.25] | 0.40 [0.40, 0.40] | 10 36 58 | 9.3e-07 | 0.25 |
| par3d_term_time 16 1e-03 smooth | newton | N | 3 | 0 | 0.89 [0.89, 0.89] | 1.33 [1.33, 1.33] | 1.59 [1.59, 1.59] | 150 228 273 | 6.3e-07 | 0.22 |
| par3d_term_time 16 1e-03 smooth | newton-two-a | P | 3 | 0 | 0.73 [0.73, 0.73] | 1.05 [1.05, 1.05] | 1.35 [1.35, 1.36] | 95 139 181 | 7.8e-08 | 0.23 |
| par3d_term_time 16 1e-03 smooth | newton-two-b | P | 3 | 0 | 0.65 [0.65, 0.65] | 0.81 [0.81, 0.81] | 1.11 [1.11, 1.12] | 87 110 151 | 8.9e-09 | 0.22 |
| par3d_term_time 16 1e-03 smooth | schur-prox | N | 3 | 0 | 0.18 [0.18, 0.18] | 0.26 [0.26, 0.26] | 0.39 [0.39, 0.39] | 141 149 163 | 1.9e-07 | 0.23 |
| par3d_term_time 32 1e-03 smooth | span | S | 3 | 0 | 1.14 [1.14, 1.17] | 5.97 [5.90, 6.14] | 10.6 [10.5, 10.9] | 8 42 74 | 9.5e-07 | 0.74 |
| par3d_term_time 32 1e-03 smooth | span-alt | Q | 3 | 0 | 1.21 [1.20, 1.23] | 4.38 [4.33, 4.45] | 9.33 [9.08, 9.35] | 8 30 62 | 7.4e-07 | 0.76 |
| par3d_term_time 32 1e-03 smooth | span-two | R | 3 | 0 | 0.91 [0.89, 0.91] | 4.04 [3.92, 4.04] | 7.45 [7.22, 7.46] | 6 26 46 | 8.6e-07 | 0.74 |
| par3d_term_time 32 1e-03 smooth | newton | N | 3 | 0 | 2.93 [2.84, 2.94] | 22.7 [21.8, 22.7] | 29.7 [28.5, 29.7] | 16 153 202 | 6.4e-08 | 0.48 |
| par3d_term_time 32 1e-03 smooth | newton-two-a | P | 3 | 0 | 2.73 [2.67, 2.75] | 12.3 [11.9, 12.3] | 15.5 [14.9, 15.5] | 12 65 82 | 4.7e-07 | 0.48 |
| par3d_term_time 32 1e-03 smooth | newton-two-b | P | 3 | 0 | 3.08 [2.99, 3.08] | 7.06 [6.82, 7.08] | 13.2 [12.7, 13.2] | 14 37 70 | 9.8e-09 | 0.48 |
| par3d_term_time 32 1e-03 smooth | schur-prox | N | 3 | 0 | 1.96 [1.90, 1.96] | 3.82 [3.68, 3.87] | 6.48 [6.22, 6.57] | 174 183 197 | 2.5e-07 | 0.63 |
| par3d_term_time 64 1e-03 smooth | span | S | 1 | 0 | 18.2 [18.2, 18.2] | 115 [115, 115] | 222 [222, 222] | 6 38 72 | 9.8e-07 | 8.10 |
| par3d_term_time 64 1e-03 smooth | span-alt | Q | 3 | 0 | 18.6 [18.3, 18.6] | 76.3 [74.9, 76.5] | 156 [153, 156] | 6 24 48 | 8.7e-07 | 8.34 |
| par3d_term_time 64 1e-03 smooth | span-two | R | 3 | 0 | 19.1 [18.9, 19.1] | 65.5 [64.7, 65.7] | 114 [113, 115] | 6 20 34 | 6.1e-07 | 6.38 |
| par3d_term_time 64 1e-03 smooth | newton-two-a | P | 3 | 0 | 37.3 [37.0, 37.3] | 85.1 [83.8, 85.1] | 176 [173, 177] | 8 21 44 | 8.2e-07 | 4.30 |
| par3d_term_time 64 1e-03 smooth | newton-two-b | P | 3 | 0 | 49.7 [49.5, 49.7] | 49.7 [49.5, 49.7] | 141 [140, 141] | 10 10 33 | 1.2e-08 | 4.30 |
| par3d_term_time 64 1e-03 smooth | schur-prox | N | 3 | 0 | 66.0 [64.8, 67.2] | 199 [195, 203] | 604 [596, 615] | 220 259 382 | 8.1e-07 | 6.74 |
| par3d_term_time 16 1e-04 smooth | span | S | 3 | 0 | 0.21 [0.21, 0.21] | 0.72 [0.71, 0.72] | 1.18 [1.17, 1.18] | 34 114 188 | 8.4e-07 | 0.25 |
| par3d_term_time 16 1e-04 smooth | span-alt | Q | 3 | 0 | 0.17 [0.17, 0.17] | 0.60 [0.60, 0.60] | 0.99 [0.98, 0.99] | 26 92 152 | 9.4e-07 | 0.25 |
| par3d_term_time 16 1e-04 smooth | span-two | R | 3 | 0 | 0.15 [0.15, 0.15] | 0.55 [0.55, 0.55] | 0.90 [0.89, 0.90] | 22 82 134 | 9.8e-07 | 0.25 |
| par3d_term_time 16 1e-04 smooth | newton | N | 3 | 0 | 3.86 [3.85, 3.86] | 4.56 [4.55, 4.56] | 5.11 [5.10, 5.11] | 646 768 863 | 1.6e-07 | 0.23 |
| par3d_term_time 16 1e-04 smooth | newton-two-a | P | 3 | 0 | 4.42 [4.42, 4.44] | 5.62 [5.61, 5.63] | 6.20 [6.19, 6.22] | 587 752 833 | 6.6e-09 | 0.23 |
| par3d_term_time 16 1e-04 smooth | newton-two-b | P | 3 | 0 | 4.67 [4.67, 4.68] | 5.36 [5.36, 5.37] | 6.24 [6.23, 6.25] | 628 727 854 | 6.2e-11 | 0.22 |
| par3d_term_time 16 1e-04 smooth | schur-prox | N | 3 | 0 | 2.47 [2.46, 2.47] | 2.58 [2.58, 2.59] | 2.87 [2.87, 2.88] | 871 883 913 | 8.9e-07 | 0.23 |
| par3d_term_time 32 1e-04 smooth | span | S | 3 | 0 | 4.10 [3.96, 4.11] | 17.6 [16.9, 17.6] | 33.5 [32.3, 33.7] | 28 118 224 | 9.1e-07 | 0.75 |
| par3d_term_time 32 1e-04 smooth | span-alt | Q | 3 | 0 | 3.28 [3.21, 3.34] | 13.3 [13.1, 13.6] | 27.2 [26.6, 27.5] | 22 88 178 | 9.7e-07 | 0.77 |
| par3d_term_time 32 1e-04 smooth | span-two | R | 3 | 0 | 2.52 [2.42, 2.52] | 11.4 [11.1, 11.4] | 23.3 [22.7, 23.5] | 16 72 148 | 8.9e-07 | 0.75 |
| par3d_term_time 32 1e-04 smooth | newton | N | 3 | 0 | 82.6 [79.3, 83.3] | 96.7 [93.0, 97.7] | 117 [112, 118] | 564 663 802 | 7.2e-07 | 0.48 |
| par3d_term_time 32 1e-04 smooth | newton-two-a | P | 3 | 0 | 47.3 [46.0, 48.1] | 90.8 [88.3, 92.4] | 111 [109, 114] | 230 445 547 | 4.6e-08 | 0.49 |
| par3d_term_time 32 1e-04 smooth | newton-two-b | P | 3 | 0 | 75.5 [74.6, 77.3] | 83.3 [82.3, 85.2] | 115 [112, 116] | 380 419 569 | 4.6e-08 | 0.48 |
| par3d_term_time 32 1e-04 smooth | schur-prox | N | 3 | 0 | 8.82 [8.45, 8.88] | 11.8 [11.3, 12.0] | 20.6 [19.8, 21.3] | 920 935 980 | 9.1e-07 | 0.64 |
| par3d_term_time 64 1e-04 smooth | span | S | 1 | 0 | 50.6 [50.6, 50.6] | 343 [343, 343] | 676 [676, 676] | 16 110 216 | 9.4e-07 | 8.19 |
| par3d_term_time 64 1e-04 smooth | span-alt | Q | 3 | 0 | 46.3 [45.4, 46.4] | 251 [247, 252] | 546 [537, 546] | 14 76 164 | 9.5e-07 | 8.51 |
| par3d_term_time 64 1e-04 smooth | span-two | R | 3 | 0 | 50.0 [49.4, 50.0] | 215 [213, 216] | 411 [409, 412] | 14 58 110 | 8.8e-07 | 8.26 |
| par3d_term_time 64 1e-04 smooth | newton-two-a | P | 3 | 0 | 420 [420, 426] | 739 [739, 747] | 1217 [1217, 1229] | 80 148 245 | 4.9e-08 | 4.30 |
| par3d_term_time 64 1e-04 smooth | newton-two-b | P | 3 | 0 | 606 [603, 613] | 876 [873, 882] | 1339 [1335, 1342] | 106 174 274 | 1.2e-07 | 4.30 |
| par3d_term_time 64 1e-04 smooth | schur-prox | N | 3 | 0 | 64.6 [64.4, 65.1] | 402 [402, 406] | 679 [677, 686] | 969 1066 1148 | 8.4e-07 | 6.74 |
| par3d_cyl 16 1e-03 smooth | span | S | 3 | 0 | 0.06 [0.06, 0.06] | 0.11 [0.11, 0.11] | 0.16 [0.16, 0.16] | 12 24 34 | 8.8e-07 | 0.25 |
| par3d_cyl 16 1e-03 smooth | span-alt | Q | 3 | 0 | 0.06 [0.06, 0.06] | 0.12 [0.11, 0.12] | 0.18 [0.18, 0.18] | 12 22 34 | 5.6e-07 | 0.25 |
| par3d_cyl 16 1e-03 smooth | span-two | R | 3 | 0 | 0.06 [0.06, 0.07] | 0.11 [0.11, 0.12] | 0.17 [0.17, 0.17] | 12 20 30 | 5.1e-07 | 0.25 |
| par3d_cyl 16 1e-03 smooth | newton | N | 3 | 0 | 0.14 [0.13, 0.14] | 0.27 [0.27, 0.28] | 0.36 [0.35, 0.36] | 32 68 89 | 6.4e-08 | 0.22 |
| par3d_cyl 16 1e-03 smooth | newton-two-a | P | 3 | 0 | 0.15 [0.15, 0.15] | 0.21 [0.21, 0.21] | 0.29 [0.29, 0.29] | 28 40 55 | 5.4e-08 | 0.22 |
| par3d_cyl 16 1e-03 smooth | newton-two-b | P | 3 | 0 | 0.19 [0.19, 0.19] | 0.26 [0.26, 0.26] | 0.26 [0.26, 0.26] | 34 47 47 | 5.7e-07 | 0.22 |
| par3d_cyl 16 1e-03 smooth | schur-a | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.05 [0.05, 0.05] | 0.06 [0.06, 0.06] | 40 43 47 | 4.6e-09 | 0.23 |
| par3d_cyl 16 1e-03 smooth | schur-b | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.06 [0.06, 0.06] | 52 56 56 | 7.4e-08 | 0.23 |
| par3d_cyl 16 1e-03 smooth | schur-path | N | 3 | 0 | 0.13 [0.13, 0.13] | 0.14 [0.14, 0.14] | 0.15 [0.15, 0.15] | 82 85 88 | 2.3e-07 | 0.23 |
| par3d_cyl 32 1e-03 smooth | span | S | 3 | 0 | 0.93 [0.92, 0.93] | 1.92 [1.89, 1.92] | 3.30 [3.25, 3.32] | 10 20 34 | 6.0e-07 | 0.78 |
| par3d_cyl 32 1e-03 smooth | span-alt | Q | 3 | 0 | 0.81 [0.81, 0.82] | 1.67 [1.66, 1.68] | 2.75 [2.73, 2.78] | 8 16 26 | 9.2e-07 | 0.74 |
| par3d_cyl 32 1e-03 smooth | span-two | R | 3 | 0 | 1.08 [1.07, 1.10] | 1.80 [1.77, 1.82] | 2.29 [2.27, 2.33] | 10 16 20 | 7.5e-07 | 0.69 |
| par3d_cyl 32 1e-03 smooth | newton | N | 3 | 0 | 2.09 [2.05, 2.11] | 3.73 [3.66, 3.76] | 6.39 [6.29, 6.43] | 23 42 73 | 2.3e-08 | 0.42 |
| par3d_cyl 32 1e-03 smooth | newton-two-a | P | 3 | 0 | 1.68 [1.66, 1.69] | 2.43 [2.40, 2.44] | 3.66 [3.61, 3.68] | 15 22 33 | 9.6e-09 | 0.44 |
| par3d_cyl 32 1e-03 smooth | newton-two-b | P | 3 | 0 | 1.73 [1.72, 1.74] | 2.70 [2.68, 2.71] | 3.89 [3.86, 3.91] | 15 24 35 | 7.7e-09 | 0.44 |
| par3d_cyl 32 1e-03 smooth | schur-a | N | 3 | 0 | 0.81 [0.80, 0.82] | 0.81 [0.80, 0.82] | 1.48 [1.48, 1.51] | 57 57 68 | 2.6e-09 | 0.50 |
| par3d_cyl 32 1e-03 smooth | schur-b | N | 3 | 0 | 0.92 [0.91, 0.93] | 0.92 [0.91, 0.93] | 1.49 [1.47, 1.50] | 75 75 85 | 2.3e-09 | 0.50 |
| par3d_cyl 32 1e-03 smooth | schur-path | N | 3 | 0 | 4.60 [4.55, 4.66] | 5.06 [5.00, 5.13] | 5.53 [5.46, 5.61] | 159 167 175 | 1.8e-08 | 0.52 |
| par3d_cyl 64 1e-03 smooth | span | S | 1 | 0 | 19.9 [19.9, 19.9] | 35.7 [35.7, 35.7] | 65.3 [65.3, 65.3] | 10 18 32 | 5.7e-07 | 8.87 |
| par3d_cyl 64 1e-03 smooth | span-alt | Q | 3 | 0 | 12.3 [12.0, 12.3] | 27.1 [26.4, 27.2] | 36.5 [35.7, 36.7] | 6 12 16 | 7.4e-07 | 6.47 |
| par3d_cyl 64 1e-03 smooth | span-two | R | 3 | 0 | 18.5 [18.1, 18.5] | 29.1 [28.4, 29.1] | 34.3 [33.5, 34.3] | 8 12 14 | 4.7e-07 | 5.91 |
| par3d_cyl 64 1e-03 smooth | newton-two-a | P | 3 | 0 | 28.1 [27.5, 28.2] | 28.1 [27.5, 28.2] | 50.4 [49.3, 50.4] | 11 11 20 | 3.6e-09 | 3.79 |
| par3d_cyl 64 1e-03 smooth | newton-two-b | P | 3 | 0 | 29.2 [28.6, 29.2] | 46.1 [45.1, 46.2] | 63.1 [61.8, 63.2] | 11 18 25 | 2.6e-09 | 3.79 |
| par3d_cyl 64 1e-03 smooth | schur-a | N | 1 | 0 | 32.6 [32.6, 32.6] | 32.6 [32.6, 32.6] | 72.0 [72.0, 72.0] | 94 94 131 | 5.5e-08 | 4.62 |
| par3d_cyl 64 1e-03 smooth | schur-b | N | 1 | 0 | 54.9 [54.9, 54.9] | 54.9 [54.9, 54.9] | 75.8 [75.8, 75.8] | 133 133 152 | 2.3e-08 | 4.62 |
| par3d_cyl 64 1e-03 smooth | schur-path | N | 3 | 0 | 316 [316, 317] | 333 [332, 333] | 391 [390, 391] | 448 462 515 | 3.0e-09 | 4.70 |
| par3d_cyl 16 1e-04 smooth | span | S | 3 | 0 | 0.13 [0.13, 0.13] | 0.37 [0.36, 0.37] | 0.61 [0.60, 0.61] | 24 68 114 | 8.3e-07 | 0.27 |
| par3d_cyl 16 1e-04 smooth | span-alt | Q | 3 | 0 | 0.13 [0.12, 0.13] | 0.41 [0.41, 0.42] | 0.63 [0.62, 0.64] | 22 68 104 | 8.1e-07 | 0.27 |
| par3d_cyl 16 1e-04 smooth | span-two | R | 3 | 0 | 0.11 [0.11, 0.11] | 0.40 [0.40, 0.40] | 0.61 [0.61, 0.61] | 18 58 88 | 8.8e-07 | 0.28 |
| par3d_cyl 16 1e-04 smooth | newton | N | 3 | 0 | 1.05 [1.05, 1.06] | 1.65 [1.64, 1.65] | 2.23 [2.22, 2.24] | 262 414 563 | 9.0e-08 | 0.22 |
| par3d_cyl 16 1e-04 smooth | newton-two-a | P | 3 | 0 | 1.06 [1.05, 1.09] | 1.48 [1.46, 1.52] | 1.98 [1.96, 2.04] | 176 243 325 | 7.9e-09 | 0.22 |
| par3d_cyl 16 1e-04 smooth | newton-two-b | P | 3 | 0 | 1.65 [1.63, 1.66] | 2.56 [2.53, 2.57] | 2.56 [2.53, 2.57] | 268 412 412 | 9.5e-07 | 0.22 |
| par3d_cyl 16 1e-04 smooth | schur-a | N | 3 | 0 | 0.08 [0.08, 0.08] | 0.14 [0.14, 0.14] | 0.15 [0.15, 0.15] | 78 92 98 | 2.5e-10 | 0.23 |
| par3d_cyl 16 1e-04 smooth | schur-b | N | 3 | 0 | 0.09 [0.09, 0.09] | 0.19 [0.19, 0.19] | 0.21 [0.21, 0.21] | 94 123 130 | 2.7e-08 | 0.23 |
| par3d_cyl 16 1e-04 smooth | schur-path | N | 3 | 0 | 0.18 [0.18, 0.19] | 0.22 [0.22, 0.22] | 0.23 [0.23, 0.23] | 121 129 133 | 1.3e-08 | 0.23 |
| par3d_cyl 32 1e-04 smooth | span | S | 3 | 0 | 1.85 [1.84, 1.85] | 6.11 [6.10, 6.11] | 11.4 [11.4, 11.5] | 18 54 100 | 8.9e-07 | 1.07 |
| par3d_cyl 32 1e-04 smooth | span-alt | Q | 3 | 0 | 1.86 [1.83, 1.86] | 6.72 [6.66, 6.74] | 10.7 [10.6, 10.7] | 16 52 80 | 9.5e-07 | 1.11 |
| par3d_cyl 32 1e-04 smooth | span-two | R | 3 | 0 | 1.76 [1.76, 1.77] | 5.92 [5.91, 5.96] | 8.74 [8.72, 8.80] | 14 42 62 | 9.0e-07 | 1.07 |
| par3d_cyl 32 1e-04 smooth | newton | N | 3 | 0 | 15.9 [15.8, 16.2] | 27.4 [27.0, 27.8] | 39.4 [38.8, 40.1] | 177 310 451 | 1.7e-07 | 0.42 |
| par3d_cyl 32 1e-04 smooth | newton-two-a | P | 3 | 0 | 11.1 [11.0, 11.3] | 17.3 [17.0, 17.6] | 20.3 [20.0, 20.6] | 79 124 145 | 6.3e-07 | 0.45 |
| par3d_cyl 32 1e-04 smooth | newton-two-b | P | 3 | 0 | 13.1 [13.1, 13.4] | 21.3 [21.3, 21.8] | 27.6 [27.5, 28.2] | 94 153 199 | 1.2e-08 | 0.44 |
| par3d_cyl 32 1e-04 smooth | schur-a | N | 3 | 0 | 0.96 [0.96, 0.97] | 1.53 [1.53, 1.56] | 2.16 [2.15, 2.20] | 108 117 127 | 5.3e-08 | 0.51 |
| par3d_cyl 32 1e-04 smooth | schur-b | N | 3 | 0 | 0.95 [0.95, 0.96] | 1.63 [1.63, 1.66] | 1.95 [1.94, 1.98] | 140 151 156 | 4.9e-07 | 0.50 |
| par3d_cyl 32 1e-04 smooth | schur-path | N | 3 | 0 | 4.29 [4.24, 4.34] | 4.55 [4.50, 4.61] | 5.11 [5.06, 5.19] | 193 197 207 | 4.5e-09 | 0.52 |
| par3d_cyl 64 1e-04 smooth | span | S | 1 | 0 | 39.4 [39.4, 39.4] | 134 [134, 134] | 236 [236, 236] | 18 56 98 | 9.9e-07 | 13.48 |
| par3d_cyl 64 1e-04 smooth | span-alt | Q | 3 | 0 | 34.9 [34.3, 35.1] | 99.7 [97.9, 100] | 153 [151, 154] | 14 36 54 | 6.3e-07 | 14.16 |
| par3d_cyl 64 1e-04 smooth | span-two | R | 3 | 0 | 34.1 [33.5, 34.1] | 77.7 [76.1, 77.7] | 121 [118, 121] | 12 26 40 | 7.3e-07 | 11.11 |
| par3d_cyl 64 1e-04 smooth | newton-two-a | P | 3 | 0 | 142 [141, 142] | 201 [201, 201] | 265 [264, 265] | 47 67 89 | 1.9e-08 | 3.76 |
| par3d_cyl 64 1e-04 smooth | newton-two-b | P | 3 | 0 | 177 [177, 179] | 239 [238, 242] | 288 [287, 292] | 59 81 98 | 3.9e-09 | 3.80 |
| par3d_cyl 64 1e-04 smooth | schur-a | N | 1 | 0 | 32.8 [32.8, 32.8] | 58.4 [58.4, 58.4] | 98.0 [98.0, 98.0] | 152 175 210 | 2.7e-08 | 4.57 |
| par3d_cyl 64 1e-04 smooth | schur-b | N | 1 | 0 | 54.3 [54.3, 54.3] | 66.1 [66.1, 66.1] | 81.0 [81.0, 81.0] | 211 221 234 | 2.9e-07 | 4.62 |
| par3d_cyl 64 1e-04 smooth | schur-path | N | 3 | 0 | 266 [262, 270] | 282 [278, 286] | 314 [310, 318] | 438 452 481 | 2.5e-08 | 4.75 |
| par3d_cyl_time 16 1e-03 smooth | span | S | 3 | 0 | 0.10 [0.10, 0.10] | 0.20 [0.19, 0.20] | 0.32 [0.31, 0.32] | 14 28 44 | 7.5e-07 | 0.28 |
| par3d_cyl_time 16 1e-03 smooth | span-alt | Q | 3 | 0 | 0.09 [0.09, 0.09] | 0.21 [0.21, 0.21] | 0.29 [0.29, 0.29] | 12 28 38 | 7.6e-07 | 0.27 |
| par3d_cyl_time 16 1e-03 smooth | span-two | R | 3 | 0 | 0.09 [0.09, 0.10] | 0.19 [0.19, 0.20] | 0.27 [0.27, 0.28] | 12 24 34 | 5.1e-07 | 0.26 |
| par3d_cyl_time 16 1e-03 smooth | newton | N | 3 | 0 | 0.34 [0.34, 0.34] | 0.67 [0.67, 0.67] | 0.85 [0.85, 0.85] | 53 108 137 | 7.8e-10 | 0.23 |
| par3d_cyl_time 16 1e-03 smooth | newton-two-a | P | 3 | 0 | 0.28 [0.28, 0.28] | 0.43 [0.43, 0.43] | 0.53 [0.53, 0.53] | 35 55 68 | 1.2e-07 | 0.23 |
| par3d_cyl_time 16 1e-03 smooth | newton-two-b | P | 3 | 0 | 0.41 [0.41, 0.41] | 0.51 [0.51, 0.51] | 0.62 [0.62, 0.62] | 51 64 79 | 5.5e-07 | 0.23 |
| par3d_cyl_time 16 1e-03 smooth | schur-a | N | 3 | 0 | 0.04 [0.04, 0.04] | 0.06 [0.06, 0.06] | 0.09 [0.09, 0.09] | 46 52 60 | 1.9e-09 | 0.23 |
| par3d_cyl_time 16 1e-03 smooth | schur-b | N | 3 | 0 | 0.05 [0.05, 0.05] | 0.07 [0.07, 0.07] | 0.08 [0.08, 0.08] | 61 66 71 | 3.5e-09 | 0.23 |
| par3d_cyl_time 16 1e-03 smooth | schur-path | N | 3 | 0 | 0.16 [0.16, 0.16] | 0.18 [0.18, 0.19] | 0.18 [0.18, 0.19] | 100 107 107 | 7.3e-07 | 0.23 |
| par3d_cyl_time 32 1e-03 smooth | span | S | 3 | 0 | 1.96 [1.95, 1.99] | 3.98 [3.95, 4.03] | 6.79 [6.74, 6.88] | 12 24 40 | 5.9e-07 | 1.03 |
| par3d_cyl_time 32 1e-03 smooth | span-alt | Q | 3 | 0 | 1.39 [1.39, 1.41] | 3.56 [3.55, 3.61] | 5.03 [5.02, 5.11] | 8 20 28 | 8.7e-07 | 0.88 |
| par3d_cyl_time 32 1e-03 smooth | span-two | R | 3 | 0 | 1.82 [1.82, 1.84] | 2.97 [2.97, 3.00] | 4.54 [4.54, 4.59] | 10 16 24 | 3.2e-07 | 0.83 |
| par3d_cyl_time 32 1e-03 smooth | newton | N | 3 | 0 | 4.35 [4.31, 4.48] | 11.6 [11.6, 12.0] | 16.7 [16.4, 17.1] | 27 75 108 | 2.8e-09 | 0.57 |
| par3d_cyl_time 32 1e-03 smooth | newton-two-a | P | 3 | 0 | 2.58 [2.52, 2.60] | 3.87 [3.78, 3.89] | 5.93 [5.79, 5.97] | 13 20 31 | 2.0e-08 | 0.58 |
| par3d_cyl_time 32 1e-03 smooth | newton-two-b | P | 3 | 0 | 4.82 [4.67, 4.83] | 4.82 [4.67, 4.83] | 7.25 [7.01, 7.25] | 24 24 37 | 2.2e-07 | 0.58 |
| par3d_cyl_time 32 1e-03 smooth | schur-a | N | 3 | 0 | 1.15 [1.08, 1.17] | 1.15 [1.08, 1.17] | 1.66 [1.54, 1.67] | 73 73 80 | 2.0e-07 | 0.62 |
| par3d_cyl_time 32 1e-03 smooth | schur-b | N | 3 | 0 | 0.58 [0.54, 0.61] | 1.37 [1.27, 1.45] | 1.97 [1.83, 2.09] | 76 88 97 | 2.0e-08 | 0.62 |
| par3d_cyl_time 32 1e-03 smooth | schur-path | N | 3 | 0 | 6.59 [6.36, 6.90] | 6.59 [6.36, 6.90] | 7.09 [6.86, 7.46] | 203 203 211 | 4.1e-07 | 0.63 |
| par3d_cyl_time 64 1e-03 smooth | span | S | 1 | 0 | 28.7 [28.7, 28.7] | 71.2 [71.2, 71.2] | 130 [130, 130] | 8 20 36 | 8.8e-07 | 12.90 |
| par3d_cyl_time 64 1e-03 smooth | span-alt | Q | 3 | 0 | 30.4 [30.1, 31.2] | 61.7 [61.0, 63.4] | 94.5 [93.4, 97.3] | 8 16 24 | 7.0e-07 | 10.01 |
| par3d_cyl_time 64 1e-03 smooth | span-two | R | 3 | 0 | 31.7 [31.3, 32.6] | 48.9 [48.2, 50.2] | 65.8 [64.8, 67.6] | 8 12 16 | 1.1e-07 | 8.36 |
| par3d_cyl_time 64 1e-03 smooth | newton-two-a | P | 3 | 0 | 48.1 [47.2, 49.2] | 76.9 [75.4, 78.6] | 76.9 [75.4, 78.6] | 11 18 18 | 2.9e-07 | 5.87 |
| par3d_cyl_time 64 1e-03 smooth | newton-two-b | P | 3 | 0 | 49.4 [48.5, 50.7] | 77.6 [76.1, 79.7] | 106 [103, 108] | 11 18 25 | 1.3e-09 | 5.84 |
| par3d_cyl_time 64 1e-03 smooth | schur-a | N | 1 | 0 | 55.0 [55.0, 55.0] | 55.0 [55.0, 55.0] | 120 [120, 120] | 125 125 169 | 2.6e-08 | 6.62 |
| par3d_cyl_time 64 1e-03 smooth | schur-b | N | 1 | 0 | 96.5 [96.5, 96.5] | 96.5 [96.5, 96.5] | 135 [135, 135] | 160 160 186 | 1.6e-08 | 6.55 |
| par3d_cyl_time 64 1e-03 smooth | schur-path | N | 3 | 0 | 585 [581, 602] | 628 [623, 646] | 683 [678, 703] | 597 625 662 | 2.7e-08 | 6.66 |
| par3d_cyl_time 16 1e-04 smooth | span | S | 3 | 0 | 0.18 [0.18, 0.18] | 0.50 [0.49, 0.50] | 0.84 [0.84, 0.85] | 24 66 112 | 9.6e-07 | 0.28 |
| par3d_cyl_time 16 1e-04 smooth | span-alt | Q | 3 | 0 | 0.17 [0.17, 0.17] | 0.53 [0.52, 0.53] | 0.87 [0.86, 0.88] | 20 64 106 | 9.9e-07 | 0.28 |
| par3d_cyl_time 16 1e-04 smooth | span-two | R | 3 | 0 | 0.16 [0.15, 0.16] | 0.53 [0.52, 0.53] | 0.83 [0.82, 0.84] | 18 58 90 | 1.0e-06 | 0.28 |
| par3d_cyl_time 16 1e-04 smooth | newton | N | 3 | 0 | 2.11 [2.11, 2.12] | 3.28 [3.27, 3.29] | 3.89 [3.89, 3.91] | 334 525 627 | 1.7e-07 | 0.23 |
| par3d_cyl_time 16 1e-04 smooth | newton-two-a | P | 3 | 0 | 1.95 [1.94, 1.95] | 3.27 [3.26, 3.27] | 3.72 [3.71, 3.72] | 222 375 427 | 9.8e-07 | 0.23 |
| par3d_cyl_time 16 1e-04 smooth | newton-two-b | P | 3 | 0 | 3.19 [3.19, 3.21] | 4.68 [4.67, 4.70] | 5.42 [5.41, 5.44] | 361 531 617 | 2.0e-07 | 0.23 |
| par3d_cyl_time 16 1e-04 smooth | schur-a | N | 3 | 0 | 0.11 [0.11, 0.11] | 0.18 [0.18, 0.18] | 0.21 [0.21, 0.21] | 98 117 127 | 2.7e-09 | 0.23 |
| par3d_cyl_time 16 1e-04 smooth | schur-b | N | 3 | 0 | 0.12 [0.12, 0.12] | 0.23 [0.23, 0.23] | 0.27 [0.27, 0.27] | 132 166 179 | 7.2e-08 | 0.23 |
| par3d_cyl_time 16 1e-04 smooth | schur-path | N | 3 | 0 | 0.26 [0.26, 0.26] | 0.27 [0.27, 0.27] | 0.29 [0.29, 0.29] | 159 164 168 | 7.1e-07 | 0.23 |
| par3d_cyl_time 32 1e-04 smooth | span | S | 3 | 0 | 3.48 [3.47, 3.53] | 9.79 [9.76, 9.93] | 18.5 [18.5, 18.9] | 20 54 102 | 8.4e-07 | 1.20 |
| par3d_cyl_time 32 1e-04 smooth | span-alt | Q | 3 | 0 | 3.02 [3.01, 3.07] | 10.4 [10.4, 10.5] | 17.1 [17.1, 17.3] | 16 52 84 | 9.1e-07 | 1.24 |
| par3d_cyl_time 32 1e-04 smooth | span-two | R | 3 | 0 | 2.81 [2.81, 2.87] | 8.66 [8.64, 8.79] | 13.3 [13.3, 13.5] | 14 40 60 | 9.0e-07 | 1.20 |
| par3d_cyl_time 32 1e-04 smooth | newton | N | 3 | 0 | 39.9 [39.6, 41.3] | 66.5 [66.0, 69.0] | 87.7 [87.1, 91.0] | 255 431 572 | 7.8e-07 | 0.56 |
| par3d_cyl_time 32 1e-04 smooth | newton-two-a | P | 3 | 0 | 21.8 [21.6, 22.3] | 30.6 [30.4, 31.3] | 47.1 [46.9, 48.3] | 95 134 207 | 2.1e-07 | 0.59 |
| par3d_cyl_time 32 1e-04 smooth | newton-two-b | P | 3 | 0 | 39.5 [39.5, 40.7] | 58.8 [58.7, 60.5] | 79.1 [79.0, 81.5] | 171 257 349 | 1.8e-08 | 0.58 |
| par3d_cyl_time 32 1e-04 smooth | schur-a | N | 3 | 0 | 0.97 [0.96, 1.02] | 1.81 [1.78, 1.94] | 2.50 [2.47, 2.73] | 136 147 157 | 6.6e-07 | 0.63 |
| par3d_cyl_time 32 1e-04 smooth | schur-b | N | 3 | 0 | 1.24 [1.23, 1.30] | 2.63 [2.63, 2.82] | 3.59 [3.58, 3.86] | 192 214 229 | 4.7e-07 | 0.63 |
| par3d_cyl_time 32 1e-04 smooth | schur-path | N | 3 | 0 | 5.66 [5.42, 5.90] | 6.68 [6.38, 6.96] | 7.20 [6.88, 7.52] | 242 254 262 | 7.5e-08 | 0.64 |
| par3d_cyl_time 64 1e-04 smooth | span | S | 1 | 0 | 59.4 [59.4, 59.4] | 200 [200, 200] | 372 [372, 372] | 16 52 96 | 9.3e-07 | 15.57 |
| par3d_cyl_time 64 1e-04 smooth | span-alt | Q | 3 | 0 | 57.2 [56.5, 59.2] | 155 [152, 160] | 262 [257, 270] | 14 36 60 | 7.0e-07 | 16.19 |
| par3d_cyl_time 64 1e-04 smooth | span-two | R | 3 | 0 | 53.3 [52.7, 54.8] | 119 [118, 123] | 178 [176, 183] | 12 26 38 | 8.4e-07 | 13.11 |
| par3d_cyl_time 64 1e-04 smooth | newton-two-a | P | 3 | 0 | 200 [200, 205] | 380 [378, 389] | 442 [441, 453] | 38 76 89 | 2.6e-07 | 5.87 |
| par3d_cyl_time 64 1e-04 smooth | newton-two-b | P | 3 | 0 | 341 [336, 348] | 514 [508, 524] | 627 [619, 637] | 65 102 126 | 8.3e-07 | 5.87 |
| par3d_cyl_time 64 1e-04 smooth | schur-a | N | 1 | 0 | 54.4 [54.4, 54.4] | 84.2 [84.2, 84.2] | 139 [139, 139] | 199 218 253 | 2.2e-07 | 6.61 |
| par3d_cyl_time 64 1e-04 smooth | schur-b | N | 1 | 0 | 105 [105, 105] | 117 [117, 117] | 143 [143, 143] | 301 308 325 | 1.2e-07 | 6.55 |
| par3d_cyl_time 64 1e-04 smooth | schur-path | N | 3 | 0 | 423 [419, 429] | 449 [445, 454] | 516 [512, 523] | 537 552 596 | 1.3e-08 | 6.68 |
