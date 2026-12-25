#!/bin/bash
#SBATCH --job-name=spancut-large3d
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --nodelist=hpcc03
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --output=large3d-%j.txt
# Two cores of a shared node for at most eight hours, one process at a time.  Submit the same file again to continue where the last job stopped.
# Always the same node, so that all times come from the same processor (drive.py refuses to mix processors).  Replace hpcc03 by a node of your cluster.
cd "$SLURM_SUBMIT_DIR"
. ./env.sh
hostname; lscpu | grep -E "Model name|^CPU\(s\)|L3"; free -g | head -2; uptime
python drive.py large3d results/large3d 7.8
