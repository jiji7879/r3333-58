"""Local search (simulated annealing / min-conflicts) on the two-arm instance.

A word is a map A -> {0,1,2,3} with exactly five zeros and independent parts.
The search keeps every word valid *by construction*: a move is either

  part move   one point of a non-zero part changes to another non-zero part
  zero swap   a zero point and a non-zero point exchange colours

both preserve "exactly five zeros" and are accepted only if the parts stay
independent.  Cost = number of violated constraints:

  cov    for every a in A: 4 <= s_B(a) <= 5, 4 <= s_C(a) <= 5, s_B+s_C >= 9
  dom    every pair's colour is admissible for its two words
  tri    no monochromatic triangle inside an arm or across the two arms
  c2     every slot has at most five colour-0 partners inside each arm

(C3, the six-set clauses, follows from dom + tri + R(3,3)=6.)  Cost 0 is a
model; `__main__` validates it with model.check_two_arm before writing it.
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


class State:
    def __init__(self, nB=14, nC=14, words=None, rng=None):
        self.rng = rng or random.Random(12345)
        self.arm = [1] * nB + [2] * nC
        self.n = nB + nC
        self.nB, self.nC = nB, nC
        self.B = [k for k in range(self.n) if self.arm[k] == 1]
        self.C = [k for k in range(self.n) if self.arm[k] == 2]
        self.wm = []
        for k in range(self.n):
            if words is None:
                self.wm.append(word_masks(self.random_word()))
            else:
                assert valid_word(words[k]), (k, words[k])
                self.wm.append(word_masks(words[k]))
        self.pc = [[-1] * self.n for _ in range(self.n)]
        for i, j in itertools.combinations(range(self.n), 2):
            d = self.domain(i, j)
            cand = [f for f in range(4) if d >> f & 1]
            c = self.rng.choice(cand) if cand else self.rng.choice(
                [f for f in range(4) if not (self.arm[i] == self.arm[j] == f)])
            self.pc[i][j] = self.pc[j][i] = c
        self.tris = list(itertools.combinations(range(self.n), 3))
        self.tri_of_pair = {}
        for (i, j, k) in self.tris:
            for p in ((i, j), (i, k), (j, k)):
                self.tri_of_pair.setdefault(p, []).append((i, j, k))
        self.recount()

    # ---------------------------------------------------------------- words
    def random_word(self):
        while True:
            pts = list(range(N))
            self.rng.shuffle(pts)
            f = [0] * N
            ok = True
            for a in pts[5:]:
                cand = []
                for c in (1, 2, 3):
                    blocked = False
                    for b in range(N):
                        if f[b] == c and (ADJ[c][a] >> b & 1):
                            blocked = True
                            break
                    if not blocked:
                        cand.append(c)
                if not cand:
                    ok = False
                    break
                f[a] = self.rng.choice(cand)
            if ok:
                return f

    def domain(self, i, j):
        a, b = self.wm[i], self.wm[j]
        d = 0
        for f in range(4):
            if self.arm[i] == self.arm[j] == f:
                continue
            if not (a[f] & b[f]):
                d |= 1 << f
        return d

    def pair_ok(self, i, j):
        return bool(self.domain(i, j) >> self.pc[i][j] & 1)

    # ---------------------------------------------------------------- cost
    def point_cov(self, a):
        bit = 1 << a
        sB = sum(1 for k in self.B if self.wm[k][0] & bit)
        sC = sum(1 for k in self.C if self.wm[k][0] & bit)
        c = max(0, 4 - sB) + max(0, sB - 5)
        c += max(0, 4 - sC) + max(0, sC - 5)
        c += max(0, 9 - (sB + sC))
        return c

    def cov_cost(self):
        return sum(self.point_cov(a) for a in range(N))

    def dom_cost(self):
        return sum(0 if self.pair_ok(i, j) else 1
                   for i, j in itertools.combinations(range(self.n), 2))

    def tri_cost(self):
        c = 0
        for (i, j, k) in self.tris:
            f = self.pc[i][j]
            if self.pc[i][k] == f and self.pc[j][k] == f:
                c += 1
        return c

    def c2_cost(self):
        c = 0
        for k in range(self.n):
            for vs in (self.B, self.C):
                t = sum(1 for u in vs if u != k and self.pc[k][u] == 0)
                c += max(0, t - 5)
        return c

    def recount(self):
        self.c_cov = self.cov_cost()
        self.c_dom = self.dom_cost()
        self.c_tri = self.tri_cost()
        self.c_c2 = self.c2_cost()
        self.cost = self.c_cov + self.c_dom + self.c_tri + self.c_c2
        return self.cost

    # ---------------------------------------------------------------- moves
    def change_delta(self, k, changes):
        """changes: list of (point, new colour).  Returns (dcov, ddom), or None
        if a part would stop being independent."""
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
        touched = [p for p, _ in changes if (old[0] >> p & 1) or (new[0] >> p & 1)]
        dcov = 0
        if touched:
            before = sum(self.point_cov(p) for p in touched)
            self.wm[k] = new
            after = sum(self.point_cov(p) for p in touched)
            self.wm[k] = old
            dcov = after - before
        self.wm[k] = new
        ddom = 0
        for u in range(self.n):
            if u == k:
                continue
            i, j = (k, u) if k < u else (u, k)
            ok_new = self.pair_ok(i, j)
            self.wm[k] = old
            ok_old = self.pair_ok(i, j)
            self.wm[k] = new
            ddom += (0 if ok_new else 1) - (0 if ok_old else 1)
        self.wm[k] = old
        return dcov, ddom

    def apply_change(self, k, changes):
        m = list(self.wm[k])
        for p, g in changes:
            for f in range(4):
                m[f] &= ~(1 << p)
            m[g] |= 1 << p
        self.wm[k] = m

    def pair_delta(self, i, j, new):
        old = self.pc[i][j]
        was_ok = bool(self.domain(i, j) >> old & 1)
        self.pc[i][j] = self.pc[j][i] = new
        now_ok = bool(self.domain(i, j) >> new & 1)
        dtri = 0
        for (a, b, c) in self.tri_of_pair[(i, j)]:
            now = (self.pc[a][b] == self.pc[a][c] == self.pc[b][c])
            self.pc[i][j] = self.pc[j][i] = old
            was = (self.pc[a][b] == self.pc[a][c] == self.pc[b][c])
            self.pc[i][j] = self.pc[j][i] = new
            dtri += (1 if now else 0) - (1 if was else 0)
        dc2 = 0
        if old == 0 or new == 0:
            for k in (i, j):
                for vs in (self.B, self.C):
                    t_new = sum(1 for u in vs if u != k and self.pc[k][u] == 0)
                    self.pc[i][j] = self.pc[j][i] = old
                    t_old = sum(1 for u in vs if u != k and self.pc[k][u] == 0)
                    self.pc[i][j] = self.pc[j][i] = new
                    dc2 += max(0, t_new - 5) - max(0, t_old - 5)
        self.pc[i][j] = self.pc[j][i] = old
        return (0 if now_ok else 1) - (0 if was_ok else 1), dtri, dc2

    def apply_pair(self, i, j, new):
        self.pc[i][j] = self.pc[j][i] = new


def random_change(st, rng):
    """A move that preserves "five zeros and independent parts"."""
    k = rng.randrange(st.n)
    m = st.wm[k]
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


def run(seed=1, iters=200000, words=None, temp0=1.0, target=0, nB=14, nC=14,
        log=None, mix=0.5):
    rng = random.Random(seed)
    st = State(nB, nC, words, rng)
    best = st.cost
    if log:
        log(f"start cost {st.cost} (cov {st.c_cov} dom {st.c_dom} tri {st.c_tri} c2 {st.c_c2})")
    for it in range(iters):
        if st.cost <= target:
            break
        T = temp0 * (1.0 - it / iters) + 0.02
        if rng.random() < mix:
            mv = random_change(st, rng)
            if mv is None:
                continue
            k, changes = mv
            r = st.change_delta(k, changes)
            if r is None:
                continue
            delta = r[0] + r[1]
            if delta <= 0 or rng.random() < pow(2.718281828, -delta / T):
                st.apply_change(k, changes)
                st.c_cov += r[0]
                st.c_dom += r[1]
                st.cost += delta
        else:
            i, j = sorted(rng.sample(range(st.n), 2))
            old = st.pc[i][j]
            new = rng.randrange(4)
            if new == old or (st.arm[i] == st.arm[j] == new):
                continue
            ddom, dtri, dc2 = st.pair_delta(i, j, new)
            delta = ddom + dtri + dc2
            if delta <= 0 or rng.random() < pow(2.718281828, -delta / T):
                st.apply_pair(i, j, new)
                st.c_dom += ddom
                st.c_tri += dtri
                st.c_c2 += dc2
                st.cost += delta
        if st.cost < best:
            best = st.cost
            if log:
                log(f"it {it}: best {best} (cov {st.c_cov} dom {st.c_dom} "
                    f"tri {st.c_tri} c2 {st.c_c2})")
    chk = st.recount()
    return st, chk


def to_words_pairs(st):
    words = {k: masks_to_word(st.wm[k]) for k in range(st.n)}
    arms = {1: list(st.B), 2: list(st.C)}
    pairs = {(i, j): st.pc[i][j] for i, j in itertools.combinations(range(st.n), 2)}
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
    ap.add_argument("--iters", type=int, default=200000)
    ap.add_argument("--init", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--mix", type=float, default=0.5)
    ap.add_argument("--temp", type=float, default=1.0)
    a = ap.parse_args()
    words = None
    if a.init:
        tpl, arms, w, p = read_witness(a.init)
        words = [tuple(w[k]) for k in range(len(w))]
    st, chk = run(a.seed, a.iters, words, a.temp, mix=a.mix,
                  log=lambda s: print(s, flush=True))
    arms, words, pairs = to_words_pairs(st)
    bad = check_two_arm(M, arms, words, pairs)
    print("final cost", st.cost, " recounted", chk,
          "(cov %d dom %d tri %d c2 %d)" % (st.c_cov, st.c_dom, st.c_tri, st.c_c2))
    print("independent check failures:", len(bad), bad[:5])
    if a.out and not bad:
        write_witness(a.out, arms, words, pairs, "local search")
        print("wrote", a.out)
