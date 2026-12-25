#!/bin/bash
# Installs the programs (only the first time) and submits the short test.  On the login node:  bash start.sh
set -e
cd "$(dirname "$0")"
bash setup.sh
sbatch check.sbatch
echo "The test is waiting or running; 'squeue -u \$USER' shows it.  The results are in results/check"
