"""Cost of a design-fixing script: take the transported a_14_14 witness, find a
single zero-swap in one slot that makes the coverage law C1 exact, and write the
resulting 28-block design (the "cube" that the solver will be run on).
"""
import itertools
import sys

from model import check_two_arm, read_witness, template_colours

M = template_colours(15, twisted=True)
N = 15


def cov_sets(words, arms):
    sB = [sum(1 for v in arms[1] if words[v][a] == 0) for a in range(N)]
    sC = [sum(1 for v in arms[2] if words[v][a] == 0) for a in range(N)]
    return sB, sC


def c1_ok(sB, sC):
    return (all(4 <= x <= 5 for x in sB) and all(4 <= x <= 5 for x in sC)
            and all(9 <= sB[a] + sC[a] <= 10 for a in range(N)))


def main(path, out):
    tpl, arms, words, pairs = read_witness(path)
    sB, sC = cov_sets(words, arms)
    print("s_B", sB)
    print("s_C", sC)
    print("sum", [sB[a] + sC[a] for a in range(N)])
    print("C1 ok:", c1_ok(sB, sC))
    badpts = [a for a in range(N) if not (9 <= sB[a] + sC[a] <= 10)]
    print("bad points:", badpts)
    slots = arms[1] + arms[2]
    found = []
    for a1 in badpts:                     # this point must gain a zero
        for arm, s in ((1, sB), (2, sC)):
            for x in arms[arm]:
                if words[x][a1] == 0:
                    continue
                for a0 in range(N):       # this point loses a zero
                    if words[x][a0] != 0 or a0 == a1:
                        continue
                    if s[a0] != 5:        # must stay >= 4 after losing one
                        continue
                    s2 = list(s)
                    s2[a0] -= 1
                    s2[a1] += 1
                    sB2 = s2 if arm == 1 else sB
                    sC2 = s2 if arm == 2 else sC
                    if not c1_ok(sB2, sC2):
                        continue
                    # the swap puts a0 into part f (a1's old colour) and a1
                    # into part 0; a0 must be f-independent of the rest of
                    # part f (a1 itself is leaving that part)
                    f = words[x][a1]
                    ok = True
                    for b in range(N):
                        if b != a1 and b != a0 and words[x][b] == f and M[a0][b] == f:
                            ok = False
                            break
                    if not ok:
                        continue
                    found.append((x, a0, a1, f))
    print(f"{len(found)} legal single swaps; first few: {found[:5]}")
    if not found:
        print("no single-swap repair")
        return
    x, a0, a1, f = found[0]
    w = list(words[x])
    w[a0] = f
    w[a1] = 0
    words2 = dict(words)
    words2[x] = tuple(w)
    sB2, sC2 = cov_sets(words2, arms)
    print("after swap: s_B", sB2, " s_C", sC2, " C1 ok:", c1_ok(sB2, sC2))
    with open(out, "w") as fh:
        for k, v in enumerate(arms[1] + arms[2]):
            z = [a for a in range(N) if words2[v][a] == 0]
            assert len(z) == 5
            fh.write(" ".join(map(str, z)) + "\n")
    print("wrote design", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
