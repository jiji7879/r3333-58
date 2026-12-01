"""Decide soundly-restricted U (14,7) sub-instances: pin the 21 words of a
definition-level candidate object in the EXACT plain U (14,7) CNF and let CaDiCaL
satisfy every clause (cells, coverage, pair rule, T, XT, E5, E6, and the cardinality
gadgets).  SAT of a sub-instance proves SAT of the exact instance.

usage: pincheck_U7.py <wits.json> <hits.json> <n> <cap>
  wits.json : the (14,6) witness (20 words)
  hits.json : indices of extension candidates (from extend_one.py)
"""
import sys, os, json, subprocess, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enc

TEMPL = 'k15_template_Uminus_aut10_m4.col'
CAD = '/opt/lean/bin/cadical'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    witf, hitf, nmax, cap = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    base = json.load(open(witf))['words']
    Wl = json.load(open('wit/words_U.json'))['words']
    hits = json.load(open(hitf))['hit_indices'][:nmax]
    os.makedirs('cnf/pin', exist_ok=True)
    os.makedirs('out', exist_ok=True)
    results = []
    for j, idx in enumerate(hits):
        words = base + [Wl[idx]]
        cn = f'cnf/pin/U7_pin_{idx}.cnf'
        C, N, pool = enc.build(TEMPL, [14, 7], xt=True, extra=False,
                               fix=words, out=cn)
        t0 = time.time()
        r = subprocess.run([CAD, '-q', '-t', str(cap), '--binary=false',
                            '--checkproof=1', cn, f'out/proof_pin_{idx}.drat'],
                           capture_output=True, text=True)
        dt = time.time() - t0
        st = ('SAT' if r.returncode == 10 else 'UNSAT' if r.returncode == 20
              else 'UNKNOWN')
        print(f"[{j}] word {idx} {''.join(map(str, Wl[idx]))} -> {st} "
              f"({dt:.1f}s, rc={r.returncode})", flush=True)
        results.append({'idx': idx, 'word': Wl[idx], 'status': st, 'secs': round(dt, 1),
                        'cnf': cn, 'sha256': sha(cn), 'rc': r.returncode})
        if st == 'SAT':
            with open(f'wit/pin_U7_{idx}.model', 'w') as f:
                f.write(r.stdout)
            with open(f'log/pin_U7_{idx}.log', 'w') as f:
                f.write(r.stdout + '\n--- STDOUT END ---\n' + r.stderr)
            json.dump({'words': words, 'hits': results},
                      open('out/pincheck_U7_result.json', 'w'))
            print("SAT model saved to", f'wit/pin_U7_{idx}.model')
            return
        if st == 'UNDEC':
            pass
        os.remove(f'out/proof_pin_{idx}.drat') if os.path.exists(f'out/proof_pin_{idx}.drat') else None
    json.dump({'hits': results}, open('out/pincheck_U7_result.json', 'w'))


main()
