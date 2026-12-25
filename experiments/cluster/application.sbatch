#!/bin/bash
#SBATCH --job-name=spancut-application
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --nodelist=hpcc03
#SBATCH --cpus-per-task=4
#SBATCH --mem=20G
#SBATCH --time=04:00:00
#SBATCH --output=application-%j.txt
# Two cores of a shared node for at most four hours, one process at a time.  Submit the same file again to continue where the last job stopped.
# Always the same node, so that all times come from the same processor (drive.py refuses to mix processors).  Replace hpcc03 by a node of your cluster.
cd "$SLURM_SUBMIT_DIR"
. ./env.sh
hostname; lscpu | grep -E "Model name|^CPU\(s\)|L3"; free -g | head -2; uptime
mkdir -p results/application; cp ../../results/cluster/application/reference_*.json results/application/
python drive.py application results/application 3.8
