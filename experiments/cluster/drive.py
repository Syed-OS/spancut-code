"""Runs the tasks of a plan one after the other, one process at a time on one fixed core, and can be stopped and started again.
usage: drive.py PLAN OUTDIR HOURS       PLAN: table, large3d or application (tasks below)
A finished task is noted in OUTDIR/done.txt and is not run again.  No task is started if it might not end within HOURS.
Every pass runs all tasks, so that slow changes of the machine affect all methods in the same way.  The node is shared: before every task a short
fixed computation is timed on the same core (speed.txt), which shows when other programs disturb the measurements.  All runs in OUTDIR must come
from the same type of processor."""
import os
import subprocess
import sys
import time

H = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(H, '..', 'fem_newton')


def table(out, parts='SNP'):
    """the table of the paper: the sixteen problems on their grid (5 passes), on the next coarser and the next finer one (3 passes, two dimensions)"""
    rows = [q.split() for q in open(os.path.join(F, 'listTable.txt')) if q.strip()]
    grid = lambda r, f: [r[0], str(int(r[1]) * f // 2), str(int(r[2]) * f // 2)] + r[3:]
    for p in range(1, 6):
        for f, passes, lim in ((2, 5, 900), (1, 3, 600), (4, 3, 5400)):
            if p > passes:
                continue
            for r in rows:
                if '3d' in r[0] and f != 2:
                    continue                                          # large3d.py
                g = grid(r, f)
                for part in parts.replace('P', ''):
                    yield ['pass%d' % p, part] + g, [os.path.join(F, 'headtohead.py'), out, part] + g, lim, {}
                if 'P' in parts:
                    yield ['pass%d' % p, 'P'] + g, [os.path.join(F, 'twolevel.py'), out] + g, lim, dict(LIMIT='120' if f == 4 else '20')


def prox(out):
    """the same problems, grids and passes with proximal steps; every task also repeats full memory without them, to compare with the job `table`"""
    return table(out, 'X')


PROBE = """import time, numpy as np
a, b, c = np.ones(1 << 23), np.ones(1 << 23), np.ones((600, 600))
def t(f):
    s = []
    for _ in range(5):
        q = time.perf_counter(); f(); s.append(time.perf_counter() - q)
    return sorted(s)[2]
print('%.5f %.5f' % (t(lambda: np.add(a, b, out=a)), t(lambda: c @ c)))"""


def free_core():
    """a core of this job, if possible one whose second hardware thread also belongs to this job"""
    mine = os.sched_getaffinity(0)
    for c in sorted(mine):
        try:
            q = open('/sys/devices/system/cpu/cpu%d/topology/thread_siblings_list' % c).read().strip()
        except OSError:
            break
        both = {i for r in q.split(',') for i in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)}
        if both <= mine:
            return c
    return min(mine)


CLASSES = ('par3d_term', 'par3d_term_time', 'par3d_cyl', 'par3d_cyl_time')
SPAN, RED = ('span', 'span-alt', 'span-two'), ('newton', 'newton-two-a', 'newton-two-b')


def large3d(out):
    for p in range(1, 4):
        for N, passes, lim in ((16, 3, 60), (32, 3, 300), (64, 3, 2400)):
            if p > passes:
                continue
            for name in CLASSES:
                for mu in ('1e-3', '1e-4'):
                    g = [name, str(N), mu, 'smooth']
                    last = ('schur-prox',) if 'term' in name else ('schur-a', 'schur-b', 'schur-path')
                    if N == 64:                                       # the variants without two-level directions or preconditioner only once
                        last = last if p == 1 else last[-1:]
                    for v in (('reference',) if p == 1 else ()) + (SPAN if N < 64 or p == 1 else SPAN[1:]) + (RED if N < 64 else RED[1:]) + last:
                        yield ['pass%d' % p, v] + g, [os.path.join(H, 'large3d.py'), out, v] + g + [str(2 * lim if v == 'reference' else lim)], 2 * lim + 900, {}


def application(out):
    """the source identification of the paper (128^2 cells, 128 steps, four data sets), all methods, three passes; the reference solutions must be in OUTDIR"""
    s = 'spancut,nest1,reuse,keep10'
    both = ['spancut,nested', s, s + ',ml.5,alt', s + ',ml.5', 'newton,delta,eta.3', 'newton,delta,eta.1', 'newton,delta,eta.3,ml.2,finest,ctol1e-1']
    for p in range(1, 4):
        for name, methods in (('par_partial', both), ('par_cyl', both + ['schur,dilu1', 'schur,dilu4', 'schur,chol1', 'schur,chol1,eta.3'])):
            for m in methods:
                g = [name, '128', m, 'early', '0-3', '0.05', '1.02']
                yield ['pass%d' % p] + g, [os.path.join(H, '..', 'application', 'run_path.py'), os.path.dirname(out)] + g, 1800, {}


def main(plan, outdir, hours):
    os.makedirs(outdir, exist_ok=True)
    t0, core = time.time(), free_core()
    cpu = next((q.split(':')[1].strip() for q in open('/proc/cpuinfo') if q.startswith('model name')), '?')
    mach = os.path.join(outdir, 'machine.txt')
    if os.path.exists(mach) and open(mach).readline().strip() != cpu:
        sys.exit('STOPPED: the earlier runs come from the processor %s, this node has %s' % (open(mach).readline().strip(), cpu))
    if not os.path.exists(mach):
        open(mach, 'w').write(cpu + '\n')
    env1 = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    pin = lambda: os.sched_setaffinity(0, {core})
    print('node %s, %s, core %d of %d' % (os.uname().nodename, cpu, core, len(os.sched_getaffinity(0))), flush=True)
    done = os.path.join(outdir, 'done.txt')
    seen = {q.split('\t')[0] for q in open(done)} if os.path.exists(done) else set()
    left = 0
    for key, cmd, lim, env in dict(table=table, prox=prox, large3d=large3d, application=application)[plan](os.path.join(outdir, 'runs.jsonl')):
        key = ' '.join(key)
        if key in seen:
            continue
        if time.time() - t0 + lim > 3600 * hours:                      # a shorter task may still fit
            left += 1
            continue
        q = subprocess.run([sys.executable, '-c', PROBE], capture_output=True, text=True, env=env1, preexec_fn=pin).stdout.strip()
        with open(os.path.join(outdir, 'speed.txt'), 'a') as f:            # time, seconds for memory and for arithmetic, load, node, task
            f.write('%.0f\t%s\t%.1f\t%s\t%s\n' % (time.time(), q, os.getloadavg()[0], os.uname().nodename, key))
        a = time.time()
        with open(os.path.join(outdir, 'log.txt'), 'a') as log:
            log.write('## %s\n' % key)
            log.flush()
            try:
                s = subprocess.run([sys.executable] + cmd, stdout=log, stderr=subprocess.STDOUT, timeout=lim, cwd=F, env=dict(env1, **env), preexec_fn=pin).returncode
            except subprocess.TimeoutExpired:
                s = 'time limit'
        with open(done, 'a') as f:
            f.write('%s\t%s\t%.0f s\n' % (key, 'ok' if s == 0 else 'FAILED (%s)' % s, time.time() - a))
        print('%6.0f s  %-60s %s' % (time.time() - t0, key, 'ok' if s == 0 else 'FAILED (%s)' % s), flush=True)
    print('ALL TASKS DONE' if not left else '%d TASKS LEFT: submit the same job again, it goes on where it stopped' % left)


if __name__ == '__main__':
    main(sys.argv[1], os.path.abspath(sys.argv[2]), float(sys.argv[3]))
