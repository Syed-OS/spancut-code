#!/bin/bash
# Installs the programs with exactly the versions used so far into ~/spancut_env (about 4 GB, no administrator rights needed).  Run once, on the login node (start.sh calls it):  bash setup.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
R=$HOME/spancut_env
[ "$(uname -m)" = x86_64 ] || { echo "This cluster has $(uname -m) processors; the package list is for x86_64."; exit 1; }
FREE=$(df -Pk "$HOME" | awk 'NR==2{print int($4/1048576)}')
echo "Free space on the disk of $HOME: $FREE GB (your quota may be smaller)"
mkdir -p "$R"
if [ ! -x "$R/micromamba" ]; then
  curl -L --fail --retry 3 -o "$R/micromamba" https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64
  chmod +x "$R/micromamba"
fi
export MAMBA_ROOT_PREFIX=$R
[ -x "$R/envs/sc/bin/python" ] || "$R/micromamba" create -y -n sc --file "$HERE/environment.lock"
"$R/micromamba" clean -a -y > /dev/null
. "$HERE/env.sh"
python -c "import numpy, scipy, numba, petsc4py, dolfinx, sksparse; print('all programs load: numpy', numpy.__version__, 'dolfinx', dolfinx.__version__)"
echo "SETUP FINISHED"
