#!/usr/bin/env python3
"""Build tiny CNF/DRAT fixtures used to pin down drat-trim's `-w` behaviour.

Every fixture is a (cnf, proof) pair written into a directory given on the
command line.  These are controls for the checker binary itself.

Fixture inventory
-----------------
xor.cnf            2-var XOR obstruction (no unit propagation from the empty
                   clause alone; `0\n` by itself is not RUP for it)
xor-valid.drat     ASCII proof: unit 2, then the empty clause.  RUP-valid.
xor-bogus.drat     ASCII proof: the empty clause only.  NOT a proof.
xor-valid.bin      same proof in binary DRAT: a 04 00 a 00
xor-tagtamper.bin  the binary proof with its first tag byte 'a' replaced by 'X'
xor-delnonexistent.drat  deletion of a clause that never occurs, then the proof
xor-trailer.bin    valid binary proof followed by a second, tag-tampered copy

XOR formula clauses: (1 2) (-1 2) (1 -2) (-1 -2).
"""
import sys
from pathlib import Path

XOR = """p cnf 2 4
1 2 0
-1 2 0
1 -2 0
-1 -2 0
"""


def bvarint(lit):
    value = 2 * abs(lit) + int(lit < 0)
    out = bytearray()
    while value >= 128:
        out.append((value & 127) | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


def bclause(clause):
    return b"a" + b"".join(bvarint(x) for x in clause) + b"\x00"


def main(outdir):
    d = Path(outdir)
    d.mkdir(parents=True, exist_ok=True)
    (d / "xor.cnf").write_text(XOR)
    (d / "xor-valid.drat").write_text("2 0\n0\n")
    (d / "xor-bogus.drat").write_text("0\n")
    (d / "xor-delnonexistent.drat").write_text("d 1 0\n2 0\n0\n")
    # deletion of a *non-unit* clause that never occurs (exercises the
    # "deleted clause does not occur" branch rather than the unit-clause one)
    (d / "xor3.cnf").write_text(XOR.replace("p cnf 2 4", "p cnf 3 5") + "3 0\n")
    (d / "xor3-delnonexistent.drat").write_text("d 1 2 3 0\n2 0\n0\n")
    # CNF whose header promises one more clause than the file contains
    (d / "xor-truncated.cnf").write_text("p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n")
    good = bclause([2]) + bclause([])
    (d / "xor-valid.bin").write_bytes(good)
    (d / "xor-tagtamper.bin").write_bytes(b"X" + good[1:])
    (d / "xor-trailer.bin").write_bytes(good + b"X" + good[1:])
    for p in sorted(d.iterdir()):
        print(p.name, p.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
