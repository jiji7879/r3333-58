"""Local auxiliary normalization for one attached K15 witness.

No physical edge, host, red support, centre, root template, or parent palette is
changed.  The transfer consists only of permuting template labels.  It reduces
an exact satisfiability cover to (kind, palette=0, root-orbit representative):
3 U branches plus 9 T branches.
"""
from functools import lru_cache
from compact_support import T15, PERMS


def signatures(M):
    return [tuple(sum(j != i and M[i][j] == c for j in range(15)) for c in range(3))
            for i in range(15)]


@lru_cache(None)
def automorphisms(kind):
    M = T15[kind]
    answer = []

    def visit(prefix, used):
        i = len(prefix)
        if i == 15:
            answer.append(tuple(prefix))
            return
        for v in range(15):
            if v not in used and all(M[i][j] == M[v][prefix[j]] for j in range(i)):
                visit(prefix + [v], used | {v})

    visit([], set())
    result = tuple(answer)
    assert len(result) == {"U": 10, "T": 2}[kind]
    return result


@lru_cache(None)
def root_representatives(kind):
    A = automorphisms(kind)
    return tuple(r for r in range(15) if r == min(g[r] for g in A))


@lru_cache(None)
def palette_realizer(kind, palette):
    """Find q with M[q_i,q_j] = PERMS[palette][M_i,j] for every i,j."""
    M = T15[kind]
    p = PERMS[palette]
    source_sig = signatures(M)
    target_sig = signatures(M)
    assigned, used = [], set()

    def visit():
        i = len(assigned)
        if i == 15:
            return tuple(assigned)
        for q in range(15):
            if q in used:
                continue
            if any(source_sig[i][c] != target_sig[q][p[c]] for c in range(3)):
                continue
            if any(M[q][assigned[j]] != p[M[i][j]] for j in range(i)):
                continue
            assigned.append(q)
            used.add(q)
            answer = visit()
            if answer is not None:
                return answer
            used.remove(q)
            assigned.pop()
        return None

    answer = visit()
    assert answer is not None, (kind, palette)
    assert all(M[answer[i]][answer[j]] == p[M[i][j]]
               for i in range(15) for j in range(i + 1, 15))
    return answer


def normalize(kind, palette, placement):
    """Relabel an old placement to palette 0 and a root-orbit representative.

    placement[i] is the host at old source-template position i; host 0 can be
    anywhere.  Returns (normal_key, normal_placement, source_to_normal).
    source_to_normal is a bijection h with normal_placement[h[i]]=placement[i].
    """
    assert kind in "UT" and 0 <= palette < 6 and len(placement) == 15
    assert len(set(placement)) == 15 and placement.count(0) == 1
    old_root = placement.index(0)
    q = palette_realizer(kind, palette)
    middle = [None] * 15
    for i in range(15):
        middle[q[i]] = placement[i]
    middle_root = q[old_root]
    representative = min(g[middle_root] for g in automorphisms(kind))
    assert representative in root_representatives(kind)
    # Deterministic choice; no physical canonicalization is being assumed.
    g = min(g for g in automorphisms(kind) if g[middle_root] == representative)
    normal = [None] * 15
    source_to_normal = [None] * 15
    for i in range(15):
        h = g[q[i]]
        normal[h] = placement[i]
        source_to_normal[i] = h
    assert normal[representative] == 0
    assert len(set(normal)) == 15 and all(x is not None for x in normal)
    # This is the decisive physical identity: old p-coloured edges remain the
    # same host edges and are now interpreted by palette-0 template edges.
    M = T15[kind]
    p = PERMS[palette]
    h = source_to_normal
    assert all(M[h[i]][h[j]] == p[M[i][j]]
               for i in range(15) for j in range(i + 1, 15))
    return (kind, 0, representative), tuple(normal), tuple(h)


def denormalize(kind, palette, normal_placement, source_to_normal):
    """Reconstruct the exact old placement, including its old root position."""
    h = source_to_normal
    assert len(h) == 15 and sorted(h) == list(range(15))
    old = tuple(normal_placement[h[i]] for i in range(15))
    normalized_again, _, h_again = normalize(kind, palette, old)
    assert normalized_again == (kind, 0, normal_placement.index(0))
    assert tuple(h_again) == tuple(h)
    return old
