# Running times on a Slurm cluster

What is measured and why: `PROTOCOL.md`. The jobs were run on one node (`hpcc03`, Intel Xeon 6530P); replace its name in the `*.sbatch` files. On the login node, in this folder:

1. `bash start.sh` installs the programs with the versions in `environment.lock` into `~/spancut_env` (about 4 GB, once) and submits a ten-minute test.
2. `sbatch table.sbatch`, `sbatch prox.sbatch`, `sbatch large3d.sbatch`, `sbatch application.sbatch`. Each job runs at most eight hours, one process at a time. If tasks are left, submit the
   same file again; finished tasks are not repeated.

The jobs write to `results` in this folder. Our own runs are in `../../results/cluster`. The tables of the paper come from

    python summarise.py ../../results/cluster ../../paper
    python fixed_settings.py ../../results/cluster ../../paper

| plan (`drive.py`) | content | in the paper |
|---|---|---|
| `table` | 16 problems, SpanCut and all variants of Newton's method | Tables 7, 8, SM12 |
| `prox` | the same problems with proximal steps | Tables 7, 8, SM12, SM13 |
| `large3d` | time-dependent problems in three dimensions | Tables 8, 9, SM14 |
| `application` | choice of the regularization parameter | Table 10, Figure 2 |

In each folder of the results `runs.jsonl` contains one line per run, `log.txt` the output of the programs, `done.txt` the finished tasks, `speed.txt` the short computation before every task that shows the load of the node.
