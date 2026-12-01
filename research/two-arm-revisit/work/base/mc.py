"""Min-conflicts search for the two-arm instance of the (15,14,14,14) branch.

Costs kept as explicit violated-constraint sets so a move is evaluated in O(30):

  badp   pairs whose colour is not admissible for their two words
  badt   monochromatic triangles (inside an arm, or 2+1 across the arms)
  cov    per-point coverage cost (4 <= s_B(a), s_C(a) <= 5, s_B+s_C >= 9)
  c2     slots with more than five colour-0 partners inside an arm

Moves: recolour one pair (trying every colour in its domain and keeping the
best), or move one point of one word to another part / swap a zero with a
non-zero point (accepted only if the coverage cost does not increase, so once
coverage is exact it stays exact).  Zero cost = a model of the instance; it is
validated by model.check_two_arm before being written.
"""
import itertools
import random
import sys

from model import check_two_arm, read_witness, template_colours, template_edges

M = template_colours(15, twisted=True)
E = template_edges(M)
N = 15
ADJ = {f: [0] * N for f in (1, 2, 3)}
for f in (1, 2, 3):
    for a, b in E[f]:
        ADJ[f][a] |= 1 << b
        ADJ[f][b] |= 1 << a


def word_masks(w):
    m = [0, 0, 0, 0]
    for a, c in enumerate(w):
        m[c] |= 1 << a
    return m


def masks_to_word(m):
    w = [0] * N
    for f in range(4):
        mm = m[f]
        while mm:
            v = (mm & -mm).bit_length() - 1
            w[v] = f
            mm &= mm - 1
    return tuple(w)


def valid_word(w):
    m = word_masks(w)
    if bin(m[0]).count("1") != 5:
        return False
    for f in (1, 2, 3):
        mm = m[f]
        while mm:
            v = (mm & -mm).bit_length() - 1
            if ADJ[f][v] & mm:
                return False
            mm &= mm - 1
    return True


class Solver:
    def __init__(self, words, rng, nB=14, nC=14):
        self.rng = rng
        self.arm = [1] * nB + [2] * nC
        self.n = nB + nC
        self.B = [k for k in range(self.n) if self.arm[k] == 1]
        self.C = [k for k in range(self.n) if self.arm[k] == 2]
        self.wm = [word_masks(w) for w in words]
        for k in range(self.n):
            assert valid_word(words[k]), (k, words[k])
        self.tri_of = {}
        self.tris = list(itertools.combinations(range(self.n), 3))
        for t in self.tris:
            for p in itertools.combinations(t, 2):
                self.tri_of.setdefault(p, []).append(t)
        self.pc = {}
        for i, j in itertools.combinations(range(self.n), 2):
            self.pc[(i, j)] = self.pick_init(i, j)
        self.badp = set()
        self.badt = set()
        self.c2bad = 0
        self.refresh()

    # -------------------------------------------------------------- helpers
    def pick_init(self, i, j):
        d = self.domain(i, j)
        cand = [f for f in range(4) if d >> f & 1]
        if cand:
            return self.rng.choice(cand)
        return self.rng.choice([f for f in range(4)
                                if not (self.arm[i] == self.arm[j] == f)])

    def domain(self, i, j):
        a, b = self.wm[i], self.wm[j]
        d = 0
        for f in range(4):
            if self.arm[i] == self.arm[j] == f:
                continue
            if not (a[f] & b[f]):
                d |= 1 << f
        return d

    def dot_ok(self, i, j):
        return bool(self.domain(i, j) >> self.pc[(i, j)] & 1)

    def tri_bad(self, t):
        i, j, k = t
        f = self.pc[(i, j)]
        return self.pc[(i, k)] == f and self.pc[(j, k)] == f

    def point_cov(self, a):
        bit = 1 << a
        sB = sum(1 for k in self.B if self.wm[k][0] & bit)
        sC = sum(1 for k in self.C if self.wm[k][0] & bit)
        return (max(0, 4 - sB) + max(0, sB - 5) + max(0, 4 - sC)
                + max(0, sC - 5) + max(0, 9 - (sB + sC)))

    def cov_cost(self):
        return sum(self.point_cov(a) for a in range(N))

    def c2_count(self):
        bad = 0
        for k in range(self.n):
            for vs in (self.B, self.C):
                t = sum(1 for u in vs if u != k and self.pc[(min(u, k), max(u, k))] == 0)
                bad += max(0, t - 5)
        return bad

    def refresh(self):
        self.badp = set(p for p in self.pc if not self.dot_ok(*p))
        self.badt = set(t for t in self.tris if self.tri_bad(t))
        self.c2bad = self.c2_count()

    def cost(self):
        return len(self.badp) + len(self.badt) + self.c2bad + self.cov_cost()

    # -------------------------------------------------------------- pairs
    def try_pair(self, i, j, c):
        """Cost delta of giving (i,j) colour c (c already admissible)."""
        p = (i, j) if i < j else (j, i)
        old = self.pc[p]
        if c == old:
            return None
        dt = 0
        for t in self.tri_of[p]:
            was = self.tri_bad(t)
            self.pc[p] = c
            now = self.tri_bad(t)
            self.pc[p] = old
            dt += (1 if now else 0) - (1 if was else 0)
        dc2 = 0
        if old == 0 or c == 0:
            for k in (i, j):
                for vs in (self.B, self.C):
                    tn = sum(1 for u in vs if u != k
                             and self.pc[(min(u, k), max(u, k))] == 0)
                    self.pc[p] = old
                    to = sum(1 for u in vs if u != k
                             and self.pc[(min(u, k), max(u, k))] == 0)
                    self.pc[p] = c
                    dc2 += max(0, tn - 5) - max(0, to - 5)
        self.pc[p] = old
        ddom = -1 if p in self.badp else 0     # c is admissible, so it fixes it
        return ddom + dt + dc2

    def apply_pair(self, i, j, c):
        p = (i, j) if i < j else (j, i)
        self.pc[p] = c
        if self.dot_ok(*p):
            self.badp.discard(p)
        else:
            self.badp.add(p)
        for t in self.tri_of[p]:
            if self.tri_bad(t):
                self.badt.add(t)
            else:
                self.badt.discard(t)
        self.c2bad = self.c2_count()

    # -------------------------------------------------------------- words
    def word_change_delta(self, k, changes):
        old = self.wm[k]
        new = list(old)
        for p, g in changes:
            for f in range(4):
                new[f] &= ~(1 << p)
            new[g] |= 1 << p
        for f in (1, 2, 3):
            mm = new[f]
            while mm:
                v = (mm & -mm).bit_length() - 1
                if ADJ[f][v] & mm:
                    return None
                mm &= mm - 1
        if bin(new[0]).count("1") != 5:
            return None
        touched = sorted({p for p, _ in changes})
        before = sum(self.point_cov(p) for p in touched)
        self.wm[k] = new
        after = sum(self.point_cov(p) for p in touched)
        ddom = 0
        for u in range(self.n):
            if u == k:
                continue
            p = (k, u) if k < u else (u, k)
            was = p in self.badp
            now = not self.dot_ok(*p)
            ddom += (1 if now else 0) - (1 if was else 0)
        self.wm[k] = old
        return (after - before) + ddom, new

    def apply_word(self, k, new):
        self.wm[k] = new
        for u in range(self.n):
            if u == k:
                continue
            p = (k, u) if k < u else (u, k)
            if self.dot_ok(*p):
                self.badp.discard(p)
            else:
                self.badp.add(p)

    def random_word_move(self, k=None):
        rng = self.rng
        k = k if k is not None else rng.randrange(self.n)
        m = self.wm[k]
        if rng.random() < 0.5:
            f = rng.choice((1, 2, 3))
            if not m[f]:
                return None
            p = rng.choice([q for q in range(N) if m[f] >> q & 1])
            g = rng.choice([x for x in (1, 2, 3) if x != f])
            if ADJ[g][p] & m[g]:
                return None
            return k, [(p, g)]
        zeros = [q for q in range(N) if m[0] >> q & 1]
        f = rng.choice((1, 2, 3))
        if not m[f]:
            return None
        p0 = rng.choice(zeros)
        p1 = rng.choice([q for q in range(N) if m[f] >> q & 1])
        if ADJ[f][p0] & (m[f] & ~(1 << p1)):
            return None
        return k, [(p0, f), (p1, 0)]


def search(words, seed=1, iters=2000000, log=None, p_word=0.03, nB=14, nC=14,
           verbose=False):
    rng = random.Random(seed)
    sv = Solver(words, rng, nB, nC)
    best = sv.cost()
    if log:
        log(f"start cost {best} (dom {len(sv.badp)} tri {len(sv.badt)} "
            f"c2 {sv.c2bad} cov {sv.cov_cost()})")
    for it in range(iters):
        c = sv.cost()
        if c == 0:
            return sv, 0
        if c < best:
            best = c
            if log:
                log(f"it {it}: cost {c} (dom {len(sv.badp)} tri {len(sv.badt)} "
                    f"c2 {sv.c2bad} cov {sv.cov_cost()})")
        # ---- choose a move
        if sv.badt and (rng.random() > p_word):
            t = rng.choice(tuple(sv.badt))
            p = rng.choice(list(itertools.combinations(t, 2)))
            i, j = p
            d = sv.domain(i, j)
            cand = [f for f in range(4) if d >> f & 1 and f != sv.pc[p]]
            if not cand:
                continue
            scored = [(sv.try_pair(i, j, f), f) for f in cand]
            scored = [(s, f) for s, f in scored if s is not None]
            if not scored:
                continue
            mn = min(s for s, _ in scored)
            pick = [f for s, f in scored if s == mn]
            sv.apply_pair(i, j, rng.choice(pick) if rng.random() < 0.9
                          else rng.choice([f for _, f in scored]))
        elif sv.badp:
            i, j = rng.choice(tuple(sv.badp))
            d = sv.domain(i, j)
            cand = [f for f in range(4) if d >> f & 1]
            if not cand:
                mv = sv.random_word_move(rng.choice((i, j)))
                if mv is None:
                    continue
                r = sv.word_change_delta(*mv)
                if r is None:
                    continue
                delta, new = r
                if delta <= 0 or rng.random() < 0.001:
                    sv.apply_word(mv[0], new)
                continue
            scored = [(sv.try_pair(i, j, f), f) for f in cand]
            scored = [(s, f) for s, f in scored if s is not None]
            if not scored:
                continue
            mn = min(s for s, _ in scored)
            pick = [f for s, f in scored if s == mn]
            sv.apply_pair(i, j, rng.choice(pick) if rng.random() < 0.9
                          else rng.choice([f for _, f in scored]))
        else:
            # coverage or c2 trouble: word move
            if sv.cov_cost() > 0:
                bad_pts = [a for a in range(N) if sv.point_cov(a) > 0]
                a = rng.choice(bad_pts)
                # try a word move in a slot of an arm, keeping other points
                for _ in range(30):
                    mv = sv.random_word_move()
                    if mv is None:
                        continue
                    r = sv.word_change_delta(*mv)
                    if r is None:
                        continue
                    delta, new = r
                    if delta <= 0:
                        sv.apply_word(mv[0], new)
                        break
            else:
                mv = sv.random_word_move()
                if mv is None:
                    continue
                r = sv.word_change_delta(*mv)
                if r is None:
                    continue
                delta, new = r
                if delta <= 0 or rng.random() < 0.01:
                    sv.apply_word(mv[0], new)
    return sv, sv.cost()


def to_words_pairs(sv):
    words = {k: masks_to_word(sv.wm[k]) for k in range(sv.n)}
    arms = {1: list(sv.B), 2: list(sv.C)}
    pairs = {}
    for (i, j), c in sv.pc.items():
        pairs[(i, j)] = c
    return arms, words, pairs


def write_witness(path, arms, words, pairs, comment=""):
    with open(path, "w") as fh:
        fh.write(f"# {comment}\n")
        fh.write("template lean-template-15-twisted=true\n")
        for c, vs in arms.items():
            fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
        for v in sorted(words):
            fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
        for (x, y) in sorted(pairs):
            fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--iters", type=int, default=2000000)
    ap.add_argument("--init", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--pword", type=float, default=0.03)
    a = ap.parse_args()
    words = None
    if a.init:
        tpl, arms, w, p = read_witness(a.init)
        words = [tuple(w[k]) for k in range(len(w))]
    sv, c = search(words, a.seed, a.iters, p_word=a.pword,
                   log=lambda s: print(s, flush=True))
    arms, words, pairs = to_words_pairs(sv)
    bad = check_two_arm(M, arms, words, pairs)
    print("final cost", c, " independent check failures:", len(bad), bad[:3])
    if a.out and not bad:
        write_witness(a.out, arms, words, pairs, "min-conflicts")
        print("wrote", a.out)
