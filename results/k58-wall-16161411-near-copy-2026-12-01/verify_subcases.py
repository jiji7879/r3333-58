#!/usr/bin/env python3
import hashlib
import itertools
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / 'results/k58-wall-16161411-near-copy-2026-12-01'
CERT = PKG / 'certificates'
CHECKER = REPO / '.ultramath/smx2ohdb1/m6/bin/drat-trim'
M = {0, 1, 3, 7, 12, 33, 34, 35, 36, 37, 47, 48, 49, 50, 51}
PAIRS = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(PAIRS)}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def without_header_or_comments(path):
    return [x.strip() for x in path.read_text().splitlines()
            if x.strip() and not x.lstrip().startswith('c ')][1:]


def main():
    pair = CERT / 'parent_contain18_25.cnf'
    parent = REPO / '.ultramath/smx49uy1n/m2/parent.cnf'
    assert sha(parent) == '90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae'
    units = [int(x.split()[0]) for x in without_header_or_comments(pair)[-30:]]
    expected = {4 * EI[tuple(sorted((v, z)))] + 2 for v in (18, 25) for z in M}
    assert len(units) == 30 and set(units) == expected
    assert sha(pair) == 'd7248165324f6f4ef4299d6b16102c0e8bcf0ca3b0f14653cb727c5caa06c595'
    b3 = CERT / 'PF-subcase-B3.cnf'
    assert b3.read_text().startswith('p cnf 19657 228962\n')
    assert b3.read_text().endswith('19628 0\n19629 0\n19630 0\n')
    assert sha(b3) == 'deb7398f0ed5aef40dd36268f179c0ba7bcda70c3cb4af82406dfa3e61341de4'
    assert sha(CERT / 'contain18_25.drat') == 'db53340aabea508fb8bbe951d765eef591bb06c9e01ed738cc1ff273eb289557'
    assert sha(CERT / 'subcase-B3.drat') == '2b7ab992b758abadf251777083beeb4dcc1d3010e343f7d945cf536e24f9d48b'
    for cnf, proof in ((pair, CERT / 'contain18_25.drat'), (b3, CERT / 'subcase-B3.drat')):
        result = subprocess.run([str(CHECKER), str(cnf), str(proof), '-t', '60'],
                                capture_output=True, text=True)
        assert result.returncode == 0 and 's VERIFIED' in result.stdout, (cnf, result.stdout[-1000:])
        print(f'{cnf.name}: independent drat-trim s VERIFIED PASS')
    print('All scoped containment-unit identities and proof replays PASS; row remains OPEN.')


if __name__ == '__main__':
    main()
