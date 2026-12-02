#!/usr/bin/env python3
"""Seal the complete archive, or (--repository) the Git/source subset."""
import hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO='--repository' in sys.argv[1:]
assert not sys.argv[1:] or (len(sys.argv[1:])==1 and REPO),sys.argv[1:]
MANIFEST='SHA256SUMS.sources' if REPO else 'SHA256SUMS'
lines=[]
for p in sorted(HERE.rglob('*')):
    if not p.is_file() or p.name in {'SHA256SUMS','SHA256SUMS.sources'}: continue
    if '.replay-work' in p.parts or '__pycache__' in p.parts: continue
    if REPO and p.suffix=='.cnf': continue
    lines.append(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(HERE)}\n')
(HERE/MANIFEST).write_text(''.join(lines))
print(f'{MANIFEST}: {len(lines)} files'+(' (two ZIP-only CNFs excluded)' if REPO else ''))
