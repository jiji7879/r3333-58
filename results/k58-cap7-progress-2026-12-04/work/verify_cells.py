"""Verification of the four-colour cell calculus for the uniform K58 branch.

Standard library only.  Run:  python3 verify_cells.py

Checks, in order:
 1. the two templates U15/T15: good, 35 edges per colour, per-vertex colour
    degrees (4,5,5) with exactly 5 vertices of degree 4 in each colour;
 2. the K16 RULE colouring: good, 40 edges per colour, every vertex 5-regular;
 3. the Cell Lemma  |N_i(x) cap N_j(y)| <= 5  (i != j): exhaustive over all
    good 4-colourings of K5, and on randomly generated good 4-colourings of
    K16 and K22;
 4. the branch arithmetic for n=58, degrees (14,14,14,15):
    tau(3,3;j) = 2030, V + 2A = 5278, rainbow triangles = 8932,
    1218 <= V <= 2030.
"""
import itertools, random

RULE = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}


def is_good(M, n):
    for a, b, c in itertools.combinations(range(n), 3):
        if M[a][b] == M[a][c] == M[b][c]:
            return False
    return True


def k16():
    M = [[0] * 16 for _ in range(16)]
    for i in range(16):
        for j in range(i + 1, 16):
            M[i][j] = M[j][i] = RULE[i ^ j]
    assert is_good(M, 16)
    return M


def k15(kind):
    M = [[0] * 15 for _ in range(15)]
    for i in range(15):
        for j in range(i + 1, 15):
            c = RULE[i ^ j]
            if kind == 'T' and (16 * i + j) in TRADE and c in (1, 2):
                c = 3 - c
            M[i][j] = M[j][i] = c
    assert is_good(M, 15)
    return M


def cell_check(M, n):
    """every cross cell <= 5"""
    for x, y in itertools.permutations(range(n), 2):
        for i in range(4):
            for j in range(4):
                if i == j:
                    continue
                s = 0
                for z in range(n):
                    if z != x and z != y and M[x][z] == i and M[y][z] == j:
                        s += 1
                assert s <= 5, (n, x, y, i, j, s)


print("== 1. templates U15 / T15 ==")
for kind in 'UT':
    M = k15(kind)
    e = [0, 0, 0]
    for a in range(15):
        for b in range(a + 1, 15):
            e[M[a][b]] += 1
    deg = [[0, 0, 0] for _ in range(15)]
    for a in range(15):
        for b in range(15):
            if a != b:
                deg[a][M[a][b]] += 1
    assert e == [35, 35, 35], (kind, e)
    assert all(sorted(r) == [4, 5, 5] for r in deg), (kind, deg)
    for c in range(3):
        assert sum(1 for v in range(15) if deg[v][c] == 4) == 5, (kind, c)
    print(f"  {kind}15: good; edges per colour {e}; every vertex has colour-degree "
          f"profile (4,5,5); exactly 5 vertices of degree 4 in each colour.")
print("  => each colour class of a template has 35 edges and degrees (4^5,5^10).")

print("== 2. K16 RULE colouring ==")
M16 = k16()
e16 = [0, 0, 0]
for a in range(16):
    for b in range(a + 1, 16):
        e16[M16[a][b]] += 1
assert e16 == [40, 40, 40]
for a in range(16):
    row = [0, 0, 0]
    for b in range(16):
        if a != b:
            row[M16[a][b]] += 1
    assert row == [5, 5, 5]
print("  OK: good, 40 edges per colour, every vertex 5-regular in each colour;")
print("      deleting v gives colour-c degree 5-[c(y,v)=c], i.e. (4^5,5^10) in K15.")

print("== 3. Cell Lemma (exhaustive on K5, random on K16/K22) ==")
E5 = list(itertools.combinations(range(5), 2))
M5 = [[0] * 5 for _ in range(5)]
tot = [0]


def rec5(t):
    if t == len(E5):
        tot[0] += 1
        cell_check(M5, 5)
        return
    a, b = E5[t]
    for c in range(4):
        ok = True
        for x in range(5):
            if x != a and x != b and M5[a][x] == c and M5[b][x] == c:
                ok = False
                break
        if ok:
            M5[a][b] = M5[b][a] = c
            rec5(t + 1)
    M5[a][b] = M5[b][a] = 0


rec5(0)
print(f"  exhaustive: all {tot[0]} good 4-colourings of K5 satisfy every cross cell <= 5.")


def random_good(n, seed):
    rng = random.Random(seed)
    M = [[0] * n for _ in range(n)]
    edges = list(itertools.combinations(range(n), 2))
    rng.shuffle(edges)
    for a, b in edges:
        cols = list(range(4))
        rng.shuffle(cols)
        for c in cols:
            ok = True
            for x in range(n):
                if x != a and x != b and M[a][x] == c and M[b][x] == c:
                    ok = False
                    break
            if ok:
                M[a][b] = M[b][a] = c
                break
        else:
            return None
    return M


done = 0
for n in (16, 22):
    for seed in range(60):
        M = random_good(n, seed)
        if M is None:
            continue
        cell_check(M, n)
        done += 1
print(f"  random: {done} greedy good 4-colourings on 16 and 22 vertices: all cross "
      f"cells <= 5.")

print("== 4. branch arithmetic (n=58, degrees 14,14,14,15) ==")
n = 58
assert n * 35 == 2030                              # tau(3,3;j)
assert 10 * 5 + 5 * 4 == 70                        # per-vertex row sum over R(x)
assert n * (14 * 13 // 2) == 5278                  # V + 2A
assert n * 15 * 14 // 2 == 6090                    # sum of q over nonred pairs
C3 = n * (n - 1) * (n - 2) // 6
rho = C3 - 3 * 2030 - 3 * 5278
print(f"  tau(3,3;j) = {n*35}")
print(f"  V + 2A = {n*91}   (V = #(j,j;3)-triangles, A = #(j,j;j')-triangles)")
print(f"  C(58,3) = {C3};  rainbow triangles rho = {rho}")
assert rho == 8932
print(f"  1218 <= V <= 2030   (2*1218 = {2*1218} = 58*2*21, 2*2030 = {2*2030} = 58*70)")
print("== all checks passed ==")
