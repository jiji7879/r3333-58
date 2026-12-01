#!/usr/bin/env python3
"""Registration audit for the K58 Lean development (item D, direction D3).

Authority = the kernel run recorded by `k58lean/forced_build.sh`: one `lean -j1 -o`
per module of `order.txt`, in order, with every `.olean` removed first.  This
script only reads that run's log plus the sources; it never builds anything.

Hard gates (any failure => exit 1):
  G1  every module of order.txt built with rc=0, Check included
  G2  no elaboration error, no 'sorry' / sorryAx in the log
  G3  every printed axiom set is a subset of {propext, Classical.choice, Quot.sound}
  G4  every `#print axioms X` LIVE in an order.txt module produced a line for
      exactly X (catches registrations swallowed by comments and silent renames)

Regression gate (G5, compare mode):
  the set of public theorems/lemmas that no `#print axioms` registers is frozen in
  a baseline; a *new* unregistered declaration fails the run.

Usage:
  python3 audit_registration.py --tree k58lean --log k58lean/forced_build.log \
      --times k58lean/forced_build.log.times --baseline baseline.json
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_axioms import parse as parse_axioms

STANDARD = {'propext', 'Classical.choice', 'choice', 'Quot.sound'}
DECL = re.compile(
    r'^(?P<mods>(?:@\[[^\n]*?\]\s*|private\s+|protected\s+|noncomputable\s+|'
    r'partial\s+|unsafe\s+|nonrec\s+)*)'
    r'(?P<kind>theorem|lemma|def|abbrev|opaque|instance|structure|inductive|class)\s+'
    r'(?P<name>[^\s:({\[]+)')
NS = re.compile(r'^namespace\s+(\S+)\s*$')
END = re.compile(r'^end(?:\s+(\S+))?\s*$')

def strip_comments(text):
    out, depth, i, n, line = [], 0, 0, len(text), []
    while i < n:
        if depth == 0 and text.startswith('/-', i):
            depth, i = 1, i + 2; continue
        if depth and text.startswith('/-', i):
            depth, i = depth + 1, i + 2; continue
        if depth and text.startswith('-/', i):
            depth, i = depth - 1, i + 2; continue
        if depth == 0 and text.startswith('--', i):
            j = text.find('\n', i); i = n if j < 0 else j; continue
        c = text[i]
        if c == '\n':
            out.append(''.join(line)); line = []
        elif depth == 0:
            line.append(c)
        i += 1
    out.append(''.join(line))
    return out

def declarations(path):
    """[(full_name, kind, line, private)] for one source file.

    Tracks BOTH `namespace` and `section`: `end Foo` closes either, and a
    section-only toggle would pop an enclosing namespace and shift every later
    name (M7.lean declares `M_ge_seven` inside `namespace K58 / section Final`,
    so a namespace-only tracker reports it at root)."""
    lines = strip_comments(open(path, encoding='utf-8', errors='replace').read())
    stack, res = [], []          # stack entries: [name, is_namespace]
    for no, raw in enumerate(lines, 1):
        s = raw.strip()
        m = NS.match(s)
        if m:
            stack.append([m.group(1), True]); continue
        m = re.match(r'^section(?:\s+(\S+))?\s*$', s)
        if m:
            stack.append([m.group(1) or '', False]); continue
        m = END.match(s)
        if m:
            name = m.group(1)
            if name:
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == name:
                        del stack[i:]; break
                else:
                    if stack: stack.pop()
            elif stack:
                stack.pop()
            continue
        m = DECL.match(s)
        if not m: continue
        nm = m.group('name').strip('«»')
        if not nm or nm[0] in ':_[]()': continue
        prefix = [n for n, is_ns in stack if is_ns]
        full = '.'.join(prefix + [nm]) if prefix else nm
        res.append((full, m.group('kind'), no, 'private' in m.group('mods')))
    return res

def print_targets(path):
    """(live, dead) #print axioms targets, with the namespace in force at each.

    An unqualified target is resolved against the enclosing `namespace`, which is
    how Lean resolves it; a prefix-only scan misses these, and a scan that
    assumes the printed name equals the written name mis-resolves every
    root-namespace declaration."""
    text = open(path, encoding='utf-8', errors='replace').read()
    stack, live, dead, seen = [], [], [], set()
    for line in text.splitlines():
        s = line.strip()
        m = NS.match(s)
        if m:
            stack.append(m.group(1)); continue
        if END.match(s):
            if stack: stack.pop()
            continue
        m = re.match(r'^#print axioms\s+(\S+)\s*$', s)
        if m:
            t = m.group(1).strip()
            live.append(('.'.join(stack + [t]) if stack else t, t))
            seen.add(t)
    for m in re.finditer(r'#print axioms\s+(\S+)', text):
        t = m.group(1).strip()
        if t not in seen:
            dead.append(t)
    return live, dead

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', required=True)
    ap.add_argument('--log', required=True)
    ap.add_argument('--times', required=True)
    ap.add_argument('--baseline')
    ap.add_argument('--update-baseline', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()

    order = [l.strip() for l in open(os.path.join(a.tree, 'order.txt')) if l.strip()]
    log = open(a.log, encoding='utf-8', errors='replace').read()
    rows = parse_axioms(log)
    printed = {}
    for n, ax in rows:
        printed.setdefault(n, set()).add(tuple(sorted(ax)))
    ok, report = True, {'gates': {}, 'counts': {}}

    times = {}
    for line in open(a.times, encoding='utf-8', errors='replace'):
        m = re.match(r'MOD (\S+)\s+rc=(\d+)\s+([\d.]+)s', line.strip())
        if m: times[m.group(1)] = (int(m.group(2)), float(m.group(3)))
    missing = [m for m in order if m not in times]
    failed = {m: v for m, v in times.items() if v[0] != 0}
    g1 = not missing and not failed
    report['gates']['G1_build_all_modules'] = {
        'pass': g1, 'modules': len(order), 'built': len(times), 'missing': missing,
        'failed': failed, 'total_seconds': round(sum(v[1] for v in times.values()), 1)}
    ok &= g1

    errs = [l for l in log.splitlines() if re.match(r'^error', l)]
    sorry = [l for l in log.splitlines() if 'sorryAx' in l or "declaration uses 'sorry'" in l]
    g2 = not errs and not sorry
    report['gates']['G2_no_error_no_sorry'] = {'pass': g2, 'errors': errs[:5], 'sorry': sorry[:5]}
    ok &= g2

    bad = {n: sorted(s) for n, s in printed.items() if any(set(x) - STANDARD for x in s)}
    conf = {n: sorted(s) for n, s in printed.items() if len(s) > 1}
    g3 = not bad
    report['gates']['G3_standard_axioms'] = {
        'pass': g3, 'nonstandard': bad, 'contextual_spelling_only': conf,
        'printed_entries': len(rows), 'unique_names': len(printed)}
    ok &= g3

    live_all, dead_all, unprinted = [], [], []
    for m in order:
        live, dead = print_targets(os.path.join(a.tree, 'K58', m + '.lean'))
        live_all += [(m, full) for full, _ in live]
        dead_all += [(m, t) for t in dead]
        for full, written in live:
            # Lean tries the enclosing namespace first, then the written name.
            cands = [n for n in (full, written) if n in printed]
            if not cands:
                suffix = [n for n in printed if n.endswith('.' + written)]
                cands = suffix if len(suffix) == 1 else []
                unprinted.append((m, written, full))
    g4 = not unprinted
    report['gates']['G4_print_targets_resolve'] = {
        'pass': g4, 'live_prints': len(live_all),
        'dead_prints_in_comments': dead_all[:20], 'targets_without_output': unprinted[:20]}
    ok &= g4

    registered, unreg, total = set(printed), [], 0
    for m in order:
        for full, kind, no, private in declarations(os.path.join(a.tree, 'K58', m + '.lean')):
            if kind not in ('theorem', 'lemma') or private: continue
            total += 1
            if full not in registered:
                unreg.append(f'{full} (K58/{m}.lean:{no})')
    unreg.sort()
    report['counts']['public_theorems'] = total
    report['counts']['unregistered'] = len(unreg)
    report['unregistered'] = unreg

    if a.update_baseline and a.baseline:
        json.dump({'unregistered': unreg, 'modules': order}, open(a.baseline, 'w'), indent=0)
        report['gates']['G5_no_new_unregistered'] = {'pass': True, 'baseline_written': a.baseline}
    elif a.baseline and os.path.exists(a.baseline):
        old = set(json.load(open(a.baseline))['unregistered'])
        added = sorted(set(unreg) - old)
        report['gates']['G5_no_new_unregistered'] = {
            'pass': not added, 'new_unregistered': added, 'retired': sorted(old - set(unreg))}
        ok &= not added

    outside = sorted(n for n in printed if not n.startswith('K58.'))
    report['registered_outside_K58'] = outside

    if a.json: json.dump(report, open(a.json, 'w'), indent=1)
    for g, v in report['gates'].items():
        print(f"{g}: {'PASS' if v['pass'] else 'FAIL'}  "
              f"{ {k: x for k, x in v.items() if k != 'pass'} }")
    print(f"public theorems/lemmas: {total}, unregistered: {len(unreg)}")
    print(f"registered names outside K58 namespace: {len(outside)} {outside[:8]}")
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
