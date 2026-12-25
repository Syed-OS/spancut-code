"""Counts for the comparison with Newton's method, also with fixed settings on both sides (the last kind was added after the runs, it is not in PROTOCOL.md).
usage: fixed_settings.py RESULTS_DIR [OUTDIR]      prints everything; writes OUTDIR/tab_counts.tex

Times: medians of the jobs `table` and `large3d`, variants with proximal steps from the job `prox`.
Our method: best variant that is covered by the theorems for each problem and tolerance, or one setting for all problems.
Newton's method: `best`  best variant for each problem and tolerance;  `kind`  one variant for each kind of problem (distributed, distributed in three dimensions,
partial observation, terminal observation, boundary);  `one`  one variant for all problems.  `kind` and `one` are selected afterwards for each tolerance, among the
variants that ran on all problems in question, by the geometric mean of the times; a gap that was not reached counts as LIMIT seconds there.
Result: geometric mean of Newton time / our time over the problems in which both reached the gap; faster / tie / slower (tie: within a factor 1.2; a gap that only our
method reached counts as faster); number of problems in which Newton's variant did not reach the gap."""
import os
import re
import sys
import numpy as np
import drive
import summarise as s
LIMIT = {32: 20., 64: 20., 16: 20., 128: 120.}
R = sys.argv[1]
J, K, L = s.load(os.path.join(R, 'table'), 'table'), s.load(os.path.join(R, 'prox'), 'table', 'prox'), s.load(os.path.join(R, 'large3d'), 'large3d')
s.combine(J, K)
MED = {(j, *c): {v: np.median([r['t'] for r in Q], axis=0) for v, Q in X['data'][c].items()} for j, X in (('T', J), ('L', L)) for c in X['data']}
A = {}                                                                 # X: Cholesky factors in two dimensions, conjugate gradients (icc) in three
for c, D in MED.items():
    A[c] = {}
    for v, t in D.items():
        x = re.sub(r'\b(lu|icc)\b', 'X', v)
        if x not in A[c] or ' icc ' in v:
            A[c][x] = t
paper = [(q[0], int(q[1]), float(q[3]), q[4]) for q in (p.split() for p in open(os.path.join(drive.F, 'listTable.txt'))) if q]
two = [c for c in paper if '3d' not in c[0]]
ROWS = dict(table=paper, coarse=[(c[0], c[1] // 2, *c[2:]) for c in two], middle=two, fine=[(c[0], c[1] * 2, *c[2:]) for c in two])
ROWS['nobdry'] = [c for c in paper if c[0] != 'par_bdry']
ROWS = {k: [('T', *c) for c in v] for k, v in ROWS.items()}
ROWS['cube'] = [('L', *c) for c in L['data'] if c[1] == 64]
FULL, PROX, NEST, RITZ, ALT = 'spancut X w0 t0', 'spancut X w0 t0 prox', 'spancut X nested prox', 'spancut X w5 t10 prox', 'spancut twolevel ml.5 nested alt'
chosen = {}


def newton(rows, rule, i):
    """times of Newton's method for the tolerance i"""
    if rule == 'best':
        return {c: min(t[i] for v, t in MED[c].items() if not v.startswith('span')) for c in rows}
    w = {}
    for g in [rows] if rule == 'one' else [[c for c in rows if c[1] == n] for n in sorted({c[1] for c in rows})]:
        vs = set.intersection(*({v for v in A[c] if not v.startswith('span')} for c in g))
        v = min(sorted(vs), key=lambda v: np.mean([np.log(min(A[c][v][i], LIMIT[c[2]])) for c in g]))
        chosen[len(rows), rows[0][2], rule, s.T[i], g[0][1] if rule == 'kind' else 'all'] = v
        w.update({c: A[c][v][i] for c in g})
    return w


def ours(rows, v, i):
    return {c: min(t[i] for w, t in MED[c].items() if s.kind(w)[0] in 'SQ') if v == 'best' else A[c][v][i] for c in rows}


def compare(rows, v, rule):
    o = []
    for i in range(3):
        a, w = ours(rows, v, i), newton(rows, rule, i)
        q = np.array([w[c] / a[c] for c in rows])
        assert np.isfinite(list(a.values())).all()
        f = np.isfinite(q)
        o.append((float(np.exp(np.mean(np.log(q[f])))), int((q > 1.2).sum()), int(((q <= 1.2) & (q >= 1 / 1.2)).sum()), int((q < 1 / 1.2).sum()), int((~f).sum())))
    return o


TEX = (('table', r'\cref{tab:newton}', 'best', 'best', 'best'), ('table', '', FULL, r'Alg.~\labelcref{alg}, full', 'best'), ('table', '', PROX, r'Alg.~\labelcref{algprox}, full', 'best'),
       ('table', '', ALT, r'two-level directions', 'best'), ('table', '', PROX, r'Alg.~\labelcref{algprox}, full', 'kind'), ('table', '', PROX, r'Alg.~\labelcref{algprox}, full', 'one'),
       ('nobdry', 'no boundary control', 'best', 'best', 'best'), ('nobdry', '', PROX, r'Alg.~\labelcref{algprox}, full', 'best'),
       ('coarse', '2D, $N_h=32$', 'best', 'best', 'best'), ('fine', '2D, $N_h=128$', 'best', 'best', 'best'), ('fine', '', PROX, r'Alg.~\labelcref{algprox}, full', 'best'),
       ('fine', '', NEST, r'Alg.~\labelcref{algprox}, nested start', 'best'), ('fine', '', NEST, r'Alg.~\labelcref{algprox}, nested start', 'kind'), ('cube', '3D, $N_h=64$', 'span-alt', 'two-level directions', 'best'))
RULE = dict(best='best', kind='per kind', one='for all')
h = (r"\begin{table}[t]\centering\caption{Running time of Newton's method divided by that of our method for three relative gaps: geometric mean, and number of problems in which our method is faster\,/\,equally fast\,/\,slower "
     r"(quotients between $1/1.2$ and 1.2 count as equal). ``Best'': best variant for each problem and gap, chosen afterwards; for our method only variants that the theorems cover for exact model steps (see \cref{sec:model}); two-level directions: in every second iteration. ``Per kind'', ``for all'': one Newton variant for each kind of problem "
     r"(distributed, the same in three dimensions, partial, terminal, boundary), or for all problems, chosen afterwards for each gap by the mean time, where a missed gap counts as the time limit. These two comparisons and the rows with a nested start were added after the runs. Subscript: number of problems in which this variant did not reach the gap; they are left out of the "
     r"mean and counted as problems in which our method is faster}\label{tab:counts}\footnotesize\setlength{\tabcolsep}{3.5pt}" + '\n'
     r'\begin{tabular}{lllrcrcrc}\toprule &&&\multicolumn{2}{c}{gap $10^{-2}$}&\multicolumn{2}{c}{gap $10^{-4}$}&\multicolumn{2}{c}{gap $10^{-6}$}\\\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9} problems&our method&Newton'
     + '&mean&count' * 3 + r'\\\midrule' + '\n')
for j, (key, name, v, label, rule) in enumerate(TEX):
    rows = ROWS[key]
    o = compare(rows, v, rule)
    print('%-7s %2d  %-34s Newton %-5s' % (key, len(rows), v, rule), ' | '.join('%5.2f %2d/%2d/%2d (%d)' % x for x in o))
    h += (r'\addlinespace[2pt]' if name and j else '') + '%s&%s&%s' % (name + (' (%d)' % len(rows) if name else ''), label, RULE[rule]) + ''.join('&%.2f%s&%d\\,/\\,%d\\,/\\,%d' % (x[0], '$_{%d}$' % x[4] if x[4] else '', *x[1:4]) for x in o) + '\\\\\n'
h += r'\bottomrule\end{tabular}\end{table}' + '\n'
for v in (FULL, NEST, ALT):
    print('nobdry  13  %-34s Newton best ' % v, ' | '.join('%5.2f %2d/%2d/%2d (%d)' % x for x in compare(ROWS['nobdry'], v, 'best')))
print('\nother settings')
for key in ('table', 'coarse', 'middle', 'fine'):
    for v in (FULL, PROX, NEST, RITZ, ALT):
        for rule in ('best', 'kind', 'one'):
            print('%-7s %2d  %-34s Newton %-5s' % (key, len(ROWS[key]), v, rule), ' | '.join('%5.2f %2d/%2d/%2d (%d)' % x for x in compare(ROWS[key], v, rule)))
print('cube     8  %-34s Newton best ' % 'span-two (no bound)', ' | '.join('%5.2f %2d/%2d/%2d (%d)' % x for x in compare(ROWS['cube'], 'span-two', 'best')))
print('cube     8  %-34s Newton best ' % 'span', ' | '.join('%5.2f %2d/%2d/%2d (%d)' % x for x in compare(ROWS['cube'], 'span', 'best')))
print('\nchosen Newton variants (number of problems, first grid, rule, gap, kind)')
for k, v in chosen.items():
    print('  ', *k, ':', v)
if len(sys.argv) > 2:
    open(os.path.join(sys.argv[2], 'tab_counts.tex'), 'w').write(h)
