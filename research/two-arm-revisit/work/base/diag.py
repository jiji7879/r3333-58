"""Diagnostics on a word assignment: which pairs have empty or forced domains."""
import itertools
import sys

from model import read_witness, template_colours, template_edges
from pairstage import pair_domains


def main(path):
    M = template_colours(15, twisted=True)
    tpl, arms, words, pairs = read_witness(path)
    X = sorted(words)
    dom = pair_domains(M, arms, words)
    empt = [k for k, v in dom.items() if not v]
    sizes = {}
    for v in dom.values():
        sizes[len(v)] = sizes.get(len(v), 0) + 1
    print("domain sizes:", dict(sorted(sizes.items())), " empty:", len(empt))
    print("first empties:", empt[:5])
    # forced mono triangles: all three domains are singletons and equal
    forced = 0
    ex = []
    for tri in itertools.combinations(X, 3):
        ds = [dom[(min(u, v), max(u, v))] for u, v in itertools.combinations(tri, 2)]
        if all(len(d) == 1 for d in ds) and ds[0] == ds[1] == ds[2]:
            forced += 1
            if len(ex) < 5:
                ex.append((tri, ds[0][0]))
    print("forced monochromatic triangles:", forced, ex)


if __name__ == "__main__":
    main(sys.argv[1])
