"""Robust parser for Lean 4 `#print axioms` output.

The output wraps when the axiom list is long, e.g.
    'K58.R3Counter.exists_catalogue_mask_of_...' depends on axioms: [propext,
    Classical.choice, Quot.sound]
so a line-oriented grep undercounts entries (this build: 800 of 811 lines).
"""
import re, sys

START = re.compile(r"^'(.+)' (depends on axioms: \[(.*)|does not depend on any axioms)$")

def parse(text):
    """Yield (name, [axioms]) from Lean #print axioms output."""
    lines = text.splitlines()
    i = 0
    out = []
    while i < len(lines):
        m = START.match(lines[i].rstrip())
        if not m:
            i += 1
            continue
        name = m.group(1)
        if not m.group(2).startswith('depends on axioms'):
            out.append((name, []))
            i += 1
            continue
        buf = m.group(3) or ''
        j = i
        while ']' not in buf:
            j += 1
            if j >= len(lines):
                raise ValueError(f"unterminated axiom list for {name}")
            buf += ' ' + lines[j].strip()
        ax = [a.strip() for a in buf.split(']')[0].split(',') if a.strip()]
        out.append((name, ax))
        i = j + 1
    return out

if __name__ == '__main__':
    text = open(sys.argv[1], encoding='utf-8', errors='replace').read()
    rows = parse(text)
    print(len(rows))
