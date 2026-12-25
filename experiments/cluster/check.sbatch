#!/bin/bash
#SBATCH --job-name=spancut-check
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=check-%j.txt
# Ten-minute test: describes the machine and runs every method once on a small problem.
cd "$SLURM_SUBMIT_DIR"
echo "== nodes: partition, number, cores, memory (MB), time limit, graphics cards, state"; sinfo -o "%P %D %c %m %l %G %t"
echo "== this node"; hostname; lscpu | grep -E "Model name|^CPU\(s\)|Socket|Core|L3|NUMA node\(s\)"; free -g | head -2
echo "== quota"; quota -s 2>/dev/null; df -h "$HOME" | tail -1
. ./env.sh
O=results/check; rm -rf "$O"; mkdir -p "$O"
for p in par3d_term par3d_cyl_time; do
  for v in reference span span-alt span-two newton newton-two-a; do python large3d.py "$O/runs.jsonl" $v $p 16 1e-3 smooth 60 || echo "FAILED $v $p"; done
done
python large3d.py "$O/runs.jsonl" schur-prox par3d_term 16 1e-3 smooth 60 || echo "FAILED schur-prox"
python large3d.py "$O/runs.jsonl" schur-a par3d_cyl_time 16 1e-3 smooth 60 || echo "FAILED schur-a"
for s in S N; do python ../fem_newton/headtohead.py "$PWD/$O/table.jsonl" $s par_term_var 32 32 1e-3 smooth || echo "FAILED headtohead $s"; done
python ../fem_newton/twolevel.py "$PWD/$O/table.jsonl" par_term_var 32 32 1e-3 smooth || echo "FAILED twolevel"
echo "CHECK FINISHED"
