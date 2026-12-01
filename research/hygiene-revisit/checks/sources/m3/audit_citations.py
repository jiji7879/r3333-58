#!/usr/bin/env python3
"""Do the declarations cited as kernel-checked in the record actually exist,
and are they inside the build path?

  * declared      -- the name is declared in some K58/*.lean source
  * built         -- ... in a module listed in order.txt (what build.sh runs)
  * orphan        -- ... only in a source outside order.txt (nothing builds it)
  * phantom       -- ... nowhere; must be listed in known_phantoms.txt

Gates:
  C1  no cited name is a phantom (unless allowlisted)
  C2  no allowlisted phantom has become declared (stale allowlist)
  C3  no cited name is orphan-only, unless listed in orphan_allow.txt with a date

Usage: python3 audit_citations.py --tree k58lean --files ../review ../REPORT_2026-11-25.md
"""
import argparse, os, re, sys, glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_registration import declarations

TOKEN = re.compile(r"\bK58(?:\.(?:[A-Za-z_][A-Za-z0-9_']*|«[^»]+»))+")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', required=True)
    ap.add_argument('--files', nargs='+', required=True)
    ap.add_argument('--phantoms', default='known_phantoms.txt')
    ap.add_argument('--orphans-allowed', default='orphan_allow.txt')
    a = ap.parse_args()

    order = [l.strip() for l in open(os.path.join(a.tree, 'order.txt')) if l.strip()]
    declared, built, orphan = {}, set(), set()
    for path in sorted(glob.glob(os.path.join(a.tree, 'K58', '*.lean'))):
        mod = os.path.basename(path)[:-5]
        for full, kind, no, priv in declarations(path):
            declared.setdefault(full, f'K58/{mod}.lean:{no}')
            if priv:
                continue
            (built if mod in order else orphan).add(full)

    paths = []
    for f in a.files:
        paths += [f] if os.path.isfile(f) else sorted(glob.glob(os.path.join(f, '*.md')))
    cites = {}
    for p in paths:
        for line in open(p, encoding='utf-8', errors='replace'):
            for m in TOKEN.finditer(line):
                cites.setdefault(m.group(0), set()).add(p)

    phantoms = set(l.strip() for l in open(a.phantoms) if l.strip() and not l.startswith('#')) \
        if os.path.exists(a.phantoms) else set()
    allowed_orphan = set(l.strip() for l in open(a.orphans_allowed) if l.strip() and not l.startswith('#')) \
        if os.path.exists(a.orphans_allowed) else set()

    unknown, orphan_only, stale = [], [], []
    for name, where in sorted(cites.items()):
        if name in declared:
            if name not in built:
                orphan_only.append((name, declared[name]))
            if name in phantoms:
                stale.append(name)
            continue
        suffix = [d for d in declared if d.endswith('.' + name)]
        if len(suffix) == 1:
            if suffix[0] not in built:
                orphan_only.append((name, declared[suffix[0]]))
            if name in phantoms or suffix[0] in phantoms:
                stale.append(name)
            continue
        if name in phantoms:
            continue
        unknown.append((name, sorted(where)[:2]))

    orphan_only = [x for x in orphan_only if x[0] not in allowed_orphan]
    print(f"cited K58 names: {len(cites)}   declared: {len(declared)} (built {len(built)}, orphan {len(orphan)})")
    print(f"C1 phantom citations: {len(unknown)}")
    for n, w in unknown[:25]:
        print("   PHANTOM", n, w)
    print(f"C2 stale allowlist: {len(stale)} {stale}")
    print(f"C3 cited but outside build path: {len(orphan_only)}")
    for n, w in orphan_only[:25]:
        print("   ORPHAN ", n, w)
    ok = not unknown and not stale and not orphan_only
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
