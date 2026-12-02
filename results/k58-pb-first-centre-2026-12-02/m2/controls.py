#!/usr/bin/env python3
"""Solver-free controls for compact.py; all construction is in the m2 namespace."""
import collections, itertools, json, time
import compact
from compact import PAIRS15, REPS, AUT, T15, PERMS, ordered_pair
import pb58c, pb58w


def truth_value(model, lit):
    return model[abs(lit)] if lit > 0 else not model[abs(lit)]


def violations(f, model, limit=3):
    ans = []
    for no, cl in enumerate(f.cl):
        if not any(truth_value(model, lit) for lit in cl):
            ans.append((no, cl))
            if len(ans) >= limit: break
    return ans


def physical_model(f, case, a, active, y_mapping=None):
    """A total valuation with exactly one physical colour on every edge."""
    A, cells, outside, pinned_link, pc = compact.case_data('U', case)
    model = [False] * (f.top + 1)
    # Harmless default on non-chart edges; every chart/pinned edge is overridden.
    for u, v in f.pairs: model[f.e(u, v, 1)] = True
    for ci, X in enumerate(cells):
        for x in X:
            for c in range(4): model[f.e(0, x, c)] = False
            model[f.e(0, x, ci)] = True
    for (u, v), q in pc.items():
        for c in range(4): model[f.e(u, v, c)] = False
        model[f.e(u, v, q)] = True
    for x in outside:
        for c in range(4): model[f.e(a, x, c)] = False
        model[f.e(a, x, 0 if x in active else 1)] = True
    return model


def chart_valuation(f, a, case, root_role, role_to_host):
    k, pi, i0 = case
    A, cells, outside, pinned_link, pc = compact.case_data('U', case)
    active = set(role_to_host.values())
    assert active == {0} | pinned_link
    model = physical_model(f, case, a, active)
    key_f = pb58w.F(58)
    sel, tc, y = compact.allocate_witness(key_f, a, outside)
    assert f.top == key_f.top == 7584
    for x in sel.values(): model[x] = False
    model[sel[k, pi]] = True
    for i, j in PAIRS15:
        for c in range(3): model[tc[i, j, c]] = False
        model[tc[i, j, PERMS[pi][T15[k][i][j]]]] = True
    for x in y.values(): model[x] = False
    for i, v in role_to_host.items(): model[y[v, i]] = True
    assert role_to_host[root_role] == 0
    return model, (sel, tc, y), pc


def make_original_and_compact(case, a=2):
    A, cells, outside, pinned_link, pc = compact.case_data('U', case)
    old = pb58w.F(58); old.witness(a, outside)
    new = pb58w.F(58)
    compact.compact_witness(new, a, outside, pinned_link, pc)
    # The unit pins used to justify the replacement are explicit in both formulas.
    for (u, v), q in sorted(pc.items()):
        old.cl.append([old.e(u, v, q)]); new.cl.append([new.e(u, v, q)])
    return old, new, outside


def identity_controls():
    receipts = []
    full_checked = 0
    for k in 'UT':
        for pi in range(6):
            for i0 in REPS[k]:
                case = (k, pi, i0)
                A, cells, outside, link, pc = compact.case_data('U', case)
                m, nxt, place = T15[k], {1: 0, 2: 0, 3: 0}, {i0: 0}
                for j in range(15):
                    if j == i0: continue
                    c = PERMS[pi][m[i0][j]] + 1
                    place[j] = cells[c][nxt[c]]; nxt[c] += 1
                assert set(place.values()) == {0} | link
                # Allocate keys on a disposable object, then reset it after use.
                old, new, outside = make_original_and_compact(case)
                top = new.top
                model, _, _ = chart_valuation(new, 2, case, i0, place)
                assert len(model) == top + 1
                bad = violations(new, model, 1)
                assert not bad, (case, bad)
                # All 72 genuine identity embeddings, including both T15 kinds.
                full_checked += 1
                if pi == 0 and i0 == REPS[k][0]:
                    old_model, _, _ = chart_valuation(old, 2, case, i0, place)
                    assert not violations(old, old_model, 1)
                del old, new, model
                receipts.append({'case': case, 'identity': 'accepted'})
    return full_checked, receipts


def normalization_controls():
    checked = 0
    for k in 'UT':
        pi, i0 = 0, REPS[k][0]
        case = (k, pi, i0)
        A, cells, outside, link, pc = compact.case_data('U', case)
        m, nxt, place = T15[k], {1: 0, 2: 0, 3: 0}, {i0: 0}
        for j in range(15):
            if j == i0: continue
            c = PERMS[pi][m[i0][j]] + 1
            place[j] = cells[c][nxt[c]]; nxt[c] += 1
        old, new, outside = make_original_and_compact(case)
        top = new.top
        for g in AUT[k]:
            # Position i maps to host place[g[i]].  The root role is g^-1(i0).
            moved = {i: place[g[i]] for i in range(15)}
            old_root = next(i for i, v in moved.items() if v == 0)
            old_model, _, _ = chart_valuation(old, 2, case, old_root, moved)
            assert not violations(old, old_model, 1), (k, g, old_root)
            # Choose h carrying old_root to the canonical representative i0.
            h = next(h for h in AUT[k] if h[old_root] == i0)
            hinv = [0] * 15
            for i in range(15): hinv[h[i]] = i
            normalized = {i: moved[hinv[i]] for i in range(15)}
            assert normalized[i0] == 0
            model, _, _ = chart_valuation(new, 2, case, i0, normalized)
            assert not violations(new, model, 1), (k, g, old_root, h)
            checked += 1
        del old, new
    return checked


def literal_allocation_controls():
    case = ('U', 0, 0)
    A, cells, outside, link, pc = compact.case_data('U', case)
    a = 2
    one = pb58w.F(58); one.witness(a, outside)
    two = pb58w.F(58)
    sel, tc, y = compact.allocate_witness(two, a, outside)
    compact.emit_shared_witness(two, a, outside, sel, tc, y)
    assert one.top == two.top and one.cl == two.cl
    old_n = len(one.cl)
    new = pb58w.F(58)
    compact.compact_witness(new, a, outside, link, pc)
    assert one.top == new.top == 7584
    return {'original_witness_clauses': old_n, 'compact_witness_clauses': len(new.cl),
            'saving': old_n-len(new.cl), 'variables_each': one.top-6612,
            'shared_encoder_ordered_identity': True}


def directed_polarity_controls():
    case = ('U', 0, 0)
    k, pi, root = case
    A, cells, outside, link, pc = compact.case_data('U', case)
    m, nxt, place = T15[k], {1: 0, 2: 0, 3: 0}, {root: 0}
    for j in range(15):
        if j == root: continue
        c = PERMS[pi][m[root][j]] + 1
        place[j] = cells[c][nxt[c]]; nxt[c] += 1
    old, new, outside = make_original_and_compact(case)
    # Force an off-orbit root role: rejected by the guard, but normalization above
    # proves that this is only auxiliary symmetry breaking, not a lost model.
    g = next(g for g in AUT[k] if g[root] != root)
    offroot = g[root]
    swapped = {i: place[g[i]] for i in range(15)}
    # Use root = g^-1(original root), not necessarily offroot; find one explicitly.
    actual_old_root = next(i for i, v in swapped.items() if v == 0)
    assert actual_old_root != root
    off_model, _, _ = chart_valuation(old, 2, case, actual_old_root, swapped)
    assert not violations(old, off_model, 1)
    new_off_model, _, _ = chart_valuation(new, 2, case, actual_old_root, swapped)
    assert violations(new, new_off_model, 1)
    del off_model, new_off_model
    # Swap two active hosts in different root cells.  This preserves the bijection
    # but is a deliberately wrong host arm relative to at least one's pinned spoke.
    i, j = next((i, j) for i in range(15) if place[i] != 0
                for j in range(15) if place[j] != 0
                and pc[ordered_pair(0, place[i])] != pc[ordered_pair(0, place[j])])
    wrong = dict(place); wrong[i], wrong[j] = wrong[j], wrong[i]
    model, _, _ = chart_valuation(new, 2, case, root, wrong)
    old_model, _, _ = chart_valuation(old, 2, case, root, wrong)
    assert violations(new, model, 1) and violations(old, old_model, 1)
    # Deliberately change a physical chart edge while retaining its case pin;
    # this tests that the support replacement cannot float free of the case units.
    u, v = next((place[i], place[j]) for i, j in PAIRS15 if root not in (i, j))
    q = pc[ordered_pair(u, v)]; q2 = 1 + q % 3
    good_model, _, _ = chart_valuation(new, 2, case, root, place)
    assert not violations(new, good_model, 1)
    bad_model = good_model[:]
    bad_model[new.e(u, v, q)] = False; bad_model[new.e(u, v, q2)] = True
    assert violations(new, bad_model, 1)
    return {'off_orbit_old_accept_new_reject_then_normalizable': True,
            'wrong_arm_both_reject': [place[i], place[j]],
            'wrong_colour_and_pin_reject': [u, v, q, q2]}


def main():
    t = time.monotonic(); out = {}
    out['literal_allocation'] = literal_allocation_controls()
    identities, receipt = identity_controls(); out['identity_embeddings_accepted'] = identities
    out['automorphic_models_reconstructed'] = normalization_controls()
    out['negative_controls'] = directed_polarity_controls()
    out['elapsed_seconds'] = time.monotonic()-t
    print(json.dumps(out, sort_keys=True, indent=2))
    with open('control_receipt.json', 'w') as h:
        json.dump({'summary': out, 'identities': receipt}, h, sort_keys=True, indent=2)

if __name__ == '__main__': main()
