"""Independent audit of every closure this member claims.

For each verified record in data/records.jsonl:
  1. rebuild the formula from scratch (case index + the stored placement literals),
     and compare its sha256 with the recorded cnf_sha256;
  2. decompress the retained DRAT, compare its sha256 with the recorded proof_sha256,
     and check it against the rebuilt formula with drat-trim;
  3. check the placement itself in plain Python (colours in {0,2,3}, pins respected,
     no monochromatic triangle) and that the record's literals are exactly the unpinned
     placement literals of that placement;
  4. for a `neg` record, check that its single clause is not a unit of the base formula
     (i.e. the formula is not the parent in disguise).

Then check that every newly closed case lies in one of the eight hard blocks and is not one of
the 18 previously certified cases.

Writes data/audit.log, data/audit_summary.json and data/closures.json.
"""
import gzip, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.ultramath/smx2ohdb1/m6/src')
import k58, lib, forms, pilot

PREVIOUS = {1089, 1090, 1092, 1093, 1094, 1095, 1096, 1097, 1099, 1100, 1102, 1103, 1104,
            1105, 1106, 1107, 1108, 1109}          # the 18 row-level closures of 30 Nov
HARD = [set(range(1024, 2048)), set(range(14336, 15360)), set(range(16384, 17408)),
        set(range(17408, 18432)), set(range(32768, 33792)), set(range(64512, 65536)),
        set(range(104416, 105408)), set(range(115328, 116320))]
SKIP = {(1100, 'units')}      # previously certified, 598 MB cadical proof; not part of the claim


def load():
    recs = {}
    for l in open(pilot.REC):
        if not l.strip():
            continue
        r = json.loads(l)
        if not (r['result'] == 'UNSAT' and r.get('verified')):
            continue
        recs[(r['case'], r['kind'])] = r
    return recs


def rebuild(r):
    i, kind = r['case'], r['kind']
    u = forms.units_of(i)
    if kind == 'units':
        extra = []
    else:
        extra = r.get('extra_clauses')
        if extra is None:
            p, _ = pilot.placement_of(i)
            L = forms.placement_literals(i, p)
            extra = [[x] for x in L] if kind == 'pos' else [[-x for x in L]]
    extra = [[int(x) for x in cl] for cl in extra]
    path = '%s/audit_%d_%s.cnf' % (lib.SCRATCH, i, kind)
    forms.row_formula(path, [[x] for x in u] + extra)
    return path, u, extra


def check(r):
    i, kind = r['case'], r['kind']
    out = {'case': i, 'kind': kind, 'problems': []}
    path, u, extra = rebuild(r)
    if lib.sha(path) != r['cnf_sha256']:
        out['problems'].append('cnf sha mismatch')
    out['cnf_sha256'] = r['cnf_sha256']
    # placement checks
    if kind in ('pos', 'neg'):
        p, _ = pilot.placement_of(i)
        ok, why = pilot.check_placement(i, p)
        if not ok:
            out['problems'].append('placement invalid: ' + why)
        L = forms.placement_literals(i, p)
        want = L if kind == 'pos' else [-x for x in L]
        got = [cl[0] for cl in extra] if kind == 'pos' else extra[0]
        if sorted(want) != sorted(got):
            out['problems'].append('record literals != unpinned placement literals')
        out['clause_len'] = len(got)
        if kind == 'neg':
            base_units = set(u)
            if any(-x in base_units for x in got):
                out['problems'].append('neg clause contains a negated base unit')
            rowunits = {cl[0] for cl in (tuple(map(int, l.split()[:-1])) for l in lib.cnf_lines(lib.ROW)[1]) if len(cl) == 1}
            if any(-x in rowunits for x in got):
                out['problems'].append('neg clause contains a negated row unit')
    # proof
    gz = '%s/%s.drat.gz' % (pilot.PROOF, '%s%d_%s' % (kind, i, 'v1'))
    if not os.path.exists(gz):
        out['problems'].append('proof file missing')
        return out
    plain = '%s/audit_%d_%s.drat' % (lib.SCRATCH, i, kind)
    with gzip.open(gz, 'rb') as s, open(plain, 'wb') as d:
        while True:
            b = s.read(1 << 20)
            if not b:
                break
            d.write(b)
    h = lib.sha(plain)
    out['proof_sha256'] = h
    out['proof_gz'] = os.path.basename(gz)
    if h != r['proof_sha256']:
        out['problems'].append('proof sha mismatch')
    v = subprocess.run([lib.DRATTRIM, path, plain, '-t', '1200'], capture_output=True, text=True)
    out['drat_verified'] = 's VERIFIED' in v.stdout
    if not out['drat_verified']:
        out['problems'].append('drat-trim did not verify')
    out['drat_tail'] = (v.stdout or '').strip().split('\n')[-1][:100]
    os.unlink(plain)
    os.unlink(path)
    return out


if __name__ == '__main__':
    recs = load()
    jobs = [r for (c, k), r in sorted(recs.items()) if (c, k) not in SKIP]
    print('auditing %d verified records (%d skipped as previously certified)' % (len(jobs), len(SKIP)), flush=True)
    res = []
    with ThreadPoolExecutor(4) as ex:
        for n, o in enumerate(ex.map(check, jobs), 1):
            res.append(o)
            print('%4d/%d  case %5d %-5s  %s %s' % (n, len(jobs), o['case'], o['kind'],
                  'OK' if not o['problems'] else 'PROBLEM', o['problems']), flush=True)
    bad = [o for o in res if o['problems']]
    closed_units = sorted({o['case'] for o in res if o['kind'] == 'units'})
    new = [c for c in closed_units if c not in PREVIOUS]
    hard = [c for c in new if any(c in b for b in HARD)]
    summary = {'verified_records': len(res), 'problems': len(bad), 'problem_list': bad,
               'closed_cases_units': closed_units, 'previously_certified': sorted(set(closed_units) & PREVIOUS),
               'new_closures': new, 'new_closures_in_hard_blocks': hard,
               'new_outside_hard_blocks': [c for c in new if c not in hard],
               'two_sided': [o for o in res if o['kind'] in ('pos', 'neg')],
               'records_file': 'data/records.jsonl'}
    json.dump(summary, open(lib.DATA + '/audit_summary.json', 'w'), indent=2)
    print('\nverified records %d, problems %d' % (len(res), len(bad)))
    print('closed (units) %d, new %d, all new inside hard blocks: %s' % (len(closed_units), len(new), len(hard) == len(new)))
    print('two-sided records:', [(o['case'], o['kind'], o['drat_verified']) for o in res if o['kind'] in ('pos', 'neg')])
