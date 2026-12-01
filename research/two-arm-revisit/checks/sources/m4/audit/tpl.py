"""Template facts the L6 instance rests on.  Member m4, direction D4.

  * both templates are proper 3-colourings of K_15 with no monochromatic triangle
  * each is isomorphic to the repository's frozen artifact
    artifacts/k15_template_{T,U}minus_aut*.col (with file colours 0,1,2 -> 1,2,3)
  * they are not isomorphic to each other
  * |Aut| = 2 (T^-) and 10 (U^-), as the artifact names claim
  * the word census: 254,628 (T^-) and 254,088 (U^-), matching
    review/WALL_15141414_SWARM.md, with the part-size profile of the record

A word is a map A -> {0,1,2,3} with five zeros whose colour-f part is f-independent
in the template (family Z + I of the two-arm instance).
"""
import itertools
import sys

import diffenc  # for the path setup
from model import template_colours

REPO = "../../../.."
ART = REPO + "/artifacts/"


def read_col(path):
    lines = [l.split() for l in open(path) if l.strip()]
    n = int(lines[0][0])
    return n, [[int(x) for x in row] for row in lines[1:n + 1]]


def check_triangle_free(M, n):
    bad = 0
    for a in range(n):
        for b in range(a + 1, n):
            c = M[a][b]
            for d in range(b + 1, n):
                if M[a][d] == c and M[b][d] == c:
                    bad += 1
    return bad


def autos(M, n, sigma=None, want_one=False):
    """permutations pi (and colour permutation sigma if given) preserving M"""
    sigs = []
    for v in range(n):
        sigs.append(tuple(sum(1 for u in range(n) if u != v and M[v][u] == f)
                          for f in (1, 2, 3)))
    cells = {}
    for v in range(n):
        cells.setdefault(sigs[v], []).append(v)
    order = sorted(range(n), key=lambda v: (len(cells[sigs[v]]), -sum(sigs[v]), v))
    out = []
    img = {}
    used = set()

    def rec(i):
        if want_one and out:
            return
        if i == n:
            out.append(dict(img))
            return
        v = order[i]
        for w in cells[sigs[v]]:
            if w in used:
                continue
            ok = True
            for u, wu in img.items():
                if sigma is None:
                    if M[v][u] != M[w][wu]:
                        ok = False
                        break
            if ok:
                img[v] = w
                used.add(w)
                rec(i + 1)
                del img[v]
                used.discard(w)
    rec(0)
    return out


def iso_with_colour_perm(M, F, n):
    """is there a vertex permutation pi and colour permutation sigma with
    M[pi a][pi b] = sigma(F[a][b]) + 1  (file colours 0,1,2 -> 1,2,3)?"""
    for sg in itertools.permutations((0, 1, 2)):
        G = [[0 if a == b else sg[F[a][b]] + 1 for b in range(n)] for a in range(n)]
        # is G iso to M?  find pi with M[pi a][pi b] = G[a][b];  reuse autos on a
        # combined search: map vertices of G onto M preserving colours
        sigs = {}
        for v in range(n):
            sigs[v] = tuple(sum(1 for u in range(n) if u != v and M[v][u] == f)
                            for f in (1, 2, 3))
        gs = {}
        for v in range(n):
            gs[v] = tuple(sum(1 for u in range(n) if u != v and G[v][u] == f)
                          for f in (1, 2, 3))
        cand = {v: [w for w in range(n) if gs[v] == sigs[w]] for v in range(n)}
        order = sorted(range(n), key=lambda v: (len(cand[v]), v))
        img, used = {}, set()

        def rec(i):
            if i == n:
                return True
            v = order[i]
            for w in cand[v]:
                if w in used:
                    continue
                if all(G[v][u] == M[w][img[u]] for u in img):
                    img[v] = w
                    used.add(w)
                    if rec(i + 1):
                        return True
                    del img[v]
                    used.discard(w)
            return False
        if rec(0):
            return sg, dict(img)
    return None


def word_census(M, n):
    """count words: five zeros, each colour-f part f-independent"""
    E = {f: [[False] * n for _ in range(n)] for f in (1, 2, 3)}
    for a in range(n):
        for b in range(a + 1, n):
            f = M[a][b]
            E[f][a][b] = E[f][b][a] = True
    total = 0
    profile = {}
    for Z in itertools.combinations(range(n), 5):
        Zs = set(Z)
        free = [v for v in range(n) if v not in Zs]
        col = {}
        cnt = [0]

        def rec(k):
            if k == len(free):
                cnt[0] += 1
                sizes = [0, 0, 0, 0]
                for v, f in col.items():
                    sizes[f] += 1
                sizes[0] = 5
                key = tuple(sorted(sizes[1:], reverse=True))
                profile[key] = profile.get(key, 0) + 1
                return
            v = free[k]
            for f in (1, 2, 3):
                if any(col[u] == f and E[f][v][u] for u in col):
                    continue
                col[v] = f
                rec(k + 1)
                del col[v]
        rec(0)
        total += cnt[0]
    return total, profile


def main():
    n = 15
    for tw, name in ((True, "T^-"), (False, "U^-")):
        M = template_colours(n, tw)
        off = [M[a][b] for a in range(n) for b in range(n) if a != b]
        print("%s: distinct off-diagonal colours %s, monochromatic triangles %d"
              % (name, sorted(set(off)), check_triangle_free(M, n)))
        A = autos(M, n)
        print("   |Aut| = %d" % len(A))
        art = ART + ("k15_template_Tminus_aut2_m4.col" if tw
                     else "k15_template_Uminus_aut10_m4.col")
        nn, F = read_col(art)
        r = iso_with_colour_perm(M, F, n)
        print("   isomorphic to %s : %s" % (art.split("/")[-1],
              ("yes, colour permutation %s, vertex permutation %s" % (r[0], list(r[1].values()))) if r else "NO"))
        cd, prof = word_census(M, n)
        print("   word census = %d" % cd)
        print("   part profile =", dict(sorted(prof.items(), key=lambda kv: -kv[1])))
    # cross: T^- iso to the U^- artifact?
    M = template_colours(n, True)
    nn, F = read_col(ART + "k15_template_Uminus_aut10_m4.col")
    print("T^- isomorphic to the U^- artifact:", iso_with_colour_perm(M, F, n) is not None)


if __name__ == "__main__":
    main()
