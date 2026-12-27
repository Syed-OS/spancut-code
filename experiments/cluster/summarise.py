"""Tables and numbers of the paper from the raw results of the jobs `table`, `prox`, `large3d` and `application` (PROTOCOL.md).
usage: summarise.py RESULTS_DIR OUTDIR      RESULTS_DIR contains table/, prox/, large3d/ and application/ as written by drive.py; some of them may be absent
writes tab_newton.tex, tab_prox.tex, tab_grids.tex, tab_large3d.tex, tab_app.tex, numbers.tex (macros), report.md (everything, with all missing runs and all doubts)

Classes of variants, as in ../fem_newton/summarise_repeat.py:
  S  SpanCut, new directions are residuals (theorems apply)         Q  two-level direction in every other step (theorems apply)
  R  SpanCut without a guarantee: two-level direction in every step, and every variant that is not in the list COVERED; never counted as our method
  N  Newton's method without the two-level preconditioner           P  Newton's method with it
Our method in a comparison:  Full  full memory, the fixed setting of the table;   Prox  the same with proximal steps (job prox);   Plain  best of S;   Best  best of S and Q;   Alt  Q alone, the fixed setting of large3d
Quotient = time of the best variant of N and P / time of our method, from medians over the passes; variants are chosen for each row and tolerance.
Faster means a quotient above 1.2, a tie is a quotient between 1/1.2 and 1.2.
nan = not (completely) measured, printed as ?;  inf = gap not reached, printed as a dash."""
import collections
import json
import os
import re
import sys
import numpy as np
import drive

T, TN, TX = ('0.01', '0.0001', '1e-06'), ('Two', 'Four', 'Six'), ('$10^{-2}$', '$10^{-4}$', '$10^{-6}$')
FACTOR, DISTURBED, SAME = 1.2, 1.25, .1
COVERED = ((r'spancut \w+ w0 t0', 'S', 'full memory'), (r'spancut \w+ w[1-9]\d* t[1-9]\d*', 'S', 'resets, Ritz vectors kept'),
           (r'spancut \w+ w[1-9]\d* t0', 'S', 'resets without Ritz vectors (bound only for windows longer than 2k+1)'), (r'spancut \w+ nested', 'S', 'full memory, start from the coarser grid'),
           (r'spancut \w+ w0 t0 prox', 'S', 'full memory, proximal steps in every other iteration'), (r'spancut \w+ w[1-9]\d* t[1-9]\d* prox', 'S', 'the same with resets, Ritz vectors kept'),
           (r'spancut \w+ nested prox', 'S', 'full memory, proximal steps, start from the coarser grid'),
           (r'spancut twolevel ml\S+ nested alt', 'Q', 'two-level direction in every other step'),
           ('span', 'S', 'residuals, 10 Ritz vectors, nested start'), ('span-alt', 'Q', 'two-level direction in every other step, 10 Ritz vectors, nested start'))
COMP = dict(table=dict(Full='S', Prox='S', Plain='S', Best='SQ', Alt='Q'), large3d=dict(Alt='Q', Plain='S', Best='SQ'))
FIXED = dict(table='Full', large3d='Alt')
LONG = dict(Full='full memory', Prox='full memory, proximal steps', Plain='best without two-level directions', Best='best variant with guarantee', Alt='two-level direction in every other step')
NAME = dict(par_cyl='distributed', par3d_cyl='distributed, 3D', par_partial='partial obs.', par_term_var='terminal obs.', par_bdry='boundary')
NAME3 = dict(par3d_term=('terminal',), par3d_term_time=('terminal,', '$t$-dep.'), par3d_cyl=('distributed',), par3d_cyl_time=('distributed,', '$t$-dep.'))   # printed below each other
MACRO = dict(par_cyl='Cyl', par3d_cyl='CylCube', par_partial='Partial', par_term_var='Term', par_bdry='Bdry', par3d_term='Term', par3d_term_time='TermTime', par3d_cyl_time='CylTime')
SHORT = {'newton': 'CG', 'newton-two-a': '2L-a', 'newton-two-b': '2L-b', 'schur-a': 'S-a', 'schur-b': 'S-b', 'schur-path': 'S-path', 'schur-prox': 'S-prox'}
KEEP = 'spancut,nest1,reuse,keep10'
APP = (('Nested', 'S', ('spancut,nested',), r'\cref{alg}, nested iteration, nothing passed on'),              # rows of tab_app.tex: macro, class, variants
       ('Reuse', 'S', (KEEP,), r'\cref{alg}, $S$ passed on, 10 Ritz vectors'),
       ('Alt', 'Q', (KEEP + ',ml.5,alt',), 'the same, two-level direction in every second iteration'),
       ('Every', 'R', (KEEP + ',ml.5',), 'the same, two-level direction in every iteration (no bound)'),
       ('Reduced', 'N', ('newton,delta,eta.3', 'newton,delta,eta.1'), 'Newton, reduced problem'),
       ('ReducedTwo', 'P', ('newton,delta,eta.3,ml.2,finest,ctol1e-1',), 'Newton, reduced problem, two-level preconditioner'),
       ('Schur', 'N', ('schur,dilu1', 'schur,dilu4', 'schur,chol1'), 'Newton, Schur complement'))   # schur,chol1,eta.3 was run, too, but is the same (.3 is the default)
APPNAME = dict(par_partial=('Partial', 'partial obs.'), par_cyl=('Cyl', 'distributed'))
WORD = 'no one two three four five six seven eight nine ten eleven twelve'.split()
word = lambda n: WORD[n] if n < len(WORD) else str(n)
digit = lambda mu: WORD[int(round(-np.log10(mu)))].capitalize()


def kind(v):
    """class of a variant and what is known about it"""
    if v.startswith('span'):
        return next(((c, w) for p, c, w in COVERED if re.fullmatch(p, v)), ('R', 'no guarantee'))
    return ('P', '') if v.startswith(('newton twolevel', 'newton-two')) else ('N', '')


# ---------------------------------------------------------------- reading

def read_rows(f):
    """rows of runs.jsonl; a line that was cut off (job stopped or still running) leaves a place holder if one can see to which run it belongs"""
    out, notes = [], []
    for i, q in enumerate(open(f, errors='replace').read().split('\n')):
        for q in re.split(r'(?=\{"(?:part|variant|problem)": )', q):
            if not q.strip():
                continue
            try:
                out.append(json.loads(q))
            except ValueError:
                g = {k: re.search(r'"%s": ("[^"]*"|[^",}]+),' % k, q) for k in ('part', 'variant', 'problem', 'N', 'mu', 'target', 'method', 'mode', 'data', 'noise', 'tau')}
                g = {k: json.loads(m.group(1)) for k, m in g.items() if m}
                notes.append('runs.jsonl, line %d is cut off and was not used (%s)' % (i + 1, ' '.join(map(str, g.values())) or 'unreadable'))
                out.append(dict(g, lost=True))
    return out, notes


def identity(plan, r):
    """part or variant, and problem of a row"""
    if plan == 'application':
        return r['method'], (r['problem'], r['N'], r['mode'], r['noise'], r['tau'])
    return r['part' if plan == 'table' else 'variant'], (r['problem'], r['N'], r['mu'], r['target'])


def joined(rows):
    """job application: runs that were split by data set (0-1 and 2-3) are added, as in ../application/table.py"""
    out, half = [], collections.defaultdict(list)
    for r in rows:
        if r.get('lost') or r['data'] not in ('0-1', '2-3'):
            out.append(r)
            continue
        k = identity('application', r)
        o = half[k, '0-1' if r['data'] == '2-3' else '2-3']
        if o:
            a = o.pop(0)
            out.append(dict(r, data='0-3', rows=a['rows'] + r['rows'], **{q: a[q] + r[q] for q in ('sec', 'solves', 'pde')}, **{q: max(a[q], r[q]) for q in ('stored', 'peak_gb')}))
        else:
            half[k, r['data']].append(r)
    return out, ['%s %s: the run with the data sets %s has no counterpart and was not used' % (k[0], label(k[1]), d) for (k, d), q in half.items() for _ in q]


def read_lines(f):
    q = open(f, errors='replace').read() if os.path.exists(f) else ''
    return [p.split('\t') for p in q.split('\n')[:-1] if p.strip()]    # what follows the last line feed is not complete


def load(path, plan, job=None):
    """all runs with their pass and the disturbance, and the state of all tasks of the plan; job: another job with rows of the same form"""
    split = lambda k: (k[1], (k[2], int(k[3]), float(k[-2]), k[-1]))  # part or variant; problem, N, mu, target
    if plan == 'application':
        split = lambda k: (k[3], (k[1], int(k[2]), k[4], float(k[6]), float(k[7])))                  # variant; problem, N, mode, noise, tau
    J = dict(plan=plan, exp=collections.OrderedDict(), runs=[], data={}, notes=[], limit={}, over=[])
    expected = {}
    for k, cmd, _, env in getattr(drive, job or plan)('x'):
        expected[' '.join(k)] = split(k)
        if k[1] != 'reference':
            J['exp'].setdefault(split(k)[1], {}).setdefault(split(k)[0], []).append(' '.join(k))
        if env or plan == 'large3d':                                   # seconds; job table: only for the Newton methods with the two-level preconditioner
            J['limit'][int(k[3])] = min(float(env.get('LIMIT', cmd[-1])), J['limit'].get(int(k[3]), np.inf))
    done = {q[0]: q[1] for q in read_lines(os.path.join(path, 'done.txt')) if len(q) > 2}
    S = []                                                            # every start of a task: key, probe
    for q in read_lines(os.path.join(path, 'speed.txt')):
        if len(q) == 5:
            p = q[1].split()
            S.append(dict(key=q[4], time=float(q[0]), probe=np.array([float(x) for x in p] if len(p) == 2 else [np.nan] * 2), node=q[3]))
    J['probed'] = bool(S)
    S = S or [dict(key=k, probe=np.full(2, np.nan)) for k in done]
    last = {s['key']: i for i, s in enumerate(S)}
    for i, s in enumerate(S):
        s['state'] = done.get(s['key'], 'unfinished') if last[s['key']] == i else 'stopped, started again'
    if J['probed']:
        P = np.array([s['probe'] for s in S])
        J['median'] = np.nanmedian(P, axis=0)
        J['rel'] = P / J['median']
        for i, s in enumerate(S):
            m = J['rel'][i:i + 2]
            s['slow'] = float(np.nanmax(m)) if np.isfinite(m).any() else np.nan
    J['starts'], J['done'], J['expected'], J['nodes'] = S, done, expected, sorted({s['node'] for s in S if 'node' in s})
    rows, notes = read_rows(os.path.join(path, 'runs.jsonl')) if os.path.exists(os.path.join(path, 'runs.jsonl')) else ([], ['runs.jsonl does not exist'])
    J['notes'] += notes
    if plan == 'application':
        rows, notes = joined(rows)
        J['notes'] += notes
    by = collections.OrderedDict()
    for r in rows:
        try:
            by.setdefault(identity(plan, r), []).append(r)
        except KeyError:                                               # a line that was cut off too early
            pass
    for (part, cfg), R in by.items():                                  # rows have no pass number: the i-th row belongs to the i-th task that ended
        st = [i for i, s in enumerate(S) if split(s['key'].split())[0:2] == (part, cfg)]
        ok = [i for i in st if S[i]['state'] == 'ok']
        rest = sorted((i for i in st if i not in ok), key=lambda i: (not S[i]['state'].startswith('FAILED'), i))
        use = sorted(ok + rest[max(0, len(rest) - len(R) + len(ok)):]) if len(R) > len(ok) else ok
        if S and len(R) != len(use):
            J['notes'].append('%s %s: %d rows, but %d finished tasks; the assignment to the passes is uncertain' % (part, label(cfg), len(R), len(use)))
        if cfg not in J['exp']:
            J['notes'].append('%s %s is not in the plan: used nowhere' % (part, label(cfg)))
            continue
        for j, r in enumerate(R):
            if r.get('lost'):
                continue
            s = S[use[j]] if j < len(use) else {}
            slow = s.get('slow', np.nan)
            q = dict(part=part, cfg=cfg, key=s.get('key', '%s %s' % (part, label(cfg))), pas=int(s['key'].split()[0][4:]) if s else None, slow=slow, disturbed=slow > DISTURBED, row=r)
            J['runs'].append(q)
            if plan == 'application':
                J['data'].setdefault(cfg, {}).setdefault(part, []).append(dict(q, t=r['sec'], prod=r['solves'], gb=r['peak_gb']))
                continue
            for v, d in (r['methods'] if plan == 'table' else {r['variant']: r}).items():
                t = [d['sec'].get(a, np.inf) for a in T]
                if any(np.inf > x > r.get('limit', np.inf) for x in t):
                    J['over'].append('%s: %s' % (q['key'], ', '.join('%.1f s' % x for x in t)))
                t = np.array([x if x <= r.get('limit', np.inf) else np.inf for x in t])
                J['data'].setdefault(cfg, {}).setdefault(v, []).append(dict(q, t=t, prod=np.array([d.get('products', d.get('solves', {})).get(a, np.nan) for a in T], float), gb=r.get('peak_gb', np.nan),
                                                                            gap=d['last'][1] if isinstance(d.get('last'), list) else d.get('last', (d.get('gaps') or [np.nan])[-1])))
            if not r.get('cert', 0) <= 1e-7:
                J['notes'].append('%s: the reference value is certified to %.1e only' % (q['key'], r['cert']))
    J['cpu'] = next(iter(q[0] for q in read_lines(os.path.join(path, 'machine.txt'))), next((r['cpu'] for r in rows if 'cpu' in r), None))
    J['state'] = {}
    for cfg, parts in J['exp'].items():
        for p, keys in parts.items():
            f = [k for k in keys if done.get(k, '').startswith('FAILED')]
            J['state'][cfg, p] = 'ok' if any(r['part'] == p and r['cfg'] == cfg for r in J['runs']) else 'failed' if f else 'missing'
    return J


def combine(J, K):
    """the variants with proximal steps of the job prox (K) are added to the job table (J) for every problem in which the control, full memory without proximal
    steps, has the same median times in both jobs up to 10 %; returns a table of the control"""
    rows = []
    for cfg in K['exp']:
        D, d = K['data'].get(cfg, {}), np.nan
        c = next((v for v in D if re.fullmatch(r'spancut \w+ w0 t0', v)), None)
        if c and c in J['data'].get(cfg, {}):
            a, b = (np.median([r['t'] for r in X['data'][cfg][c]], axis=0) for X in (J, K))
            f = np.isfinite(a) & np.isfinite(b)
            d = np.inf if (np.isfinite(a) != np.isfinite(b)).any() else float(np.max(np.abs(b[f] / a[f] - 1), initial=0))
        use = d <= SAME
        if use:
            J['data'][cfg].update({v: R for v, R in D.items() if v.endswith(' prox')})
            J['exp'][cfg]['X'] = K['exp'][cfg]['X']
            J['state'][cfg, 'X'] = K['state'][cfg, 'X']
        rows.append([label(cfg), len(D.get(c, ())), '?' if np.isnan(d) else '%.0f %%' % (100 * d), 'yes' if use else 'NO'])
    return rows


# ---------------------------------------------------------------- medians and quotients

def label(cfg):
    return '%s %d %.0e %s' % cfg if len(cfg) == 4 else '%s %d %s' % cfg[:3]


def quot(w, a):
    """w / a;  inf: only our method reached the gap, 0: only Newton's method, -1: neither, nan: not measured"""
    return np.nan if np.isnan(w) or np.isnan(a) else -1. if np.isinf(w) and np.isinf(a) else w / a


def verdict(q):
    return ('open' if np.isnan(q) else 'neither reached' if q < 0 else 'only Newton reached' if q == 0 else 'only ours reached' if np.isinf(q) else 'faster' if q > FACTOR else 'slower' if q < 1 / FACTOR else 'tie')


def summary(J, cfg, quiet=False):
    """medians of all variants, best variants, quotients.  quiet: without the disturbed runs; if a variant has no other run and its median with them is below
    the best remaining time, the comparison is open"""
    D = J['data'].get(cfg, {})
    A = {v: np.median([r['t'] for r in R], axis=0) for v, R in D.items()}
    M = {v: np.median(R, axis=0) for v, R in ((v, [r['t'] for r in R if not (quiet and r['disturbed'])]) for v, R in D.items()) if R}
    part = lambda p: dict(S='S', X='S', N='N', P='PQR')[p] if J['plan'] == 'table' else kind(p)[0]
    state = {s: [p for p in J['exp'][cfg] if J['state'][cfg, p] == s] for s in ('failed', 'missing')}

    def best(cs, only=None):
        t, name, sure = np.full(3, np.nan), [None] * 3, np.ones(3, bool)
        vs = [v for v in D if kind(v)[0] in cs and only in (None, v)]
        for i in range(3):
            c = min(((M[v][i], v) for v in vs if v in M), default=(np.nan, None))
            t[i], name[i] = c[0], c[1] if c[0] < np.inf else None
            if any(v not in M and not A[v][i] >= c[0] for v in vs):
                sure[i] = False
        if not vs and any(set(part(p)) & set(cs) for p in state['failed']):
            t[:] = np.inf                                              # all finished tasks failed
        return t, name, sure & (not any(set(part(p)) & set(cs) for p in state['missing']))

    full = 'spancut icc w0 t0' if 'spancut icc w0 t0' in D else 'spancut lu w0 t0'
    s = dict(cfg=cfg, M=M, best={c: best(c) for c in ('S', 'Q', 'R', 'N', 'P', 'NP')}, q={}, q0={})
    for c, cs in COMP[J['plan']].items():
        s['best'][c] = a = best(cs, dict(Full=full, Prox=full + ' prox').get(c))
        w = s['best']['NP']
        s['q0'][c] = np.array([quot(x, y) for x, y in zip(w[0], a[0])])       # preliminary if something is missing
        s['q'][c] = np.where(w[2] & a[2], s['q0'][c], np.nan)
    return s


def compared(J):
    """the comparisons of a job; proximal steps only if the job prox could be used"""
    return tuple(k for k in COMP[J['plan']] if k != 'Prox' or any('X' in p for p in J['exp'].values()))


def stats(q):
    """counts and means of quotients"""
    q = np.asarray(q, float)
    ok, f = q[q >= 0], q[(q > 0) & np.isfinite(q)]
    return collections.OrderedDict(
        Rows=len(ok), Faster=(ok > FACTOR).sum(), Tie=sum(verdict(x) == 'tie' for x in ok), Slower=(ok < 1 / FACTOR).sum(), FasterTwice=(ok >= 2).sum(), SlowerTwice=(ok <= .5).sum(),
        AboveOne=(ok > 1).sum(), BelowOne=(ok < 1).sum(), OnlyOurs=np.isinf(ok).sum(), OnlyNewton=(ok == 0).sum(), Neither=(q == -1).sum(), Open=np.isnan(q).sum(),
        Geo=float(np.exp(np.log(f).mean())) if len(f) else np.nan, Max=f.max() if len(f) else np.nan, Min=f.min() if len(f) else np.nan)


STAT = dict(Rows='rows with a comparison', Faster='faster (quotient > 1.2)', Tie='tie', Slower='slower (quotient < 1/1.2)', FasterTwice='faster by a factor of at least 2', SlowerTwice='slower by a factor of at least 2',
            AboveOne='quotient > 1, ties included', BelowOne='quotient < 1, ties included', OnlyOurs='only our method reached the gap (counted as faster, also by 2)', OnlyNewton="only Newton's method reached it (counted as slower, also by 2)",
            Neither='neither reached it (not counted)', Open='not or not completely measured (not counted)', Geo='geometric mean of the finite quotients', Max='largest finite quotient', Min='smallest quotient above 0')


def spreads(J, cfgs, quiet=False, shown=None):
    """max / min over the passes for all variants and tolerances; gaps that were reached in some passes only"""
    out, mixed = [], []
    for cfg in cfgs:
        for v, R in J['data'].get(cfg, {}).items():
            X = np.array([r['t'] for r in R if not (quiet and r['disturbed'])])
            for i in range(3) if len(X) > 1 else ():
                f = np.isfinite(X[:, i])
                if f.all() and (shown is None or (cfg, v, i) in shown):
                    out.append((X[:, i].max() / X[:, i].min(), '%s, %s, %s' % (label(cfg), v, T[i])))
                elif f.any() and not f.all():
                    mixed.append('%s, %s, %s: %d of %d' % (label(cfg), v, T[i], f.sum(), len(f)))
    return sorted(out, reverse=True), mixed


# ---------------------------------------------------------------- output

num = lambda x: '%.2f' % x if x < 9.995 else '%.1f' % x if x < 99.95 else '%.0f' % x
sec = lambda x: '?' if np.isnan(x) else '--' if np.isinf(x) else num(x)
qtex = lambda q: '?' if np.isnan(q) else '--' if q < 0 else r'$\infty$' if np.isinf(q) else '0' if q == 0 else num(q)
qmd = lambda q: '?' if np.isnan(q) else '-' if q < 0 else 'inf' if np.isinf(q) else num(q)
share = lambda a, b: '%.0f' % (100 * a / b) if b else '?'
power = lambda mu: '$10^{%d}$' % round(np.log10(mu))


def passes(J, cfgs):
    n = [len(R) for c in cfgs for R in J['data'].get(c, {}).values()]
    return (min(n), max(n)) if n else (0, 0)


def fewer(J, cfgs):
    """says for which problems on the finest grid the variant with two-level directions in every other step has fewer passes"""
    n = {c: len(J['data'].get(c, {}).get('span-alt', [])) for c in cfgs if c[1] == max(q[1] for q in cfgs)}
    m = [c for c in n if n[c] < max(n.values())]
    return ' (%s for %s%s)' % (word(min(n.values())), 'the problem ' + ' and '.join(sorted({"``%s\'\'" % ' '.join(NAME3[c[0]]) for c in m})), ' on the finest grid' if len({c[1] for c in cfgs}) > 1 else '') if m else ''


def span_of(ab, f=str, sep='--'):
    return f(ab[0]) if ab[0] == ab[1] else f(ab[0]) + sep + f(ab[1])


def machine(J):
    cpu = re.sub(r'\((R|TM)\)|CPU|@.*', '', J['cpu'] or 'unknown processor')
    return 'one thread on a shared cluster node (%s)' % ' '.join(cpu.split())


def note(J, cfgs):
    m = sorted({'%s %s' % (p, label(c)) for c in cfgs for p in J['exp'][c] if J['state'][c, p] != 'ok'})
    return '' if not m else '%% NOT COMPLETE: no run of %s%s\n' % ('; '.join(m[:6]), ' and %d more' % (len(m) - 6) if len(m) > 6 else '')


def only(q):
    """explains the special entries of a column of quotients, if there are any"""
    return (r' $\infty$: only \cref{alg} reached the gap.' if np.isinf(q).any() else '') + (" 0: only Newton's method reached the gap." if 0 in q else '')


def tab_newton(J, cfgs, Z):
    count = lambda cs: max((sum(kind(v)[0] in cs for v in J['data'].get(c, {})) for c in cfgs), default=0)
    N2, N3 = (next(c[1] for c in cfgs if ('3d' in c[0]) == b) for b in (False, True))
    h = note(J, cfgs) + (r'\begin{table}[t]\centering\caption{Seconds to a relative certified gap (our method) or true error (Newton) of $10^{-2}$, $10^{-4}$, $10^{-6}$: \cref{algprox} with full memory, best of up to %s variants of our method (with a reset every ten iterations to 10 Ritz vectors or to none, a nested start, proximal steps or two-level '
        r'directions in every second iteration, or algebraic multigrid in place of the factorizations), and semismooth Newton methods that use the matrices or a hierarchy of grids (best of up to %s variants without and of %s variants with the two-level '
        r'preconditioner). Quotient: best Newton time divided by the best time of our method for $10^{-6}$. Grids $%d^2$ with %d time steps, in three dimensions $%d^3$ with %d steps. Medians of %s passes, %s. The best '
        r'variant is chosen for each row and tolerance. Disc.: discontinuous target. A dash means that the gap was not reached within about %.0f seconds or 25 Newton steps.%s}\label{tab:newton}\footnotesize\setlength{\tabcolsep}{2.4pt}' + '\n') % (
        word(count('SQ')), word(count('N')), word(count('P')), N2, N2, N3, N3, span_of(passes(J, cfgs), word, ' to '), machine(J), J['limit'][N2], only([Z[c]['q']['Best'][2] for c in cfgs]))
    h += (r'\begin{tabular}{lllrrrrrrrrrrrrr}\toprule &&&\multicolumn{3}{c}{Alg.~\labelcref{algprox}, full}&\multicolumn{3}{c}{our method, best}&\multicolumn{3}{c}{Newton}&\multicolumn{3}{c}{Newton, two-level}&\\'
          r'\cmidrule(lr){4-6}\cmidrule(lr){7-9}\cmidrule(lr){10-12}\cmidrule(lr){13-15} problem&$\mu$&target&' + '&'.join(TX * 4) + r'&quot.\\\midrule' + '\n')
    for c in cfgs:
        b = Z[c]['best']
        h += '&'.join([NAME[c[0]], power(c[2]), c[3]] + [sec(x) for g in ('Prox', 'Best', 'N', 'P') for x in b[g][0]] + [qtex(Z[c]['q']['Best'][2])]) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n'


def tab_prox(J, cfgs, Z):
    """full memory with and without proximal steps"""
    f = {c: Z[c]['best']['Full'][0] for c in cfgs}
    h = note(J, cfgs) + (r'\begin{table}[t]\centering\caption{Effect of the proximal steps on the time: seconds of \cref{alg} (without) and \cref{algprox} (with proximal steps), both with full memory, to a certified relative gap of $10^{-2}$, $10^{-4}$, $10^{-6}$ '
        r"(as in \cref{tab:newton}), quotient of these times, and quotient of the best Newton time of \cref{tab:newton} and the time with proximal steps; disc.: discontinuous target.%s%s}"
        r'\label{tab:proxtime}\footnotesize\setlength{\tabcolsep}{2.4pt}' + '\n') % (' A question mark: not measured, or the control runs differ by more than 10\\,\\%.' if any(np.isnan(x) for c in cfgs for x in Z[c]['q']['Prox']) else '', only([x for c in cfgs for x in Z[c]['q']['Prox']]))
    h += (r'\begin{tabular}{lllrrrrrrrrrrrr}\toprule &&&\multicolumn{3}{c}{without}&\multicolumn{3}{c}{proximal steps}&\multicolumn{3}{c}{without / with}&\multicolumn{3}{c}{Newton / with}\\'
          r'\cmidrule(lr){4-6}\cmidrule(lr){7-9}\cmidrule(lr){10-12}\cmidrule(lr){13-15} problem&$\mu$&target&' + '&'.join(TX * 4) + r'\\\midrule' + '\n')
    for c in cfgs:
        x = Z[c]['best']['Prox'][0]
        h += '&'.join([NAME[c[0]], power(c[2]), c[3]] + [sec(t) for t in (*f[c], *x)] + [qtex(quot(a, b)) for a, b in zip(f[c], x)] + [qtex(q) for q in Z[c]['q']['Prox']]) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n'


def tab_grids(J, rows, Z):
    allc = [c for r in rows for c in r]
    ends = [Z[c]['q']['Best'][i] for c in allc for i in (1, 2)]
    Ns = [c[1] for c in rows[0]]
    n = [span_of(passes(J, [r[j] for r in rows]), word, ' to ') for j in range(3)]
    h = note(J, allc) + (r'\begin{table}[t]\centering\caption{Time of the best Newton variant divided by the time of the best variant of our method that is covered by the theorems for exact model steps, for the two-dimensional problems of \cref{tab:newton} on '
        r'three grids with $N_h^2$ cells and $N_h$ time steps. Medians of %s, %s and %s passes; the variants are chosen for each entry. Numbers between $1/1.2$ and $1.2$ count as equal. Disc.: discontinuous target.%s%s}\label{tab:grids}\footnotesize' + '\n') % (
        *n, only(ends), ' The runs with the two-level preconditioner were stopped after %.0f seconds, for $N_h=%d$ after %.0f.' % (J['limit'][Ns[1]], Ns[2], J['limit'][Ns[2]]) if np.isinf(ends).any() else '')
    h += (r'\begin{tabular}{lllrrrrrr}\toprule &&&\multicolumn{3}{c}{gap $10^{-4}$}&\multicolumn{3}{c}{gap $10^{-6}$}\\\cmidrule(lr){4-6}\cmidrule(lr){7-9} problem&$\mu$&target&' + '&'.join('$N_h=%d$' % N for N in Ns * 2) + r'\\\midrule' + '\n')
    for r in rows:
        h += '&'.join([NAME[r[0][0]], power(r[0][2]), r[0][3]] + [qtex(Z[c]['q']['Best'][i]) for i in (1, 2) for c in r]) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n'


def newton3(J, z):
    """the best Newton variant for 1e-6, or for the smallest gap that one of them reached: name, products, memory"""
    n = next((n for n in z['best']['NP'][1][::-1] if n), None)
    if not n:
        return (sec(z['best']['NP'][0][2]),) * 3
    R = J['data'][z['cfg']][n]
    p = np.nanmedian([r['prod'][2] for r in R]) if np.isfinite(z['best']['NP'][0][2]) else np.nan
    return SHORT.get(n, n), '--' if np.isnan(p) else '%.0f%s' % (p, '$^*$' if n.startswith('schur') else ''), '%.1f' % np.median([r['gb'] for r in R])


def tab_large3d(J, cfgs, Z):
    lim = [('%.0f' % J['limit'][N]) for N in sorted(J['limit'])]
    Ns = sorted({c[1] for c in cfgs})
    ends = [Z[c]['q']['Alt'][i] for c in cfgs for i in (1, 2)]
    h = note(J, cfgs) + (r'\begin{table}[t]\centering\caption{Heat equation on the unit cube, $N_h^3$ cells and $N_h$ time steps, constant or time-dependent ($t$-dep.) diffusion: seconds to a relative gap of $10^{-4}$ and $10^{-6}$, and number of '
        r"products with $G$ and $G^*$ on the grid of the row for $10^{-6}$. \Cref{alg} with a nested start and 10 Ritz vectors (as in \cref{tab:large}), with two-level directions in every second iteration (\cref{extra}) and with residuals only; best variant of Newton's method for each gap "
        r'(the name and the products belong to $10^{-6}$; CG: reduced Newton method, 2L: with the two-level preconditioner, S: Schur complement, S-prox: its proximal variant, a and b: forcing terms 0.3 and 0.1; $^*$: Krylov iterations on all grids, since these methods do not use $G$). '
        r"Quotient: time of Newton's method divided by the time of \cref{alg} with two-level directions. Memory: peak of the process in GB for these two methods. Medians of %s passes%s, %s; for $N_h=%d$ ``residuals only'', S-a and S-b "
        r'ran once and CG not at all.%s%s}\label{tab:largethree}\footnotesize\setlength{\tabcolsep}{1.8pt}' + '\n') % (
        word(passes(J, cfgs)[1]), fewer(J, cfgs), machine(J), Ns[-1], ' A dash means that the gap was not reached within %s and %s seconds on the three grids.' % (', '.join(lim[:-1]), lim[-1]) if any(np.isinf(Z[c]['M'].get(v, np.zeros(3))[1:]).any() for c in cfgs for v in ('span-alt', 'span')) else '', only(ends))
    h += (r'\begin{tabular}{llrrrrrrrrrrlrrrr}\toprule &&&\multicolumn{3}{c}{two-level directions}&\multicolumn{3}{c}{residuals only}&\multicolumn{4}{c}{Newton}&\multicolumn{2}{c}{quotient}&\multicolumn{2}{c}{memory}\\'
          r'\cmidrule(lr){4-6}\cmidrule(lr){7-9}\cmidrule(lr){10-13}\cmidrule(lr){14-15}\cmidrule(lr){16-17} problem&$\mu$&$N_h$&' + (r'$10^{-4}$&$10^{-6}$&prod.&' * 3) + r'variant&$10^{-4}$&$10^{-6}$&Alg.&Newton\\\midrule' + '\n')
    for i, c in enumerate(cfgs):
        z, D = Z[c], J['data'].get(c, {})
        o = [dict(enumerate(NAME3[c[0]])).get(i - [q[0] for q in cfgs].index(c[0]), ''), power(c[2]) if i == 0 or cfgs[i - 1][:1] + cfgs[i - 1][2:] != c[:1] + c[2:] else '', str(c[1])]
        for v in ('span-alt', 'span'):
            t = z['M'].get(v, np.full(3, np.inf if J['state'][c, v] == 'failed' else np.nan))
            o += [sec(t[1]), sec(t[2]), '%.0f' % np.nanmedian([r['prod'][2] for r in D[v]]) if t[2] < np.inf else sec(t[2])]
        w, (name, prod, mem) = z['best']['NP'], newton3(J, z)
        o += [sec(w[0][1]), sec(w[0][2]), prod, name, qtex(z['q']['Alt'][1]), qtex(z['q']['Alt'][2]), '%.1f' % np.median([r['gb'] for r in D['span-alt']]) if 'span-alt' in D else '?', mem]
        h += (r'\addlinespace[2pt]' if i and cfgs[i - 1][0] != c[0] else '') + '&'.join(o) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n'


def tab_large(J, cfgs, Z):
    """the finest grid, for the text of the paper; the variant without a bound for the number of steps is shown, but does not enter the quotient"""
    cfgs = [c for c in cfgs if c[1] == max(q[1] for q in cfgs)]
    N = cfgs[0][1]
    h = note(J, cfgs) + (r'\begin{table}[t]\centering\caption{Heat equation on the unit cube, $%d^3$ cells and %d time steps, up to 16 million variables, constant or time-dependent ($t$-dep.) diffusion: seconds to a relative gap of $10^{-4}$ and '
        r"$10^{-6}$, and products with $G$ and $G^*$ on this grid for $10^{-6}$. \Cref{alg} with a nested start and 10 Ritz vectors, to which the space is reduced when its dimension reaches 20: two-level directions \cref{two} in every second or in every iteration, or residuals only. Newton: best of three (terminal) or five variants (distributed) "
        r"for each gap; the products and the name belong to $10^{-6}$ (2L: reduced problem with the two-level preconditioner, S: Schur complement, S-prox: its proximal variant, a and b: forcing terms 0.3 and 0.1; $^*$: inner iterations on all grids). Quotient: "
        r'time of the best Newton variant for this gap divided by the time in the first group. Medians of %s passes%s, %s; residuals only, S-a and S-b: one run}\label{tab:large}\footnotesize\setlength{\tabcolsep}{2.4pt}' + '\n') % (N, N, word(passes(J, cfgs)[1]), fewer(J, cfgs), machine(J))
    h += (r'\begin{tabular}{llrrrrrrrrrrlrr}\toprule &&\multicolumn{3}{c}{every second}&\multicolumn{2}{c}{every}&\multicolumn{2}{c}{residuals only}&\multicolumn{4}{c}{Newton}&\multicolumn{2}{c}{quotient}\\'
          r'\cmidrule(lr){3-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}\cmidrule(lr){10-13}\cmidrule(lr){14-15} problem&$\mu$&$10^{-4}$&$10^{-6}$&prod.&$10^{-6}$&prod.&$10^{-6}$&prod.&$10^{-4}$&$10^{-6}$&prod.&&$10^{-4}$&$10^{-6}$\\\midrule' + '\n')
    for c in cfgs:
        z, D = Z[c], J['data'].get(c, {})
        o = [' '.join(NAME3[c[0]]), power(c[2])]
        for v in ('span-alt', 'span-two', 'span'):
            t = z['M'].get(v, np.full(3, np.nan))
            o += [sec(t[1])] * (v == 'span-alt') + [sec(t[2]), '%.0f' % np.nanmedian([r['prod'][2] for r in D[v]]) if t[2] < np.inf else sec(t[2])]
        w, (name, prod, _) = z['best']['NP'], newton3(J, z)
        o += [sec(w[0][1]), sec(w[0][2]), prod, name, qtex(z['q']['Alt'][1]), qtex(z['q']['Alt'][2])]
        h += '&'.join(o) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n'


def md(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows]) + '\n'


class Numbers(list):
    def add(s, name, v):
        assert re.fullmatch('[A-Za-z]+', name) and all(name != n for n, _ in s if n), name
        s.append((name, '??' if isinstance(v, float) and np.isnan(v) else num(v) if isinstance(v, float) else str(v)))

    def text(s):
        return ''.join('%% %s\n' % v if n is None else '\\newcommand{\\%s}{%s}\n' % (n, v) for n, v in s)


def block(J, X, R, title, prefix, cfgs, Z, Zq, comps):
    """counts for one set of rows: macros <prefix><Comp><Stat><Tol>[Quiet] and a section of the report"""
    X.append((None, '%s: %d rows.  <method><statistic><tolerance>, Quiet: without the disturbed runs' % (title, len(cfgs))))
    R.append('### %s: counts (%d rows)\n' % (title, len(cfgs)))
    for c in comps:
        tab = {k: [] for k in STAT}
        for sfx, z in (('', Z), ('Quiet', Zq)):
            for i in range(3):
                for k, v in stats([z[a]['q'][c][i] for a in cfgs]).items():
                    if sfx and not J['probed']:
                        v = np.nan
                    v = v if isinstance(v, float) else int(v)
                    X.add(prefix + c + k + TN[i] + sfx, v)
                    tab[k].append(X[-1][1])
        R.append('Newton (best of all variants) / our method (%s)\n' % LONG[c])
        R.append(md(['', '1e-2', '1e-4', '1e-6', 'without disturbed runs: 1e-2', '1e-4', '1e-6'], [[STAT[k]] + v for k, v in tab.items()]))
    runs = [r for r in J['runs'] if r['cfg'] in cfgs]
    known = [r for r in runs if not np.isnan(r['slow'])]
    dist = sum(r['disturbed'] for r in known)
    lo, hi = passes(J, cfgs)
    shown = {(a, n, i) for a in cfgs for b in list(comps) + ['N', 'P'] for i, n in enumerate(Z[a]['best'][b][1]) if n}
    for k, v in (('Passes', span_of((lo, hi))), ('Runs', len(runs)), ('VariantRuns', sum(len(q) for a in cfgs for q in J['data'].get(a, {}).values())),
                 ('Disturbed', dist if known else np.nan), ('DisturbedShare', share(dist, len(known)) + '\\,\\%')):
        X.add(prefix + k, v)
    R.append('Runs of a program: %d (%d times of variants), passes per variant %s, disturbed runs: %s of %d with a known disturbance.\n' % (len(runs), int(X[-3][1]), span_of((lo, hi)), dist, len(known)))
    for sfx in ('', 'Quiet'):
        a, mixed = spreads(J, cfgs, bool(sfx))
        b, _ = spreads(J, cfgs, bool(sfx), shown)
        blank = sfx and not J['probed']
        X.add(prefix + 'SpreadMax' + sfx, float(a[0][0]) if a and not blank else np.nan)
        X.add(prefix + 'SpreadMedian' + sfx, float(np.median([x[0] for x in a])) if a and not blank else np.nan)
        X.add(prefix + 'SpreadShownMax' + sfx, float(b[0][0]) if b and not blank else np.nan)
        if a and not blank:
            R.append('Largest / smallest time of a variant over the passes%s: median %.2f, 90 %% quantile %.2f, maximum %.2f (%s); among the best variants (those in the tables) at most %s.\n' % (
                ' without disturbed runs' if sfx else '', np.median([x[0] for x in a]), np.percentile([x[0] for x in a], 90), *a[0], '%.2f (%s)' % b[0] if b else '-'))
        if mixed and not sfx:
            R.append('Gap reached in some passes only (the others count as infinite in the median): ' + '; '.join(mixed) + '.\n')


def app_best(J, cfg, ms, quiet=False):
    """median, name and certainty of the best of the variants ms; not certain if one was not measured, or has disturbed runs only and might have been the best"""
    ms = [m for m in ms if m in J['exp'][cfg]]
    D = {m: J['data'].get(cfg, {}).get(m, []) for m in ms}
    A = {m: np.median([r['t'] for r in q]) for m, q in D.items() if q}
    M = {m: np.median(q) for m, q in ((m, [r['t'] for r in q if not (quiet and r['disturbed'])]) for m, q in D.items()) if q}
    state = [J['state'][cfg, m] for m in ms]
    t, name = min(((x, m) for m, x in M.items()), default=(np.inf if ms and set(state) == {'failed'} else np.nan, None))
    return t, name, 'missing' not in state and all(m in M or A[m] >= t for m in A)


def app_check(r, ref):
    """undecided and wrong decisions of a run: problems whose test was not decided by the enclosure, and problems that differ from the reference"""
    und = ['data %d, mu = %.2e' % (q['data'], q['mu']) for q in r['rows'] if not q['certified']]
    if ref is None:
        return und, None
    want = {}
    for i in sorted({int(k.split()[0]) for k in ref}):                 # up to the first mu that is accepted
        for j in range(sum(k.split()[0] == str(i) for k in ref)):
            want[i, j] = ref['%d %d' % (i, j)]
            if want[i, j]['dec'] == 'accept':
                break
    got = {(q['data'], q['j']): q for q in r['rows']}
    return und, ['data %d, mu number %d: %s, reference %s' % (*k, got[k]['dec'] if k in got else 'not solved', want[k]['dec'] if k in want else 'not needed') for k in sorted(set(got) | set(want))
                 if k not in got or k not in want or got[k]['dec'] != want[k]['dec']] + ['data %d, mu number %d: the enclosures do not intersect' % k for k in sorted(set(got) & set(want))
                 if not (got[k]['lo'] <= want[k]['hi'] and want[k]['lo'] <= got[k]['hi'])]


def application(J, path, X, R):
    """table, macros and section of the report for the job application; returns the table, the changed comparisons and lines for the summary"""
    cfgs, count, products = list(J['exp']), collections.Counter(), {}
    ours, newton = ([m for q in APP if q[1] in c for m in q[2]] for c in ('SQ', 'NP'))
    known = [r for r in J['runs'] if not np.isnan(r['slow'])]
    lines, changed, allspread = [], [], {'': [], 'Quiet': []}
    X.append((None, 'Application: App<problem><row><quantity>, App<problem>Quot<our row> = best Newton variant / this row (Best: best row with guarantee; Every: no guarantee), Quiet: without the disturbed runs'))
    body = {k[0]: [] for k in APP}
    for c in cfgs:
        P, D = 'App' + APPNAME[c[0]][0], J['data'].get(c, {})
        rf = os.path.join(path, 'reference_%s_%d_%g_%g.json' % (c[0], c[1], c[3], c[4]))
        ref = json.load(open(rf)) if os.path.exists(rf) else None
        R.append('### %s, %d^2 cells\n' % (APPNAME[c[0]][1], c[1]))
        if ref is None:
            R.append('**There is no %s: the decisions were not compared with the reference.**\n' % os.path.basename(rf))
        X.add(P + 'Problems', next((len(r['row']['rows']) for q in D.values() for r in q), np.nan))
        out, bad, plan = [], [], {m: q for q in APP for m in q[2]}
        for m in [m for q in APP for m in q[2] if m in D] + [m for m in D if m not in plan]:
            Q, k = D[m], plan.get(m)
            t, prod = np.array([r['t'] for r in Q]), sorted({r['prod'] for r in Q})
            quiet = [r['t'] for r in Q if not r['disturbed']]
            chk = [app_check(r['row'], ref) for r in Q]
            und, wrong = sum(len(a) for a, _ in chk), sum(len(b or ()) for _, b in chk)
            for r, (a, b) in zip(Q, chk):
                bad += ['%s: %s' % (r['key'], '; '.join(['undecided: ' + x for x in a] + (b or [])))] if a or b else []
            if k:
                count.update(Undecided=und, Wrong=wrong, **{'Undecided' + ('Newton' if k[1] in 'NP' else 'Ours'): und, 'Wrong' + ('Newton' if k[1] in 'NP' else 'Ours'): wrong})
                for sfx, x in (('', t), ('Quiet', quiet)):
                    allspread[sfx] += [max(x) / min(x)] if len(x) > 1 else []
            out.append([m, dict(S='our method', Q='our method', R='**no guarantee**', N='Newton', P='Newton').get(k and k[1], 'not in the plan, used nowhere'), len(Q), sum(r['disturbed'] for r in Q), '%s [%s, %s]' % (sec(np.median(t)), sec(t.min()), sec(t.max())),
                        '%.2f' % (t.max() / t.min()) if len(t) > 1 else '', sec(np.median(quiet)) if quiet and J['probed'] else '?', sec(np.median([r['row']['pde'] for r in Q])) if m[:5] != 'schur' else '', '/'.join(map(str, prod)),
                        '/'.join(map(str, sorted({len(r['row']['rows']) for r in Q}))), und, wrong if ref else '?', max(r['row']['stored'] for r in Q), '%.1f' % max(r['gb'] for r in Q)])
            if len(prod) > 1:
                bad.append('%s: the number of products is not the same in all runs' % m)
        R.append(md(['variant', 'class', 'passes', 'disturbed', 'seconds: median [min, max]', 'max / min', 'median without disturbed', 'PDE', 'products', 'problems', 'undecided', 'wrong', 'stored', 'GB'], out))
        R.append('Wrong or undecided decisions: %s\n' % ('none' if not bad else '\n\n' + '\n'.join('* ' + q for q in bad)))
        for name, cls, ms, _ in APP:
            t, m, _ = app_best(J, c, ms)
            use = any(q in J['exp'][c] for q in ms)
            pr = np.median([r['prod'] for r in D[m]]) if m else np.nan
            body[name].append(('--&--' if not use else sec(t) + '&' + (sec(t) if not m else '%.0f' % pr + ('$^*$' if name == 'Schur' else ''))))
            if use:
                x = [r['t'] for r in D[m]] if m else []
                for k, v in (('Sec', float(t)), ('Products', '%.0f' % pr if m else np.nan), ('Spread', float(max(x) / min(x)) if len(x) > 1 else np.nan), ('SecQuiet', float(app_best(J, c, ms, True)[0]) if J['probed'] else np.nan)):
                    X.add(P + name + k, '--' if v == np.inf else v)
        tab = []
        for name, ms in [('Best', ours)] + [(q[0], q[2]) for q in APP if q[1] in 'SQR']:
            o, left = [], []
            for quiet in (False, True):
                w, a = app_best(J, c, newton, quiet), app_best(J, c, ms, quiet)
                q0 = quot(w[0], a[0])
                q = q0 if w[2] and a[2] and (J['probed'] or not quiet) else np.nan
                X.add(P + 'Quot' + name + 'Quiet' * quiet, '$\\infty$' if q == np.inf else float(q) if q > 0 else {0.: '0', -1.: '--'}.get(q, np.nan))
                o.append(('%s %s' % (qmd(q), verdict(q)) if not np.isnan(q) else 'open' + (' (preliminary %s)' % qmd(q0) if not np.isnan(q0) and not quiet else ''), q))
                left.append((a[1], w[1]))
            tab.append([name + (' (no guarantee)' if name == 'Every' else ''), left[0][0], left[0][1], o[0][0], o[1][0]])
            (a, qa), (b, qb) = o
            if J['probed'] and not np.isnan(qa) and (verdict(qa) != verdict(qb) or (qa > 1) != (qb > 1)):
                n = [sum(not r['disturbed'] for r in D[m]) if m else '-' for m in left[0]]
                changed.append([label(c), 'task', name, a, b, '%s, %s' % tuple(n), 'verdict' if verdict(qa) != verdict(qb) else 'only the side of 1'])
        R.append("Quotients: time of the best Newton variant / time of our method (Best: best variant with guarantee)\n")
        R.append(md(['our method', 'variant', 'best Newton variant', 'all runs', 'without disturbed runs'], tab))
        lines.append('* Application, %s: best Newton variant (`%s`) / our best variant with guarantee (`%s`): %s; / two-level direction in every step, no guarantee: %s.' % (
            APPNAME[c[0]][1], tab[0][2], tab[0][1], tab[0][3], tab[-1][3]))
    nref = all(os.path.exists(os.path.join(path, 'reference_%s_%d_%g_%g.json' % (c[0], c[1], c[3], c[4]))) for c in cfgs)
    whole = all(v == 'ok' for v in J['state'].values())
    yes = lambda k, sure=True: 'no' if count[k] else 'yes' if sure and whole else np.nan
    for k in ('Undecided', 'Wrong', 'UndecidedOurs', 'WrongOurs', 'UndecidedNewton', 'WrongNewton'):
        X.add('App' + k, count[k] if nref or 'Und' in k else np.nan)
    for k, v in (('AllCertified', yes('Undecided')), ('AllAgree', yes('Wrong', nref)), ('Passes', span_of(passes(J, cfgs))), ('Runs', len(J['runs'])), ('Failed', sum(v.startswith('FAILED') for v in J['done'].values())),
                 ('Disturbed', sum(r['disturbed'] for r in known) if known else np.nan), ('DisturbedShare', share(sum(r['disturbed'] for r in known), len(known)) + '\\,\\%'), ('Changed', len([q for q in changed if q[-1] == 'verdict']) if J['probed'] else np.nan),
                 ('SpreadMax', float(max(allspread[''], default=np.nan))), ('SpreadMaxQuiet', float(max(allspread['Quiet'], default=np.nan)) if J['probed'] else np.nan)):
        X.add('App' + k, v)
    R.append("The decisions of our method are certified by its own bounds.  Newton's method is judged by the better one of its true gap and its own certificate, off the clock.  Products: with G and its adjoint on the finest grid; for `schur` inner iterations on this grid.\n")
    lines.append('* Application, decisions of all variants in the plan: %d undecided, %s.' % (count['Undecided'], '%d differ from the reference' % count['Wrong'] if nref else 'not compared with the reference'))
    n = next((r['row']['n'] for r in J['runs']), 0)
    ns = [len([m for m in q[2] if any(m in J['exp'][c] for c in cfgs)]) for q in APP]
    h = note(J, cfgs) + (r'\begin{table}[t]\centering\caption{Choice of $\mu$ by the discrepancy principle for four data sets, $%d^2$ cells and %d time steps, %s variables: seconds, and products with $G$ and $G^*$ on this grid, for all problems '
                         r'together. If $S$ is passed on, it is reduced to 10 Ritz vectors when its dimension reaches 20. Medians of %s passes, %s. For the reduced problem without preconditioner the best of %s forcing terms is shown, and for the Schur complement, which is available only for observation in the whole domain, the best of '
                         r'%s variants; $^*$: inner iterations on this grid in place of products. No bound: the bounds on the number of iterations do not cover this variant.}\label{tab:app}\small' + '\n') % (
        cfgs[0][1], cfgs[0][1], '{:,}'.format(n).replace(',', r'\,') if n else '?', span_of(passes(J, cfgs), word, ' to '), machine(J), word(ns[4]), word(ns[6]))
    h += r'\begin{tabular}{lrrrr}\toprule ' + ''.join(r'&\multicolumn{2}{c}{%s}' % APPNAME[c[0]][1] for c in cfgs) + r'\\\cmidrule(lr){2-3}\cmidrule(lr){4-5} method&seconds&products&seconds&products\\\midrule' + '\n'
    for name, cls, _, text in APP:
        h += ('\\midrule\n' if name == 'Reduced' else '') + '&'.join([text] + body[name]) + '\\\\\n'
    return h + r'\bottomrule\end{tabular}\end{table}' + '\n', changed, lines


def criterion(Z, cfgs, X):
    """three dimensions, PROTOCOL.md: span-alt is faster for a class if it is for both mu, gap 1e-6, finest grid"""
    out = []
    for name in ('par3d_term', 'par3d_term_time'):
        cs = [c for c in cfgs if c[0] == name and c[1] == max(q[1] for q in cfgs)]
        q = [Z[c]['q']['Alt'][2] for c in cs]
        yes = [verdict(x) in ('faster', 'only ours reached') for x in q]
        rest = ', '.join('mu = %.0e: %s %s' % (c[2], qmd(x), verdict(x)) for c, x in zip(cs, q))
        one = ''.join('mu = %.0e' % c[2] for c, y in zip(cs, yes) if y)
        if X is not None:
            X.add('LargeCriterion' + MACRO[name], np.nan if np.isnan(q).any() else sum(yes))
        out.append('`%s`: **%s** (%s)' % (name, 'open' if np.isnan(q).any() else 'yes, faster for both mu' if all(yes) else 'one mu only, ' + one if any(yes) else 'no', rest))
    return out


def rowtable(J, cfgs, Z, groups):
    """median [min, max] of the best variant of every class"""
    out = []
    for c in cfgs:
        for i in range(3):
            o = [label(c), T[i]]
            for g in groups:
                t, n, _ = Z[c]['best'][g]
                x = [r['t'][i] for r in J['data'][c][n[i]]] if n[i] else []
                o.append('%s [%s, %s] %s (%d)' % (sec(t[i]), sec(min(x)), sec(max(x)), n[i], len(x)) if x else sec(t[i]))
            q, q0 = Z[c]['q'], Z[c]['q0']
            out.append(o + ['%s %s' % (qmd(q[k][i]), verdict(q[k][i])) if not np.isnan(q[k][i]) else 'open' + (' (preliminary %s)' % qmd(q0[k][i]) if not np.isnan(q0[k][i]) else '') for k in compared(J)])
    return md(['row', 'gap'] + [dict(S='S best', Q='Q (alternating)', N='N', P='P', R='R, no guarantee').get(g, g) for g in groups] + ['quotient ' + k for k in compared(J)], out)


def changes(J, cfgs, Z, Zq):
    """comparisons whose verdict, or the side of 1, is different without the disturbed runs"""
    out = []
    for c in cfgs:
        for k in COMP[J['plan']]:
            for i in range(3):
                a, b = Z[c]['q'][k][i], Zq[c]['q'][k][i]
                if np.isnan(a) or verdict(a) == verdict(b) and (a > 1) == (b > 1):
                    continue
                left = [sum(not r['disturbed'] for r in J['data'][c][n]) if n else '-' for n in (Z[c]['best'][k][1][i], Z[c]['best']['NP'][1][i])]
                out.append([label(c), T[i], k, '%s %s' % (qmd(a), verdict(a)), '%s %s' % (qmd(b), verdict(b)), '%s, %s' % tuple(left), 'verdict' if verdict(a) != verdict(b) else 'only the side of 1'])
    return out


def tasks(J, R):
    """state of the job, disturbance, missing and failed tasks, doubts"""
    S, exp = J['starts'], J['expected']
    st = {k: J['done'].get(k, 'unfinished (running or stopped)' if any(s['key'] == k for s in S) else 'not started') for k in exp}
    n = collections.Counter('ok' if v == 'ok' else v.split(' (')[0] for v in st.values())
    if not J['done']:
        R.append('There is no done.txt: the state of the tasks is unknown.\n')
    whole = n['ok'] == len(exp)
    R.append('**%s** Tasks in the plan: %d; %s.  Processor: %s.  Nodes: %s.\n' % ('Complete.' if whole else 'NOT COMPLETE.', len(exp), ', '.join('%s: %d' % q for q in n.items()), J['cpu'], ', '.join(J['nodes']) or 'unknown'))
    bad = [k for k in exp if st[k] != 'ok' and st[k] != 'not started']
    if bad:
        R.append('Failed or unfinished tasks (a failed run is left out of the median; if all finished runs of a part or variant failed, it counts as "gap not reached"):\n\n' + '\n'.join('* %s: %s%s' % (k, st[k], J['log'].get(k, '')) for k in bad) + '\n')
    miss = [k for k in exp if st[k] == 'not started']
    if miss and J['done']:
        R.append('Not started: %d\n\n' % len(miss) + '\n'.join('* %s: %s' % (a, ', '.join(b)) for a, b in group(miss)) + '\n')
    gone = ['%s %s: %s' % (p, label(c), J['state'][c, p]) for c, ps in J['exp'].items() for p in ps if J['state'][c, p] != 'ok']
    if gone:
        R.append('Parts or variants without any result, their comparisons are open (missing) or lost (failed): %d%s\n' % (len(gone), '' if len(gone) > 40 else '\n\n' + '\n'.join('* ' + g for g in gone)))
    if J['notes']:
        R.append('Doubts about the raw data:\n\n' + '\n'.join('* ' + q for q in J['notes']) + '\n')
    if J['over']:
        R.append('Gaps reached only after the time limit of the protocol, counted as not reached:\n\n' + '\n'.join('* ' + q for q in J['over']) + '\n')
    R.append('### Disturbance\n')
    if not J['probed']:
        return R.append('There is no speed.txt: the disturbance is unknown, numbers without disturbed runs are printed as ??.\n')
    runs, q = [r for r in J['runs'] if not np.isnan(r['slow'])], J['rel']
    R.append('Rule: a run is disturbed if one of the two probes (memory, arithmetic) before it or before the next task is more than %.2f times the median of the job.  Medians: %.5f s (memory), %.5f s (arithmetic), from %d probes.\n' % (DISTURBED, *J['median'], len(q)))
    R.append('Probe / median, quantiles 50, 90, 99, 100 %%: memory %s; arithmetic %s.\n' % tuple(' '.join('%.2f' % x for x in np.nanpercentile(q[:, j], (50, 90, 99, 100))) for j in (0, 1)))
    R.append('Disturbed runs: %d of %d (%s %%); %d runs could not be assigned to a probe.  The probes do not see a disturbance that begins and ends within a run.\n' % (sum(r['disturbed'] for r in runs), len(runs), share(sum(r['disturbed'] for r in runs), len(runs)), len(J['runs']) - len(runs)))
    R.append(md(['pass', 'runs', 'disturbed'], [[p, sum(r['pas'] == p for r in runs), sum(r['pas'] == p and r['disturbed'] for r in runs)] for p in sorted({r['pas'] for r in runs})]))
    if runs and runs[-1]['key'] == S[-1]['key']:
        R.append('For the last run (%s) there is no probe after it.\n' % S[-1]['key'])


def group(keys):
    d = collections.OrderedDict()
    for k in keys:
        a = k.split()
        d.setdefault(' '.join(a[2:]), []).append(a[0] + ' ' + a[1])
    return d.items()


def tails(path):
    """last line of the output of every task (log.txt)"""
    d, k = {}, None
    for q in open(path, errors='replace') if os.path.exists(path) else ():
        if q.startswith('## '):
            k = q[3:].strip()
        elif q.strip() and k:
            d[k] = '; last output: `%s`' % q.strip()[:160]
    return d


def main(src, out):
    os.makedirs(out, exist_ok=True)
    X, R, done = Numbers(), ['# Results of the cluster jobs\n', 'Written by summarise.py.  `?` or open: not measured; `--`: gap not reached; quotient = time of the best Newton variant / time of our method.\n'], []
    JJ = {}
    for plan in ('table', 'large3d', 'application'):
        if os.path.isdir(os.path.join(src, plan)):
            JJ[plan] = load(os.path.join(src, plan), plan)
            JJ[plan]['log'] = tails(os.path.join(src, plan, 'log.txt'))
    extra = os.path.join(src, 'prox')
    if 'table' in JJ and os.path.isdir(extra):
        K = load(extra, 'table', 'prox')
        K['log'] = tails(os.path.join(extra, 'log.txt'))
    else:
        K = None
    if not JJ:
        sys.exit('no table/, large3d/ or application/ in ' + src)

    def write(f, s):
        s = re.sub(r'\.\}(\\label\{tab:)', r'}\1', s).replace('&rough&', '&disc.&')          # no full stop at the end of a caption
        open(os.path.join(out, f), 'w').write(s)
        done.append(f)

    changed, appendix, short, lines = {}, [], [], []
    R.append(None)
    for plan, J in JJ.items():
        cfgs = list(J['exp'])
        if plan == 'table' and K:
            R.append('## Job `prox`\n')
            tasks(K, R)
            control = combine(J, K)
            R.append('Control: full memory without proximal steps in this job and in the job `table`.  Rows with a larger difference than 10 % are not used.\n\n' + md(['row', 'passes', 'largest difference of the medians', 'used'], control))
        if plan == 'application':
            R.append('## Job `application`\n')
            tasks(J, R)
            tab, q, a = application(J, os.path.join(src, plan), X, R)
            write('tab_app.tex', tab)
            changed[plan] = q if J['probed'] else None
            lines += a
            continue
        Z, Zq = ({c: summary(J, c, quiet) for c in cfgs} for quiet in (False, True))
        R.append('## Job `%s`\n' % plan)
        tasks(J, R)
        fixed, groups = FIXED[plan], ('Full', 'S', 'Q', 'N', 'P', 'R') if plan == 'table' else ('S', 'Q', 'N', 'P', 'R')
        comp = compared(J)
        if plan == 'table':
            paper = [(q[0], int(q[1]), float(q[3]), q[4]) for q in (p.split() for p in open(os.path.join(drive.F, 'listTable.txt'))) if q]
            two = [[(c[0], c[1] * f // 2, c[2], c[3]) for f in (1, 2, 4)] for c in paper if '3d' not in c[0]]
            sets = [('Table of the paper', 'Tab', paper, comp)] + [('Two-dimensional rows, %s grid' % n.lower(), 'Grid' + n, [r[j] for r in two], ('Best', 'Full') + (('Prox',) if 'Prox' in comp else ())) for j, n in enumerate(('Coarse', 'Middle', 'Fine'))]
            write('tab_newton.tex', tab_newton(J, paper, Z))
            write('tab_grids.tex', tab_grids(J, two, Z))
            if 'Prox' in comp:
                write('tab_prox.tex', tab_prox(J, paper, Z))
        else:
            cfgs = sorted(cfgs, key=lambda c: (drive.CLASSES.index(c[0]), -c[2], c[1]))
            Ns = sorted({c[1] for c in cfgs})
            sets = [('Three dimensions, all grids', 'Large', cfgs, comp)] + [('Three dimensions, N = %d' % N, 'Large' + n, [c for c in cfgs if c[1] == N], comp) for N, n in zip(Ns, ('Coarse', 'Middle', 'Fine'))]
            write('tab_large3d.tex', tab_large3d(J, cfgs, Z))
            write('tab_large.tex', tab_large(J, cfgs, Z))
        for title, pre, cs, comps in sets:
            for k in comps:
                for sfx, z in (('', Z), ('Quiet', Zq))[:1 + J['probed']]:
                    s = [stats([z[c]['q'][k][i] for c in cs]) for i in range(3)]
                    short.append([title, LONG[k] + (' (fixed)' if k == fixed else ''), 'without disturbed' if sfx else 'all'] + ['%d / %d / %d' % (a['Faster'], a['Tie'], a['Slower']) + (' (%d open)' % a['Open'] if a['Open'] else '') + (
                        ' (%d neither)' % a['Neither'] if a['Neither'] else '') for a in s] + [' '.join(qmd(a['Geo']) for a in s)])
            block(J, X, R, title, pre, cs, Z, Zq, comps)
            if pre != 'Large':
                X.append((None, '%s: single quotients, best Newton variant / %s' % (title, LONG['Best' if plan == 'table' else 'Alt'])))
                for c in cs:
                    for i in range(3):
                        q = float(Z[c]['q']['Best' if plan == 'table' else 'Alt'][i])
                        X.add('%sQuot%s%sMu%s%s' % (pre, MACRO[c[0]] if plan == 'table' or c[0] != 'par3d_cyl' else 'Cyl', c[3].capitalize() if plan == 'table' else '', digit(c[2]), TN[i]), q if q > 0 and np.isfinite(q) else {0.: '0', np.inf: '$\\infty$', -1.: '--'}.get(q, np.nan))
        R.append('### All rows: best variant of every class\n\nmedian [min, max] variant (number of passes); classes: Full = full memory, S, Q = our method, N, P = Newton without and with the two-level preconditioner, R = without a guarantee, not counted\n')
        R.append(rowtable(J, cfgs, Z, groups))
        dif = [[label(c), T[i], '%s %s' % (qmd(Z[c]['q'][fixed][i]), verdict(Z[c]['q'][fixed][i])), '%s %s' % (qmd(Z[c]['q']['Best'][i]), verdict(Z[c]['q']['Best'][i])), Z[c]['best']['Best'][1][i]]
               for c in cfgs for i in range(3) if not np.isnan(Z[c]['q'][fixed][i]) and verdict(Z[c]['q'][fixed][i]) != verdict(Z[c]['q']['Best'][i])]
        R.append('### Rows where the fixed variant (%s) and the best variant with guarantee give a different verdict: %d\n' % (LONG[fixed], len(dif)))
        if dif:
            R.append(md(['row', 'gap', 'fixed variant', 'best variant', 'best variant is'], dif))
        two_ = [[label(c), T[i], sec(Z[c]['best']['R'][0][i]), Z[c]['best']['R'][1][i], sec(Z[c]['best']['Best'][0][i]), qmd(quot(Z[c]['best']['Best'][0][i], Z[c]['best']['R'][0][i])), qmd(quot(Z[c]['best']['NP'][0][i], Z[c]['best']['R'][0][i]))]
                for c in cfgs for i in range(3) if not np.isnan(Z[c]['best']['R'][0][i])]
        if two_:
            R.append('### Variants without a guarantee, not counted as our method anywhere\n')
            R.append(md(['row', 'gap', 'time', 'variant', 'our best with guarantee', 'that / this', 'Newton / this'], two_))
        if plan == 'large3d':
            R.append('### Criterion of the protocol: `span-alt` faster than the best Newton variant for `par3d_term` or `par3d_term_time` on the finest grid, gap 1e-6, both mu\n')
            X.append((None, 'criterion for three dimensions: number of values of mu (of 2) for which our method is faster'))
            a = criterion(Z, cfgs, X)
            b = criterion(Zq, cfgs, None) if J['probed'] else []
            R.append('\n'.join('* ' + q for q in a) + ('\n\nWithout disturbed runs:\n\n' + '\n'.join('* ' + q for q in b) if b else '') + '\n\nAll gaps:\n')
            lines += ['* Criterion for three dimensions, ' + q for q in a]
            crit = [c for c in cfgs if 'term' in c[0] and c[1] == max(q[1] for q in cfgs)]
            R.append(md(['row'] + list(T), [[label(c)] + ['%s %s' % (qmd(q), verdict(q)) for q in Z[c]['q']['Alt']] for c in crit]))
        changed[plan] = changes(J, cfgs, Z, Zq) if J['probed'] else None
        X.append((None, 'job %s as a whole' % plan))
        known = [r for r in J['runs'] if not np.isnan(r['slow'])]
        pre = 'JobTable' if plan == 'table' else 'JobLarge'
        for k, v in (('Runs', len(J['runs'])), ('Failed', sum(v.startswith('FAILED') for v in J['done'].values())), ('Disturbed', sum(r['disturbed'] for r in known) if known else np.nan),
                     ('DisturbedShare', share(sum(r['disturbed'] for r in known), len(known)) + '\\,\\%'), ('Changed', len({(q[0], q[1], q[2]) for q in changed[plan] if q[-1] == 'verdict'}) if J['probed'] else np.nan)):
            X.add(pre + k, v)
        a = []
        for c in cfgs:
            for v, Q in J['data'].get(c, {}).items():
                t = np.array([r['t'] for r in Q])
                p = [np.nanmedian(x) if np.isfinite(x).any() else np.nan for x in np.array([r['prod'] for r in Q]).T]
                a.append([label(c), v, kind(v)[0], len(Q), sum(r['disturbed'] for r in Q)] + ['%s [%s, %s]' % (sec(np.median(t[:, i])), sec(t[:, i].min()), sec(t[:, i].max())) for i in range(3)] + [' '.join('-' if np.isnan(x) else '%.0f' % x for x in p),
                          '%.1e' % max(r['gap'] if r['gap'] is not None else np.nan for r in Q) if v[:4] != 'span' or plan != 'table' else '', '%.2f' % np.median([r['gb'] for r in Q])])
        vs = collections.OrderedDict((v, kind(v)) for c in cfgs for v in J['data'].get(c, {}) if v.startswith('span'))
        appendix.append('## All variants of the job `%s`\n\nSpanCut variants and what is known: %s.\n\nProducts: with G and its adjoint on the finest grid; for `schur-*` Krylov iterations on all grids.\n' % (plan, '; '.join('`%s`: %s, %s' % (v, *k) for v, k in vs.items()))
                        + '\n' + md(['row', 'variant', 'class', 'passes', 'disturbed', '1e-2: median [min, max]', '1e-4', '1e-6', 'products', 'largest last gap', 'GB'], a))
    R.append('## Comparisons that change when the disturbed runs are left out\n')
    for plan, q in changed.items():
        R.append('`%s`: %s\n' % (plan, 'unknown, there is no speed.txt' if q is None else 'none' if not q else '%d, of these %d with another verdict' % (len(q), sum(a[-1] == 'verdict' for a in q))))
        if q:
            R.append(md(['row', 'gap', 'our method', 'all runs', 'without disturbed runs', 'undisturbed runs of the two variants', 'what changes'], q))
    R[2] = '## Summary\n\n' + '\n'.join(lines) + ('\n\n' if lines else '') if not short else '## Summary\n\n' + '\n'.join(lines) + '\n\nRows where our method is faster / tie / slower than the best Newton variant (faster: quotient of medians above %.1f), and geometric means of the quotients for the three gaps.\n\n' % FACTOR + md(
        ['rows', 'our method', 'runs', '1e-2', '1e-4', '1e-6', 'geometric means'], short)
    write('numbers.tex', '% written by summarise.py; tolerances: Two = 1e-2, Four = 1e-4, Six = 1e-6; ?? = not measured\n' + X.text())
    write('report.md', '\n'.join(R + appendix))
    print('written: ' + ', '.join(done))
    for plan, J in JJ.items():
        n = sum(J['done'].get(k) == 'ok' for k in J['expected'])
        print('%s: %d of %d tasks ended without error, %d runs read, %d remarks%s' % (plan, n, len(J['expected']), len(J['runs']), len(J['notes']), '' if n == len(J['expected']) else '   NOT COMPLETE, see report.md'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
