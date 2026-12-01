#!/usr/bin/env python3
"""Final receipt audit; never treats a timeout as a closure."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
M1 = json.loads((HERE / 'manifest.json').read_text())
M2 = json.loads((HERE / 'outside-manifest.json').read_text())
V2 = json.loads((HERE / 'outside-verify.json').read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert M1['base_sha256'] == M2['source_sha256']
    base = HERE / 'out/case1149-base.cnf'
    assert sha(base) == 'b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17'
    old = REPO / '.ultramath/smx47wwcm/m1/out/row1149_pinned.cnf'
    assert base.read_bytes() == old.read_bytes()

    formula_info = {}
    for name, rec in M1['formulas'].items():
        formula_info[name] = rec
    for name, rec in M2['formulas'].items():
        formula_info[name] = rec
    for name, rec in formula_info.items():
        assert sha(HERE / (rec.get('cnf') or rec.get('path'))) == rec['sha256']
    assert V2['status'] == 'PASS'
    assert V2['pair_counter_networks_isomorphic'] == 78
    assert V2['triple_counter_networks_isomorphic'] == 286
    assert V2['pair_semantic_q_assignments_checked'] == 3964
    assert V2['triple_active_boundary_checks'] == 25075
    sharp = json.loads((HERE / 'sharpness.json').read_text())
    assert sharp['status'] == 'PASS' and sharp['sum_of_cardinalities'] == 25

    runs = {
        'case1149-x18-atmost14': ('logs/case1149-x18-run.receipt',
                                  'logs/case1149-x18-cadical.log'),
        'case1149-x19-atmost14': ('logs/case1149-x19-run.receipt',
                                  'logs/case1149-x19-cadical.log'),
        'case1149-D2-clique13': ('logs/case1149-D2-clique13-run.receipt',
                                 'logs/case1149-D2-clique13-cadical.log'),
        'case1149-D2-outside3': ('logs/case1149-D2-outside3-run.receipt',
                                 'logs/case1149-D2-outside3-cadical.log'),
        'case1149-D23-rainbow-full': ('logs/case1149-D23-rainbow-full-run.receipt',
                                      'logs/case1149-D23-rainbow-full-cadical.log'),
    }
    run_records = {}
    for name, (receipt, log) in runs.items():
        receipt_text = (HERE / receipt).read_text()
        log_text = (HERE / log).read_text()
        assert 'limit_seconds=600' in receipt_text
        assert re.search(r'^returncode=0$', receipt_text, re.M)
        assert 's SATISFIABLE' not in log_text and 's UNSATISFIABLE' not in log_text
        assert not re.search(r'^s ', log_text, re.M)
        assert 'total real time since initialization:' in log_text
        assert re.search(r'total real time since initialization:\s+600\.00', log_text)
        expected_sha = formula_info[name + '.cnf']['sha256']
        assert 'cnf_sha256=' + expected_sha in receipt_text
        run_records[name] = {
            'cnf_sha256': expected_sha, 'solver': 'CaDiCaL 2.1.2',
            'cap_seconds': 600, 'exit_code': 0, 'status': 'OPEN / UNKNOWN, no verdict line',
            'trace': 'incomplete; deleted; not a certificate',
            'receipt': receipt, 'log': log,
        }

    # No retained partial proof can accidentally be mistaken for a certificate.
    assert not list((HERE / 'work').glob('*.drat'))
    assert not list((HERE / 'work').glob('*.drat.gz'))

    lean = (HERE / 'lean-build.log').read_text()
    axiom_lines = [s for s in lean.splitlines() if 'depends on axioms:' in s]
    assert len(axiom_lines) == 6
    expected_names = {
        'K58.triple_outside_three', 'K58.triple_restricted_outside_three',
        'K58.lemmaD_three_outside_eight',
        'K58.lemmaD_three_restricted_outside_eight',
        'K58.sum_cards_twenty_five_of_pairwise_union_three',
        'K58.outside_sender_family_incidence_twenty_five',
    }
    assert {s.split("'")[1] for s in axiom_lines} == expected_names
    assert all('[propext, Classical.choice, Quot.sound]' in s for s in axiom_lines)
    assert 'sorry' not in (HERE / 'Parent1149D.lean').read_text()
    assert 'native_decide' not in (HERE / 'Parent1149D.lean').read_text()

    # Reconstruct the accepted previous union and establish that 1149 had not
    # already been closed.  This is a scope check, not a new ledger update.
    pkg = REPO / 'results/k58-pin-node-closures-2026-11-30'
    closed = set()
    for name in ('rup58754.json', 'ac40425.json', 'direct18.json',
                 'bare-core-222.json', 'new-cases.json'):
        closed.update(json.loads((pkg / name).read_text()))
    closed.update({13319, 63495})
    closed.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
    closed.update({1634, 1166, 1825, 1828})
    assert len(closed) == 65790 and 1149 not in closed

    summary = {
        'status': 'STRUCTURAL PROOF AND EXACT ENCODING PASS; ALL SOLVER PILOTS OPEN',
        'parent_case': 1149, 'new_exclusions': 0,
        'total_exclusions_unchanged': 65790,
        'effective_cases_remaining_unchanged': 28738,
        'open_hard_parents_unchanged': 8061,
        'frozen_cover_certified_unchanged': 101594,
        'frozen_cover_open_unchanged': 11585,
        'lean_theorems': sorted(expected_names),
        'lean_axioms': ['propext', 'Classical.choice', 'Quot.sound'],
        'aggregate_incidence_lower_bound': 25,
        'aggregate_incidence_bound_sharp_abstractly': True,
        'main_formula': {
            'cnf': 'out/case1149-D23-rainbow-full.cnf',
            'sha256': M2['formulas']['case1149-D23-rainbow-full.cnf']['sha256'],
            'variables': 81651, 'clauses': 314908,
            'pair_constraints': 78, 'guarded_rainbow_triples': 286,
        },
        'independent_encoding_audit': 'outside-verify.json',
        'runs': run_records,
        'unrun_built_formulas': ['case1149-D2-unsplit.cnf'],
        'perfect_balance_used': False,
        'timeout_used_as_evidence': False,
        'lemmaL_row_profile_cover_or_Ramsey_claim': False,
        'scope': 'Exact D2/D3 structural strengthening of open parent 1149; no closure because every solver verdict is UNKNOWN.',
    }
    (HERE / 'final-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
