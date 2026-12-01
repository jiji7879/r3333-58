#!/usr/bin/env python3
"""Negative self-test for the registration audit (the "silently ignored" trap).

Builds a throwaway tree and checks that
  1. a clean mini-tree passes,
  2. a NEW public theorem with no `#print axioms` FAILS (so additions cannot be
     ignored just because every `#print axioms` that exists resolves),
  3. a declaration registered from ROOT namespace is accepted by the namespace-
     aware reader and missed by the naive `K58.*`-prefix filter.
Exit 0 iff all three hold.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.join(HERE, 'audit_registration.py')
LOG = "does not depend on any axioms"

def run(tree, base):
    times = os.path.join(tree, 'times.txt')
    r = subprocess.run([sys.executable, AUDIT, '--tree', tree, '--log',
                        os.path.join(tree, 'log.txt'), '--times', times,
                        '--baseline', base],
                       capture_output=True, text=True)
    return r.returncode, r.stdout

def main():
    tmp = tempfile.mkdtemp(prefix='regselftest-', dir=HERE)
    try:
        os.makedirs(os.path.join(tmp, 'K58'))
        open(os.path.join(tmp, 'order.txt'), 'w').write('T\nCheck\n')
        open(os.path.join(tmp, 'times.txt'), 'w').write('MOD T rc=0 0.1s\nMOD Check rc=0 0.1s\n')
        open(os.path.join(tmp, 'log.txt'), 'w').write(
            f"'K58.ok' {LOG}\n'root_ok' {LOG}\n")
        src = os.path.join(tmp, 'K58', 'T.lean')
        open(src, 'w').write("namespace K58\ntheorem ok : True := trivial\nend K58\n"
                             "theorem root_ok : True := trivial\n")
        open(os.path.join(tmp, 'K58', 'Check.lean'), 'w').write(
            "#print axioms K58.ok\n#print axioms root_ok\n")
        base = os.path.join(tmp, 'base.json')
        subprocess.run([sys.executable, AUDIT, '--tree', tmp, '--log',
                        os.path.join(tmp, 'log.txt'), '--times',
                        os.path.join(tmp, 'times.txt'), '--baseline', base,
                        '--update-baseline'], capture_output=True, text=True)
        rc, out = run(tmp, base)
        assert rc == 0, f"clean tree should pass\n{out}"
        print("SELFTEST 1 ok: clean mini-tree passes")

        open(src, 'a').write("theorem sneaky : True := trivial\n")
        rc, out = run(tmp, base)
        assert rc == 1 and 'sneaky' in out, f"new unregistered theorem not caught\n{out}"
        print("SELFTEST 2 ok: new unregistered theorem fails the gate")

        # naive prefix-only registry would miss root_ok
        targets = [l.split()[2] for l in open(os.path.join(tmp, 'K58', 'Check.lean'))
                   if l.startswith('#print axioms')]
        naive = {t for t in targets if t.startswith('K58.')}
        assert 'root_ok' not in naive and 'K58.ok' in naive
        print("SELFTEST 3 ok: root-namespace registration invisible to a K58.*-prefix filter")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    sys.exit(main())
