#!/usr/bin/env python3
"""Exit-code / verdict protocol guard for K58 checker evidence (adoption candidate).

The defect it closes: every checker in this tree signals success with a different
exit code, and one of them (lrat-trim) also exits 0 *without* verifying.  Code
that tests a single constant -- `checker_exit == 20`, or `rc in (0, 1)` -- or that
derives a status from the *solver's* exit code is therefore unsound in a way that
no amount of hashing fixes:

    checker     sha256 (this VM)                    success            failure
    drat-trim   48891f3f9dfccbbebfc6a21fa9e6daa6...  0 + `s VERIFIED`   1 + `s NOT VERIFIED`, 255 = unopenable
    lrat-trim   f1eb1a4486274c35f4accf7bc13b595c...  20 + `s VERIFIED`  1 (reject/parse), 0 = silently did not verify

Two vacuity traps, both measured on this VM:

  * a formula already refutable by unit propagation verifies under drat-trim with
    a 0-byte proof, rc 0, and NO marker line at all -- indistinguishable from a
    real check by (rc, `s VERIFIED`) alone;
  * a formula containing an explicit empty clause makes drat-trim print
    `c trivial UNSAT`, `s VERIFIED`, and exit *1*.

So the guard requires, for a refutation status: a known checker (by sha256), that
checker's own success pair, no vacuity marker, and a vacuity probe (empty proof on
the same CNF) that does NOT verify.  Anything else -- unknown checker, timeout,
SIGKILL, solver-only exit code, missing artifact -- is not a closure.

Usage:
    python3 guard_exit_code_protocol.py --selftest
    python3 guard_exit_code_protocol.py --receipt RECEIPT.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
FIX = ROOT / '.ultramath/smx59ueb4/m4/fixtures/exit-codes'
DRAT = ROOT / 'tools/color-resolved-wallcc/bin/drat-trim'
LRAT = ROOT / '.ultramath/smx06hpp8/m5/.scratch/tools/lrat-trim-423194927df747528d5b7364806b5b77b2660c12/lrat-trim'

# Exit conventions are keyed by the checker BINARY, never by a global constant.
CONVENTIONS = {
    '48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce': {
        'name': 'drat-trim', 'success_rc': {0}, 'vacuous_marker': None},
    'f1eb1a4486274c35f4accf7bc13b595cfdbcf2d7c9aa6b46fb281f19d0d52895': {
        'name': 'lrat-trim', 'success_rc': {20}, 'vacuous_marker': None,
        'no_verdict_marker': 'no empty clause added'},
    # drat-trim in the "explicit empty clause in the input" corner: rc 1 with a marker.
}

VERIFIED_LINE = 's VERIFIED'
NOT_VERIFIED_LINE = 's NOT VERIFIED'
TRIVIAL_MARKER = 'c trivial UNSAT'
OPEN_EXITS = {None, 124, 137, -9, -15}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lines(text):
    return {ln.strip().lstrip('\r') for ln in text.splitlines()}


def classify(checker_sha, rc, text, vacuity_probed=False):
    """Return (status, reason).  Fail-closed on anything unrecognised."""
    conv = CONVENTIONS.get(checker_sha)
    if conv is None:
        return 'UNKNOWN_CHECKER', f'no exit convention for checker sha {checker_sha[:12]}'
    ls = lines(text)
    if rc in OPEN_EXITS:
        return 'OPEN', f'checker did not terminate normally (rc={rc})'
    if TRIVIAL_MARKER in ls:
        return 'VACUOUS_INPUT', 'checker reports c trivial UNSAT: the formula was already inconsistent'
    if conv['vacuous_marker'] and any(conv['vacuous_marker'] in ln for ln in ls):
        return 'VACUOUS_INPUT', f"checker reports {conv['vacuous_marker']!r}: nothing was checked"
    if conv.get('no_verdict_marker') and any(conv['no_verdict_marker'] in ln for ln in ls):
        # lrat-trim found no empty clause: it checked nothing, so this is a rejection
        # (and it exits 0 here, which is why a bare exit-code test cannot be used).
        return 'REJECTED', f"checker reports {conv['no_verdict_marker']!r}: nothing was checked"
    if NOT_VERIFIED_LINE in ls:
        return 'REJECTED', 's NOT VERIFIED'
    if VERIFIED_LINE not in ls:
        # lrat-trim's rc 0 with no verdict line is a silent non-verification.
        return 'REJECTED', f"exit {rc} without `{VERIFIED_LINE}`"
    if rc not in conv['success_rc']:
        return 'REJECTED', f"`{VERIFIED_LINE}` but exit {rc} not in {sorted(conv['success_rc'])} for {conv['name']}"
    if not vacuity_probed:
        return 'UNPROBED', 'verified, but the formula was not probed for vacuity'
    return 'VERIFIED', f"{conv['name']} exit {rc} with `{VERIFIED_LINE}` and a non-vacuous formula"


def probe_formula(checker, cnf, empty_proof=None):
    """True if the CNF is refuted with a 0-byte proof (i.e. the formula itself is
    the certificate, so any 'proof' is vacuous)."""
    empty = Path(empty_proof) if empty_proof else FIX / 'empty.drat'
    r = subprocess.run([str(checker), str(cnf), str(empty)], capture_output=True, text=True)
    text = r.stdout + r.stderr
    sha_c = sha(checker)
    status, why = classify(sha_c, r.returncode, text, vacuity_probed=True)
    return status == 'VERIFIED', {'rc': r.returncode, 'status': status, 'reason': why}


def audit_run(label, checker, cnf, proof, expect):
    got = subprocess.run([str(checker), str(cnf), str(proof)], capture_output=True, text=True)
    text = got.stdout + got.stderr
    vacuous, _ = probe_formula(checker, cnf)
    status, why = classify(sha(checker), got.returncode, text, vacuity_probed=True)
    if vacuous and status == 'VERIFIED':
        status, why = 'VACUOUS_INPUT', 'verified with an empty proof too: the CNF is the certificate'
    ok = status == expect
    return {'case': label, 'expected': expect, 'got': status, 'pass': ok, 'reason': why,
            'exit': got.returncode, 'checker_sha256': sha(checker),
            'cnf_sha256': sha(cnf), 'proof_sha256': sha(proof),
            'proof_bytes': Path(proof).stat().st_size}


def selftest():
    cnf = FIX / 'php43.cnf'; sat = FIX / 'sat.cnf'
    proof = FIX / 'php43.drat'; trunc = FIX / 'php43-truncated.drat'
    empty = FIX / 'empty.drat'; garbage = FIX / 'garbage.drat'
    trivial = FIX / 'trivial-unsat.cnf'; up = FIX / 'up-unsat.cnf'
    emptyclause = FIX / 'emptyclause.cnf'
    h7 = ROOT / '.ultramath/smx06hpp8/m5/.scratch/runs/H7/input.cnf'
    h7b = ROOT / '.ultramath/smx06hpp8/m5/.scratch/runs/H7/b-trimmed.lrat'
    h7a = ROOT / '.ultramath/smx06hpp8/m5/.scratch/runs/H7/a-elab-trimmed.lrat'
    cases = [
        ('drat: valid PHP(4,3) proof', DRAT, cnf, proof, 'VERIFIED'),
        ('drat: truncated proof', DRAT, cnf, trunc, 'REJECTED'),
        ('drat: empty proof', DRAT, cnf, empty, 'REJECTED'),
        ('drat: garbage proof', DRAT, cnf, garbage, 'REJECTED'),
        ('drat: proof checked against a SAT formula', DRAT, sat, proof, 'REJECTED'),
        ('drat: trivial-UNSAT CNF, empty proof', DRAT, trivial, empty, 'VACUOUS_INPUT'),
        ('drat: UP-refutable CNF, empty proof', DRAT, up, empty, 'VACUOUS_INPUT'),
        ('drat: explicit empty clause in CNF', DRAT, emptyclause, empty, 'VACUOUS_INPUT'),
        ('lrat: real H7 trimmed native LRAT', LRAT, h7, h7b, 'VERIFIED'),
        ('lrat: real H7 drat-trim-elaborated LRAT', LRAT, h7, h7a, 'REJECTED'),
        ('lrat: real H7 CNF, empty proof (rc 0, no verdict)', LRAT, h7, empty, 'REJECTED'),
    ]
    rows = [audit_run(*c) for c in cases]
    bad = [r for r in rows if not r['pass']]
    out = ROOT / '.ultramath/smx59ueb4/m4/checks/guard-selftest.json'
    out.write_text(json.dumps({'rows': rows}, indent=1) + '\n')
    for r in rows:
        print(f"{'ok ' if r['pass'] else 'FAIL'} {r['case']:48s} exit={r['exit']:>4} "
              f"{r['got']:14s} {r['reason'][:52]}")
    print(f"\n{len(rows) - len(bad)}/{len(rows)} guard cases as expected -> {out}")
    return 1 if bad else 0


def audit_receipt(path):
    """Derive each arm's status from a checker run; never from the solver's exit code."""
    rec = json.loads(Path(path).read_text())
    rows = []
    for cid, case in sorted(rec.get('cases', {}).items()):
        for arm, raw_key in (('baseline', 'armA_drat'), ('treatment', 'armB_native_lrat')):
            arm_rec = case.get(raw_key) or {}
            witness = None
            if arm == 'baseline':
                witness = arm_rec.get('verify')
            else:
                replays = ((arm_rec.get('check') or {}).get('replays') or {})
                witness = replays.get('replay')
            if not isinstance(witness, dict):
                rows.append({'case': cid, 'arm': arm, 'status': 'NO_CHECKER_WITNESS',
                             'solver_rc': arm_rec.get('rc'),
                             'note': 'status could only come from the solver exit code'})
                continue
            proof_path = witness.get('cmd', [None, None, None])[2] if len(witness.get('cmd', [])) else None
            checker_path = witness.get('cmd', [None])[0]
            log_path = witness.get('log')
            text = Path(log_path).read_text(errors='replace') if log_path and Path(log_path).is_file() else ''
            checker_sha = sha(checker_path) if checker_path and Path(checker_path).is_file() else None
            artifact = None
            declared = {v for v in (arm_rec.get('sha256'),
                                    (arm_rec.get('check') or {}).get('trimmed_sha256'),
                                    (arm_rec.get('elaboration') or {}).get('trimmed_sha256'))
                        if isinstance(v, str)}
            if proof_path and Path(proof_path).is_file():
                h = sha(proof_path)
                artifact = {'proof_sha256': h, 'matches_a_declared_sha256': h in declared,
                            'declared': sorted(declared)}
            vacuous = None
            if checker_path and Path(checker_path).is_file() and proof_path:
                cnf = witness.get('cmd', [None, None])[1]
                if cnf and Path(cnf).is_file():
                    vacuous, _ = probe_formula(Path(checker_path), Path(cnf))
            if checker_sha is None:
                status, why = 'CHECKER_ARTIFACT_MISSING', f'checker binary not present: {checker_path}'
            else:
                status, why = classify(checker_sha, witness.get('rc'), text,
                                       vacuity_probed=vacuous is not None)
                if vacuous:
                    status, why = 'VACUOUS_INPUT', 'empty proof also verifies on this CNF'
            if artifact is None:
                status, why = 'ARTIFACT_PRUNED', f'proof named in the receipt is gone: {proof_path}'
            rows.append({'case': cid, 'arm': arm, 'status': status, 'reason': why,
                         'solver_rc': arm_rec.get('rc'), 'checker_rc': witness.get('rc'),
                         'checker_sha256': checker_sha, 'artifact': artifact,
                         'arm_sha256': arm_rec.get('sha256')})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--receipt')
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.receipt:
        rows = audit_receipt(args.receipt)
        for r in rows:
            print(json.dumps(r))
        return 0 if all(r['status'] == 'VERIFIED' for r in rows) else 1
    ap.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
