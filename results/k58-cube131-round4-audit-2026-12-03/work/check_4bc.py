"""The 4bc_111 guarded job: clause-level model check, graph invariants, hashes.

The formula is review131/strengthened/4bc_111_guarded.cnf.gz (the manifest-bound
'second recommended job', UNKNOWN at 650k conflicts there). Two independent kissat
4.0.4 runs (4bc_a.log.gz, 4bc_b.log.gz) returned SATISFIABLE; 4bc_model.bits is the
model of the first. This script re-checks it clause by clause and computes the
red-graph invariants. Independence bounds are in 4bc_red_alpha* / 4bc_D_alpha2*.
"""
import gzip, hashlib, itertools, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sat_check import scan, invariants, graph
from indep_check import build, solve

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
GZ = REPO/'.ultramath/smx71kety/m8/work/review131/strengthened/4bc_111_guarded.cnf.gz'
HERE = Path(__file__).resolve().parent
sys.stdout.reconfigure(line_buffering=True)


def main():
    comp = hashlib.sha256(GZ.read_bytes()).hexdigest()
    raw = GZ.read_bytes()
    rawsha = hashlib.sha256(gzip.decompress(raw)).hexdigest()
    print('4bc_111_guarded.cnf.gz compressed', comp, '\n                        raw       ', rawsha)
    assert comp == 'd3d6c9ef6e056662928b8d6fcdc3623e178fb3040cb874d17e6749402e0c3554', comp
    assert rawsha == '78f14ec8637c3439b97b9614b22b965690e7b81ae71a4c216f328b4b554c5b57', rawsha
    plain = HERE/'4bc_111_guarded.cnf'
    plain.write_bytes(gzip.decompress(raw))
    bits = (HERE/'4bc_model.bits').read_bytes()
    r = scan(plain, bits, '4bc model vs 4bc_111_guarded.cnf')
    assert r['unsatisfied'] == 0
    plain.unlink()
    adj = graph(bits)
    inv = invariants(adj, '4bc red graph')
    Wm = adj[1] | adj[2] | adj[3]
    D = set(range(58)) - Wm - {1, 2, 3}
    print('|AuBuC|', len(Wm), '0 in it', 0 in Wm, '|D|', len(D))
    out = {'guarded_gz_sha256': comp, 'guarded_raw_sha256': rawsha, 'sat': r,
           'model_bits_sha256': hashlib.sha256(bits).hexdigest(),
           'model_bits_bytes': len(bits), 'invariants': inv,
           'mark_union': len(Wm), 'zero_in_union': 0 in Wm, 'D_size': len(D),
           'alpha_red': 18, 'alpha_red_basis': '4bc_red_alpha_at19.cnf UNSAT, drat-trim s VERIFIED',
           'alpha_D': 15, 'alpha_D_basis': '4bc_D_alpha2_at16.cnf UNSAT, drat-trim s VERIFIED'}
    (HERE/'4bc_report.json').write_text(json.dumps(out, indent=1)+'\n')
    print('wrote 4bc_report.json')


main()
