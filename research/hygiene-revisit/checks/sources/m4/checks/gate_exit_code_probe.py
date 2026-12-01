#!/usr/bin/env python3
"""Exit-code accounting probe for tools/admission (read-only use of tracked code).

Question: is the admission decision bound to what a *checker* returned, or only
to numbers the record asserts?  Five variants of the same shipped evidence:

  V0  shipped receipt, unchanged                  (baseline reproducibility)
  V1  armA_drat.verify.rc 0 -> 1 (drat-trim REJECTED the DRAT proof)
  V2  record: certificate.checker_exit 20 -> 0    (drat-trim's real success code)
  V3  record: runs[].status VERIFIED_UNSAT -> UNSAT (bare solver verdict)
  V4  record: certificate.checker_exit 20 -> None (checker killed / timed out)
  V5  record: treatment replay rc 20 -> 137       (checker SIGKILLed)

V0-V1 go through the shipped adapters (adapters.py) so the normalisation step is
exercised; V2-V5 mutate the already-normalised record and only re-run the gate.
No tracked file is modified: every variant is written under this member dir.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
MINE = ROOT / '.ultramath/smx59ueb4/m4'
WORK = MINE / 'fixtures/gate'
RAW = ROOT / 'results/next-directions-2026-11-28/lrat/coordinator-receipt.json'
REC = ROOT / 'results/next-directions-2026-11-28/admission/records/lrat-single.json'
ADAPTERS = ROOT / 'tools/admission/adapters.py'
GATE = ROOT / 'tools/admission/gate.py'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def gate(path, trust='single_checker'):
    run = subprocess.run([sys.executable, str(GATE), str(path), '--trust', trust,
                          '--mode', 'audit', '--json'], capture_output=True, text=True)
    verdict = json.loads(run.stdout) if run.stdout.strip().startswith('{') else {}
    fails = [c['rule'] + ':' + c['detail'] for c in verdict.get('checks', [])
             if c['status'] != 'pass']
    return {'exit': run.returncode, 'decision': verdict.get('decision'),
            'blocking': verdict.get('blocking', []), 'nonpass': fails,
            'stderr': run.stderr.strip()[:300]}


def adapt(receipt, out):
    run = subprocess.run([sys.executable, str(ADAPTERS), 'lrat', str(receipt),
                          '--trust', 'single_checker', '--out', str(out)],
                         capture_output=True, text=True)
    return {'exit': run.returncode, 'stderr': run.stderr.strip()[:300], 'record': str(out),
            'record_sha256': sha(out) if Path(out).is_file() else None}


def summarise(record):
    rec = json.loads(Path(record).read_text())
    cert = rec.get('certificate') or {}
    return {'checker_exit': cert.get('checker_exit'), 'cert_status': cert.get('status'),
            'runs': sorted({r['status'] for r in rec.get('runs', [])}),
            'baseline_status': [r['status'] for r in rec.get('runs', []) if r['arm'] == 'baseline'],
            'treatment_status': [r['status'] for r in rec.get('runs', []) if r['arm'] == 'treatment']}


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    report = {'probe': 'admission exit-code accounting',
              'hashes': {'adapters.py': sha(ADAPTERS), 'gate.py': sha(GATE),
                         'raw_receipt': sha(RAW), 'shipped_record': sha(REC)},
              'variants': {}}

    # V0: shipped receipt through the shipped adapter, then the gate.
    raw = json.loads(RAW.read_text())
    v0r = WORK / 'v0-receipt.json'; v0r.write_text(json.dumps(raw, indent=1) + '\n')
    v0out = WORK / 'v0-record.json'; a = adapt(v0r, v0out)
    report['variants']['V0_adapter_shipped'] = {'adapter': a, 'record': summarise(v0out),
                                                'gate': gate(v0out),
                                                'record_sha256': sha(v0out)}

    # V1: drat-trim REJECTED the DRAT proof (verify.rc 0 -> 1) -- same solver rc 20.
    raw1 = json.loads(RAW.read_text())
    for case in raw1['cases'].values():
        case['armA_drat']['verify']['rc'] = 1
    v1r = WORK / 'v1-receipt-verify-rejected.json'
    v1r.write_text(json.dumps(raw1, indent=1) + '\n')
    v1out = WORK / 'v1-record.json'; a1 = adapt(v1r, v1out)
    report['variants']['V1_drat_check_failed'] = {'adapter': a1, 'record': summarise(v1out),
                                                  'gate': gate(v1out),
                                                  'record_sha256': sha(v1out)}

    # V2-V5: mutate the normalised record only.
    base = json.loads(REC.read_text())

    def variant(name, mutate):
        rec = json.loads(json.dumps(base))
        mutate(rec)
        path = WORK / f'{name}.json'
        path.write_text(json.dumps(rec, indent=1, sort_keys=True) + '\n')
        report['variants'][name] = {'record': summarise(path), 'gate': gate(path),
                                    'record_sha256': sha(path)}

    def v2(rec):
        rec['certificate']['checker_exit'] = 0

    def v3(rec):
        for r in rec['runs']:
            r['status'] = 'UNSAT'

    def v4(rec):
        rec['certificate']['checker_exit'] = None

    def v5(rec):
        rec['certificate']['checker_exit'] = 137

    def v6(rec):
        for r in rec['runs']:
            if r['arm'] == 'treatment':
                r['status'] = 'CHECK_FAILED'

    def v7(rec):
        for r in rec['runs']:
            if r['arm'] == 'treatment':
                r['status'] = 'CHECK_FAILED'
        rec['certificate']['status'] = 'CHECK_FAILED'

    def v8(rec):
        # The gate never binds checker_exit to the checker's own convention: name
        # drat-trim (success 0, no exit-20 path) yet keep checker_exit 20.
        rec['certificate']['checker_sha256'] = \
            '48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce'

    variant('V2_checker_exit_zero_drattrim_success', v2)
    variant('V3_bare_solver_status_UNSAT', v3)
    variant('V4_checker_exit_none_timeout', v4)
    variant('V5_checker_exit_137_sigkill', v5)
    variant('V6_treatment_replay_rejected', v6)
    variant('V7_treatment_and_cert_rejected', v7)
    variant('V8_drattrim_checker_with_exit20', v8)

    # Cross-checked trust: does the second checker see what V1 broke?
    for name in ('v0-record.json', 'v1-record.json'):
        path = WORK / name
        report['variants'][f'cross_checked_{name}'] = {'record': summarise(path),
                                                       'gate': gate(path, 'cross_checked'),
                                                       'record_sha256': sha(path)}

    out = MINE / 'checks/gate-exit-code-probe.json'
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + '\n')
    for name, v in report['variants'].items():
        g = v['gate']
        print(f"{name:42s} cert_exit={v['record']['checker_exit']!s:5s} "
              f"runs={','.join(v['record']['runs'])[:28]:28s} "
              f"decision={g['decision']} exit={g['exit']} "
              f"blocking={','.join(g['blocking'])}")
    print('\nwrote', out)


if __name__ == '__main__':
    main()
