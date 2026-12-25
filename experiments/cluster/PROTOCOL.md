# Runs on the cluster: what is measured, fixed before the first run

This is the plan that was used, with the dates of all changes. For this archive only references to internal notes were removed.

Written on 23 December 2026. Before that date the programs ran on grids up to 16^3 x 16 only to find mistakes, and a few times on 32^3 x 32 to estimate the
duration of the jobs. These few runs (single, on a busy computer) showed for the gap 1e-6: `par3d_term`, mu = 1e-3: 5.2 s for `span-alt`, 5.6 s for `newton-two-a`;
`par3d_cyl_time`, mu = 1e-4: 24 s for `span-alt`, 11 s for `schur-path`. mu = 1e-5 was dropped because the reference values took too long. Changes after the first cluster run are listed at the end of this file with the reason.

## Why

1. The times in the paper come from one or two runs per method; repeated runs differ by up to 23 %. An internal review of the paper asked for five passes on a machine
   without other work, median and spread.
2. In the present tests a time step takes a few milliseconds, so that dense linear algebra is a large part of the work and a small number of PDE solves
   does not show in the time. The review asked for problems with expensive solves: three dimensions, coefficients that depend on time.

## Job `table` (one process, one thread)

The sixteen problems of the table in the paper: five passes on their grids; the two-dimensional ones also on the next coarser and the next finer grid,
three passes each. Programs: `experiments/fem_newton/headtohead.py`, `twolevel.py`.

## Job `large3d`

Heat equation on the unit cube, implicit Euler, grids 16^3 x 16, 32^3 x 32 and 64^3 x 64 (16 million unknown controls), three passes each. Four classes,
all four are reported:

| name | observation | diffusion | expectation before the runs |
|---|---|---|---|
| `par3d_term` | final state | constant | open; the first run suggests a tie |
| `par3d_term_time` | final state | depends on time, every step has its own matrix | the same |
| `par3d_cyl` | whole cylinder | constant | Newton's method on the Schur complement wins clearly (it did on 16^3 and 24^3) |
| `par3d_cyl_time` | whole cylinder | depends on time | the same |

mu = 1e-3 and 1e-4 (as in the rows of the paper with final observation), smooth target, relative gaps 1e-2, 1e-4, 1e-6. One thread.

**Our method** is `span-alt` in all classes: two-level direction in every other step, 10 Ritz vectors, nested start. The guarantee holds for it. `span`
(residuals only) and `span-two` (no guarantee) are reported as well but are not "our method" in statements about who is faster.

**Newton's method** is the best variant for each problem and each tolerance, chosen after the runs: reduced Newton-CG without and with the two-level
preconditioner (two forcing terms), Newton-PCG on the Schur complement (three settings, or the proximal variant for the final observation). This choice favours Newton.

The reduced Newton methods and SpanCut use the same PDE solver: conjugate gradients with an incomplete factorisation, relative residual 1e-8, and 1e-4 inside
the preconditioner. SpanCut is charged for its certified gap, Newton for the true gap, computed off the clock from a reference value that is
certified to 1e-7 or better.

## What will be reported

Median, smallest and largest time over the passes, products, peak memory, for all classes, all mu and all grids, also where our method loses or does not
reach the gap within the time limit (60, 300 and 2400 s on the three grids). "Faster" means a quotient of medians above 1.2.

## What would change the paper

* `span-alt` faster than the best Newton variant for `par3d_term` or `par3d_term_time` on the finest grid: goes into the main text as the example with expensive solves.
* Otherwise: the main text says that the advantage in products does not lead to shorter times in three dimensions either.

## Changes after the first run

23 December 2026, after the short test (one run per method on 16^3 x 16, not used as a measurement) and before the first run of the two jobs:

* The jobs no longer ask for a whole node. The cluster has four nodes and all were partly in use; a whole node for one process might never have become free
  and would have blocked 128 processors. The jobs now use two cores of the node `hpcc03` (Intel Xeon 6530P), always the same one, because the other nodes may
  have another processor. The times are therefore not from a computer without other work, and the paper must say so.
* To see the disturbance, `drive.py` times a short fixed computation on the same core before every task (`speed.txt`). A run counts as disturbed if one of its two
  numbers (memory, arithmetic) before the run or before the next task is more than 1.25 times the median of the job. All runs are kept; the medians are
  reported with all runs, and it is stated whether a comparison changes when the disturbed runs are left out.
* Three passes instead of two on 64^3 x 64, because a median of two runs means little.

23 December 2026, before any result of the long jobs was seen: a third job, `application`. It repeats the source identification of the paper (128^2 cells,
128 time steps, four data sets) with all methods of the table, three passes. For observation in the whole domain it adds Newton's method on the Schur
complement, which the table of the paper does not contain. That method had been tried once, on another computer, with one approximate sweep per block (136 s, against 40 to
82 s for the others) and with the slow version of the matrix products; now also with four sweeps and with exact block solves. The table will contain
the best of its variants. If it is the fastest method for this task, the text says so.

Also fixed on 23 December 2026 before any result of the long jobs was seen, because the text above was not precise enough (`summarise.py` follows it):

* "Faster" and "slower" mean a quotient of medians above 1.2 or below 1/1.2; everything between is a tie. This replaces the counts of the earlier version of the paper, which used 1.
* The statement about three dimensions is decided by the gap 1e-6 on the finest grid: `span-alt` is called faster for a class only if this holds for both values of mu.
  If it holds for one of them, the text says so with the value.
* Runs that failed or were stopped are listed and not used in the median. If no run of a method reaches the gap, the method counts as not reaching it.
* The window without Ritz vectors (`w10 t0`) counts as our method: the theorem on limited memory with q = 0 covers it.
* Both long jobs may run on the node at the same time. Such a constant disturbance does not show in `speed.txt`; it affects all methods in the same way.

## Job `prox` (added on 23 December 2026, after the start of the job `table`, before any result of it was known)

Proximal steps were found after the jobs had been written; they are now the recommended version of the method. The job repeats the plan of
`table` for three variants with proximal steps (full memory, ten Ritz vectors, nested start) and for full memory without them. The last one is the control:
if for a problem and a grid one of its three medians differs from that in the job `table` by more than 10 %, the variants with proximal steps are not used in this row, and the comparison stays open (`summarise.py`, function `combine`). In the table of the paper the fixed setting stays "full
memory", with and without proximal steps in two columns; the new variants also enter the "best variant with guarantee". Expected from single runs on another
computer: about the same time for distributed control, 1.2 to 1.7 times faster for boundary control without a nested start, no gain with it.
