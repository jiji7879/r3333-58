"""Walk down the pinning ladder for U (14,7): pin a prefix of the verified U (14,6)
witness's B-arm, leave the rest of B and the whole 7-slot short arm free, with a
sound lex symmetry break inside each free block.  SAT would decide U (14,7).

usage: pinladder.py <pin_counts,comma> <cap> [template_tag]
"""
import sys, os, json, subprocess, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enc

TEMPL = 'k15_template_Uminus_aut10_m4.col'
CAD = '/opt/lean/bin/cadical'


def run(npin, cap, tag):
    B = json.load(open('wit/Uminus_14_6.json'))['words'][:14]
    fix = B[:npin]
    blocks = []
    if npin < 14:
        blocks.append((npin, 14))
    blocks.append((14, 21))
    out = f'cnf/pin{npin}_sort_{tag}.cnf'
    C, N, pool = enc.build(TEMPL, [14, 7], xt=True, extra=False,
                           fix=fix, sort_blocks=blocks, out=out)
    drat = f'out/pin{npin}_{tag}.drat'
    t0 = time.time()
    r = subprocess.run([CAD, '-q', '-t', str(cap), '--binary=false',
                        '--checkproof=1', out, drat],
                       capture_output=True, text=True)
    dt = time.time() - t0
    st = 'SAT' if r.returncode == 10 else 'UNSAT' if r.returncode == 20 else 'UNKNOWN'
    rec = {'npin': npin, 'blocks': blocks, 'cnf': out, 'status': st,
           'secs': round(dt, 1), 'cap': cap, 'vars': C.nv,
           'clauses': len(C.clauses),
           'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest()}
    print(f"npin={npin} blocks={blocks} vars={C.nv} cls={len(C.clauses)} -> {st} "
          f"{dt:.1f}s (cap {cap})", flush=True)
    if st == 'SAT':
        open(f'wit/pin{npin}_{tag}.model', 'w').write(r.stdout)
    elif st == 'UNSAT':
        pass
    else:
        os.remove(drat) if os.path.exists(drat) else None
    return rec


def main():
    counts = [int(t) for t in sys.argv[1].split(',')]
    cap = int(sys.argv[2])
    tag = sys.argv[3] if len(sys.argv) > 3 else 'ladder'
    recs = []
    for n in counts:
        rec = run(n, cap, tag)
        recs.append(rec)
        json.dump(recs, open(f'out/pinladder_{tag}.json', 'w'), indent=1)
        if rec['status'] == 'SAT':
            print("SAT -- stopping")
            break
        if rec['status'] == 'UNKNOWN':
            print("UNKNOWN -- stopping (cap recorded; not a verdict)")
            break


main()
