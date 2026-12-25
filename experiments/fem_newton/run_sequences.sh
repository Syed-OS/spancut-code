#!/bin/bash
# sequence tests, one process at a time; usage: run_sequences.sh OUT.jsonl
cd "$(dirname "$0")"
for a in "par_term_var 64 64 1e-3 1e-4" "par_term_var 64 64 1e-3 1e-6" "par_cyl 64 64 1e-4 1e-4"; do
  for p in S N; do timeout 400 python sequence.py "$1" $p $a 12; done
done
echo SEQDONE
