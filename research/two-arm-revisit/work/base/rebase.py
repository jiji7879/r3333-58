"""Transport a witness from the artefact template labelling to the Lean template
labelling (both are T15; the classification says every triangle-free
3-colouring of K_15 is one of the two templates, and we verified the artefact
file is isomorphic to Lean's `template 15 true`), then check it.

Campaign colours: file colour 0,1,2 -> campaign 1,2,3 for template edges;
a word value 0 stays 0 and a value f in 1..3 is the campaign colour f.
"""
import itertools
import sys

from lean_template import find_iso_campaign
from model import (check_two_arm, read_witness, template_colours)
from tpl import load_col


def col_to_campaign(M):
    n = len(M)
    return [[(0 if u == v else M[u][v] + 1) for v in range(n)] for u in range(n)]


def main():
    witpath = sys.argv[1]
    colpath = sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else None
    Mc = col_to_campaign(load_col(colpath))
    L = template_colours(15, twisted=True)
    r = find_iso_campaign(Mc, L, 15)
    if r is None:
        print("template is NOT iso to Lean's T15 template -> stop")
        sys.exit(1)
    perm, sigma = r
    print("iso found: vertex map", perm, "colour perm", sigma)
    tpl, arms, words, pairs = read_witness(witpath)
    print("arms:", {c: len(v) for c, v in arms.items()})
    def sc(v):
        return 0 if v == 0 else sigma[v]
    words2, newpairs = {}, {}
    for x, w in words.items():
        nw = [0] * 15
        for a in range(15):
            nw[perm[a]] = sc(w[a])
        words2[x] = tuple(nw)
    for (x, y), f in pairs.items():
        newpairs[(x, y)] = sc(f)
    bad = check_two_arm(L, arms, words2, newpairs)
    fams = {}
    for b in bad:
        fams[b[0]] = fams.get(b[0], 0) + 1
    print("failures by family:", fams)
    if out:
        with open(out, "w") as fh:
            fh.write("# transported to the Lean template labelling\n")
            fh.write("template lean-template-15-twisted=true\n")
            for c, vs in arms.items():
                fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
            for v in sorted(words2):
                fh.write(f"word {v} " + " ".join(map(str, words2[v])) + "\n")
            for (x, y) in sorted(newpairs):
                fh.write(f"pair {x} {y} {newpairs[(x, y)]}\n")
        print("wrote", out)


if __name__ == "__main__":
    main()
