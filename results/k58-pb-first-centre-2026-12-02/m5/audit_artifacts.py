"""Independent finite reconstruction of the supplied support/root/word tables.

No repository generation function is called and no files are overwritten.
The script compares semantic contents, not just counts or entry lengths.
"""
import collections
import functools
import gzip
import hashlib
import itertools
import json
import os
import resource
import sys
import time

DIFFERENCE = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}
SHAPES = ((4, 5, 5), (5, 4, 5), (5, 5, 4), (5, 5, 5))


def matrix(order, kind):
    M = []
    for u in range(order):
        row = []
        for v in range(order):
            c = DIFFERENCE[u ^ v]
            if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
                c = (0, 2, 1)[c]
            row.append(c)
        M.append(tuple(row))
    return tuple(M)


def degrees(M, S, colour):
    return [sum(v != u and M[u][v] == colour for v in S) for u in S]


@functools.lru_cache(None)
def ordered_paths(M, S, group_colour, path_colour):
    expected = [1, 1, 2, 2] if len(S) == 4 else [2, 2, 2, 2, 2]
    assert sorted(degrees(M, S, path_colour)) == expected
    # This independently checks the root-star/no-group-colour premise.
    assert all(M[u][v] != group_colour for u, v in itertools.combinations(S, 2))
    answer = []
    for order in itertools.permutations(S):
        pairs = list(zip(order, order[1:]))
        if len(S) == 5:
            pairs.append((order[-1], order[0]))
        if all(M[u][v] == path_colour for u, v in pairs):
            answer.append(order)
    return tuple(answer)


def sha256(path, opener=open):
    h = hashlib.sha256()
    with opener(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main(data_dir):
    begin = time.monotonic()
    masks = json.load(open(os.path.join(data_dir, "support_masks.json")))
    roots = json.load(open(os.path.join(data_dir, "root_words.json")))
    with gzip.open(os.path.join(data_dir, "cross_words.json.gz"), "rt") as f:
        words = json.load(f)
    receipt = {
        "schema": "m5-independent-artifact-audit-v1",
        "data_dir": data_dir,
        "sha256": {
            "support_masks.json": sha256(os.path.join(data_dir, "support_masks.json")),
            "cross_words.json.gz": sha256(os.path.join(data_dir, "cross_words.json.gz")),
            "cross_words_uncompressed.json": sha256(
                os.path.join(data_dir, "cross_words.json.gz"), gzip.open),
        },
        "templates": {},
    }
    for name in ("U15", "T15", "U16", "T16"):
        order, kind = int(name[1:]), name[0]
        M = matrix(order, kind)
        assert roots[name]["order"] == order and roots[name]["kind"] == kind
        assert len(roots[name]["roots"]) == order
        assert [list(row) for row in M] == roots[name]["matrix"]
        # Rebuild generic masks: no raw-0 edge and raw-1 P4/C5 degree sequence.
        rebuilt_masks = []
        for size in (4, 5):
            expected = [1, 1, 2, 2] if size == 4 else [2] * 5
            for S in itertools.combinations(range(order), size):
                if any(M[u][v] == 0 for u, v in itertools.combinations(S, 2)):
                    continue
                if sorted(degrees(M, S, 1)) == expected:
                    rebuilt_masks.append(S)
        rebuilt_masks.sort()  # generator sorts the union, not size-then-vertex order
        actual_masks = [tuple(row["vertices"]) for row in masks[name]]
        assert actual_masks == rebuilt_masks
        assert all(row["mask"] == sum(1 << v for v in row["vertices"])
                   and row["size"] == len(row["vertices"]) for row in masks[name])

        rebuilt_words = {shape: set() for shape in SHAPES}
        local_word_counts = collections.defaultdict(collections.Counter)
        mask_membership = collections.Counter()
        raw_occurrences = collections.Counter()
        for rr in roots[name]["roots"]:
            root = rr["root"]
            assert root in range(order)
            assert [c["template_colour"] for c in rr["classes"]] == [0, 1, 2]
            expected_classes = [tuple(v for v in range(order) if v != root and M[root][v] == b)
                                for b in range(3)]
            assert rr["root_degree_by_template_colour"] == list(map(len, expected_classes))
            for b, cls in enumerate(rr["classes"]):
                S = expected_classes[b]
                assert tuple(cls["vertices"]) == S and cls["size"] == len(S)
                mask = sum(1 << v for v in S)
                mask_membership[b, mask in {sum(1 << v for v in X) for X in rebuilt_masks}] += 1
                assert [sh["path_colour"] for sh in cls["shapes"]] == [c for c in range(3) if c != b]
                for sh in cls["shapes"]:
                    c = sh["path_colour"]
                    options = ordered_paths(M, S, b, c)
                    expected_shape = "P4" if len(S) == 4 else "C5"
                    expected_degrees = [1, 1, 2, 2] if len(S) == 4 else [2] * 5
                    assert sh["shape"] == expected_shape and sh["edge_colour"] == c
                    assert sh["degree_sequence"] == expected_degrees
                    assert sh["number_of_ordered_labelings"] == len(options)
                    assert tuple(sh["ordered_vertices"]) == options[0]
                    edge_pairs = list(zip(options[0], options[0][1:]))
                    if len(S) == 5:
                        edge_pairs.append((options[0][-1], options[0][0]))
                    assert sh["edge_pairs"] == [list(e) for e in edge_pairs]
            for group_colours in itertools.permutations(range(3)):
                groups = [tuple(v for v in range(order) if v != root and M[root][v] == b)
                          for b in group_colours]
                sizes = tuple(map(len, groups))
                if sizes not in SHAPES:
                    continue
                choices = []
                for b, S in zip(group_colours, groups):
                    variants = []
                    for c in range(3):
                        if c != b:
                            variants.extend(ordered_paths(M, S, b, c))
                    choices.append(variants)
                local = set()
                for ws in itertools.product(*choices):
                    entries = []
                    for gi, gj in ((0, 1), (0, 2), (1, 2)):
                        entries.extend(M[u][v] for u in ws[gi] for v in ws[gj])
                    word = tuple(entries)
                    rebuilt_words[sizes].add(word)
                    local.add(word)
                    raw_occurrences[sizes] += 1
                local_word_counts[sizes][len(local)] += 1

        actual_words = {tuple(map(int, key.split("/"))): {tuple(w) for w in entries}
                        for key, entries in words[name].items()}
        assert actual_words == rebuilt_words
        receipt["templates"][name] = {
            "support_counts_by_size": dict(collections.Counter(map(len, rebuilt_masks))),
            "support_total": len(rebuilt_masks),
            "word_counts": {"/".join(map(str, s)): len(rebuilt_words[s]) for s in SHAPES},
            "raw_word_occurrences": {"/".join(map(str, s)): raw_occurrences[s] for s in SHAPES},
            "local_distinct_word_count_multiplicities": {
                "/".join(map(str, s)): dict(local_word_counts[s]) for s in SHAPES},
            "root_class_in_support_masks": {
                f"colour_{b}": {"inside": mask_membership[b, True],
                                  "outside": mask_membership[b, False]}
                for b in range(3)},
        }
        print(name, json.dumps(receipt["templates"][name], sort_keys=True), flush=True)
    receipt["status"] = "PASS: exact semantic reconstruction of all masks/charts/words"
    receipt["wall_seconds"] = round(time.monotonic() - begin, 3)
    receipt["maxrss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return receipt


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: audit_artifacts.py TABLE_DIRECTORY RECEIPT_JSON")
    result = main(sys.argv[1])
    with open(sys.argv[2], "w") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "wall_seconds", "maxrss_kib")}, indent=2))
