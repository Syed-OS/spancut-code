"""Figure of the application (colours and style of experiments/figures.py).  usage: figure.py RESULTDIR      writes paper/fig/application.pdf"""
import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
INK, MUT, GRID = '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({'font.size': 8.5, 'font.family': 'serif', 'mathtext.fontset': 'cm', 'axes.edgecolor': MUT, 'axes.linewidth': .6, 'axes.spines.top': False, 'axes.spines.right': False,
                     'xtick.color': MUT, 'ytick.color': MUT, 'axes.labelcolor': INK, 'text.color': INK, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .5, 'axes.axisbelow': True, 'pdf.fonttype': 42})
R = sys.argv[1]
runs = {}
for line in open(os.path.join(R, 'runs.jsonl')):
    r = json.loads(line)
    runs.setdefault((r['problem'], r['N'], r['method'], r['mode'], r['data']), []).append(r)
runs = {k: sorted(q, key=lambda r: r['sec'])[(len(q) - 1) // 2] for k, q in runs.items()}      # the run with the median time


def rows(m, mode='early', N=128, p='par_partial'):
    if (p, N, m, mode, '0-3') in runs:
        return runs[(p, N, m, mode, '0-3')]['rows']
    return runs[(p, N, m, mode, '0-1')]['rows'] + runs[(p, N, m, mode, '2-3')]['rows']


BEST = 'spancut,nest1,reuse,keep10,ml.5,alt'
fig, ax = plt.subplots(1, 2, figsize=(6.3, 2.7), gridspec_kw=dict(width_ratios=[1, 1.15]))
a = ax[0]
q = [r for r in rows(BEST) if r['data'] == 0]
ref = json.load(open(os.path.join(R, 'reference_par_partial_128_0.05_1.02.json')))
mu = np.array([r['mu'] for r in q])
a.plot(mu, [.5 * (ref['0 %d' % r['j']]['lo'] + ref['0 %d' % r['j']]['hi']) for r in q], '-', color=MUT, lw=1, zorder=2)
for r in q:
    c = '#257de0' if r['dec'] == 'reject' else '#f47230'
    a.plot([r['mu']] * 2, [r['lo'], r['hi']], color=c, lw=4, solid_capstyle='butt', zorder=3)
    a.annotate('%d' % r['solves'], (r['mu'], r['hi']), xytext=(0, 3), textcoords='offset points', ha='center', fontsize=7, color=MUT)
a.plot(mu, [.5 * (ref['0 %d' % r['j']]['lo'] + ref['0 %d' % r['j']]['hi']) for r in q], 'o', color=INK, ms=2.6, zorder=4)
a.axhline(1.02, color=INK, lw=.9, ls='--')
a.text(mu[0], .995, r'$\tau$', va='top', ha='center', fontsize=9.5)
a.set_xscale('log')
a.set_yscale('log')
a.set_ylim(.9, 3.6)
a.set_yticks([1, 1.5, 2, 3])
a.set_yticklabels(['1', '1.5', '2', '3'])
a.minorticks_off()
a.invert_xaxis()                                                       # the path runs from left to right
a.set_xlabel(r'$\mu$')
a.set_ylabel(r'enclosure of $\|Gx_\mu-b\|/\|e\|$')
a.set_title('first data set: when the decision is certain', fontsize=8.5)
a = ax[1]
for m, c, k, s, sh, lab in (('newton,delta,eta.3', '#8a63d2', 'v', ':', 5, 'Newton'), ('spancut,nested', '#00b894', '^', '--', -5, 'no reuse'),
                        ('newton,delta,eta.3,ml.2,finest,ctol1e-1', '#f2a600', 'D', '-.', -6, 'Newton, two-level'), ('spancut,nest1,reuse,keep10', '#257de0', 'o', '-', 0, 'reuse'),
                        (BEST, '#f47230', 's', '-', 6, 'reuse, alternating')):
    try:
        q = rows(m)
    except KeyError:
        continue
    t = np.r_[0, np.cumsum([r['sec'] for r in q])]
    a.plot(range(len(t)), t, s, color=c, lw=1.6)
    e = [i + 1 for i, r in enumerate(q) if r['dec'] == 'accept']
    a.plot(e, t[e], k, color=c, ms=4.5, mec='white', mew=.6)
    a.annotate(lab, (len(t) - 1, t[-1]), xytext=(4, sh), textcoords='offset points', va='center', fontsize=7.5, color=INK)
a.set_xlim(0, 41)
a.set_xticks([0, 7, 13, 20, 27])
a.set_xlabel(r'problems solved (four data sets, decreasing $\mu$)')
a.set_ylabel('seconds')
a.set_ylim(0)
fig.tight_layout(pad=.4)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'paper', 'fig')
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, 'application.pdf'))
if os.environ.get('PNG_DIR'):
    fig.savefig(os.path.join(os.environ['PNG_DIR'], 'app.png'), dpi=130)
