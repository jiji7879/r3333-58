"""Exhaustively recompute the K4 orientation census and coordinator K5 check."""
from itertools import combinations, product

def census(n):
    edges = list(combinations(range(n), 2))
    triangles = list(combinations(range(n), 3))
    valid = no_pivot = 0
    star_counts = {1: 0, 2: 0}
    for colours in product(range(3), repeat=len(edges)):
        def mono():
            return any(len({colours[edges.index(e)] for e in combinations(t, 2)}) == 1
                       for t in triangles)
        if mono():
            continue
        valid += 1
        stars = []
        for p in range(n):
            stars.append(len({colours[edges.index(tuple(sorted((p, q))))]
                              for q in range(n) if q != p}) == 3)
        if not any(stars):
            no_pivot += 1
        if len({colours[i] for i in range(n - 1)}) < 3:
            star_counts[len({colours[i] for i in range(n - 1)})] += 1
    return valid, no_pivot, star_counts

v4, n4, star4 = census(4)
assert (v4, n4, star4) == (450, 72, {1: 18, 2: 288})
v5, n5, _ = census(5)
assert (v5, n5) == (17136, 36)
print('K4 valid/non-rainbow-at-0/no-pivot:', v4, sum(star4.values()), n4)
print('K5 valid/no-rainbow-pivot:', v5, n5)
