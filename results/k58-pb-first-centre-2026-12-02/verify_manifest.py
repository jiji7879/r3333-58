#!/usr/bin/env python3
"""Check all archived bytes, or (--repository) exactly the committed source set."""
import hashlib,sys
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
REPO='--repository' in sys.argv[1:]
assert not sys.argv[1:] or (len(sys.argv[1:])==1 and REPO),sys.argv[1:]
MANIFEST='SHA256SUMS.sources' if REPO else 'SHA256SUMS'
expected={}
for line in (HERE/MANIFEST).read_text().splitlines():
    digest,rel=line.split('  ',1)
    p=PurePosixPath(rel)
    assert not p.is_absolute() and '..' not in p.parts and len(digest)==64 and rel not in expected
    expected[rel]=digest
actual=set()
for p in HERE.rglob('*'):
    if not p.is_file() or p.name in {'SHA256SUMS','SHA256SUMS.sources'}: continue
    if '.replay-work' in p.parts or '__pycache__' in p.parts: continue
    if REPO and p.suffix=='.cnf': continue
    actual.add(str(p.relative_to(HERE)))
assert set(expected)==actual,{'missing_on_disk':sorted(set(expected)-actual),'not_listed':sorted(actual-set(expected))}
for rel,digest in expected.items():
    assert hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==digest,rel
if REPO:
    assert all(PurePosixPath(rel).suffix!='.cnf' for rel in expected)
print(f'PASS {MANIFEST}: {len(expected)} files, no omitted or extra files'+
      ('; the two ZIP-only CNFs are intentionally absent from Git' if REPO else ''))
