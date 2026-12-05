"""Run one X_0 case of k0_cert.py as DIMACS through the cadical binary.

Usage: python3 k0_one.py a b [c]     (vertices of X_0 besides 0)
Prints 'UNSAT', 'SAT', or 'UNKNOWN' (time limit).
"""
import sys, subprocess, os, tempfile
import k0_cert as K

def main():
    vs = [int(t) for t in sys.argv[1:]]
    X0 = tuple(sorted(set([0] + vs)))
    top, cl, _ = K.build(X0)
    if top is None:
        print('UNSAT', ' '.join(map(str, X0)), '(constant contradiction)', flush=True)
        return
    fd, path = tempfile.mkstemp(suffix='.cnf', dir=os.path.dirname(os.path.abspath(__file__)))
    with os.fdopen(fd, 'w') as f:
        f.write(f'p cnf {top} {len(cl)}\n')
        for c in cl:
            f.write(' '.join(map(str, c)) + ' 0\n')
    try:
        r = subprocess.run(['cadical', '-q', '-t', '600', path], capture_output=True, text=True)
        out = (r.stdout or '') + (r.stderr or '')
        if r.returncode == 20 or 's UNSATISFIABLE' in out:
            verdict = 'UNSAT'
        elif r.returncode == 10 or 's SATISFIABLE' in out:
            verdict = 'SAT'
        else:
            verdict = 'UNKNOWN'
        print(verdict, ' '.join(map(str, X0)), flush=True)
    finally:
        os.unlink(path)

if __name__ == '__main__':
    main()
