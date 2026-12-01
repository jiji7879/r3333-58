"""Decode a DIMACS model of the two-arm instance into a witness and check it
from the definition (model.check_two_arm), or check an existing witness file.

    python3 decode.py --nB 14 --nC 14 --model log/x.kissat --out wit/x.wit
    python3 decode.py --check wit/x.wit
"""
import argparse
import sys

from enc import build
from model import check_two_arm, read_witness, template_colours


def read_model(path):
    true = set()
    for line in open(path):
        if line.startswith("v") or line.startswith("V"):
            for tok in line.split()[1:]:
                v = int(tok)
                if v > 0:
                    true.add(v)
                elif v < 0:
                    true.discard(-v)
    return true


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nB", type=int, default=14)
    ap.add_argument("--nC", type=int, default=14)
    ap.add_argument("--model")
    ap.add_argument("--out")
    ap.add_argument("--check")
    ap.add_argument("--families", default=None)
    args = ap.parse_args()
    M = template_colours(15, twisted=True)
    if args.check:
        tpl, arms, words, pairs = read_witness(args.check)
        bad = check_two_arm(M, arms, words, pairs)
        for b in bad[:20]:
            print("FAIL", b)
        print(f"{len(bad)} failures")
        sys.exit(0 if not bad else 1)
    fam = None if not args.families else set(args.families.split(","))
    cnf, cell, q, slots, idx, armour = build(args.nB, args.nC, fam)
    true = read_model(args.model)
    words, pairs = {}, {}
    arms = {1: [], 2: []}
    for v in slots:
        arms[armour[v]].append(v[0] + str(v[2]))
    # slot ids in the witness are 0..nB+nC-1; arm dict maps 1/2 -> ids
    ids = {v: k for k, v in enumerate(slots)}
    lid = {v: k for v, k in ids.items()}
    arms = {1: [], 2: []}
    for v in slots:
        arms[v[1]].append(ids[v])
    for v in slots:
        row = []
        for a in range(15):
            got = [f for f in range(4) if cell[v, a, f] in true]
            assert len(got) == 1, (v, a, got)
            row.append(got[0])
        words[ids[v]] = tuple(row)
    for (x, y, f), var in q.items():
        if var in true:
            assert (ids[x], ids[y]) not in pairs
            pairs[(ids[x], ids[y])] = f
    bad = check_two_arm(M, arms, words, pairs)
    for b in bad[:20]:
        print("FAIL", b)
    print(f"decoded {len(words)} words, {len(pairs)} pairs; {len(bad)} failures")
    if args.out:
        with open(args.out, "w") as fh:
            fh.write("# two-arm model of the (15,14,14,14) branch projection\n")
            fh.write("template lean-template-15-twisted=true (campaign colours)\n")
            for c, vs in arms.items():
                fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
            for v in sorted(words):
                fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
            for (x, y) in sorted(pairs):
                fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
        print("wrote", args.out)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
