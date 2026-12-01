#!/usr/bin/env python3
"""Build exact row-06861 C18 + pairwise Lemma-D outside-union formula."""
import gzip, hashlib, itertools, json
from pathlib import Path
from pysat.card import CardEnc, EncType

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = REPO / "results/k58-wall-16161411-near-copy-2026-12-01/parent-plus-Clause18.cnf.gz"
OUT = HERE / "work/06861-c18-dpair-dglobal.cnf"
EXPECTED_SOURCE = "e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305"
EXPECTED_PARENT = "90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae"
C18 = (-294, -730, -1554, -2494, -3550, -3554, -3558, -3562, -3566,
       -3606, -3610, -3614, -3618, -3622)
M = frozenset((0, 1, 3, 7, 12, 33, 34, 35, 36, 37, 47, 48, 49, 50, 51))
SENDERS = tuple(range(18, 33))
BLOCK1 = frozenset(range(17, 33))
U = tuple(z for z in range(58) if z not in M and z not in BLOCK1)
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}

def lit(u, v, colour=1):
    return 4 * EI[tuple(sorted((u, v)))] + colour + 1

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def read_dimacs(path):
    raw = path.read_text().splitlines()
    noncomments = [s for s in raw if s and not s.startswith("c")]
    hdr = noncomments[0].split()
    assert hdr[:2] == ["p", "cnf"]
    nv, nc = map(int, hdr[2:])
    clauses = [tuple(map(int, s.split()[:-1])) for s in noncomments[1:]]
    assert len(clauses) == nc and all(s.split()[-1] == "0" for s in noncomments[1:])
    assert all(a and abs(a) <= nv for c in clauses for a in c)
    return raw, nv, clauses

def main():
    (HERE / "work").mkdir(exist_ok=True)
    plain = HERE / "work/source-c18.cnf"
    with gzip.open(SOURCE, "rb") as src, plain.open("wb") as dst:
        for b in iter(lambda: src.read(1 << 20), b""): dst.write(b)
    assert sha(plain) == EXPECTED_SOURCE
    raw, nv, clauses = read_dimacs(plain)
    assert (nv, len(clauses)) == (19533, 184336)
    assert clauses[-1] == C18
    cset = {frozenset(c) for c in clauses}
    units = {c[0] for c in clauses if len(c) == 1}

    # Check the exact fixed M=N_1(17), and root triangles needed for all D pairs.
    for z in range(58):
        if z == 17: continue
        expected = lit(17, z) if z in M else -lit(17, z)
        assert expected in units, (17, z, expected)
    for x in SENDERS:
        assert lit(0, x) in units and lit(0, 17) in units
        assert frozenset((-lit(0, 17), -lit(0, x), -lit(17, x))) in cset
        for y in SENDERS:
            if x < y:
                assert frozenset((-lit(0, x), -lit(0, y), -lit(x, y))) in cset

    # Verify the retained source really is the frozen parent byte-for-byte apart
    # from its header clause count and final C18 line.
    parent = HERE / "work/source-parent.cnf"
    plines = raw[:]
    h = next(i for i, s in enumerate(plines) if s.startswith("p "))
    last = max(i for i, s in enumerate(plines) if s and not s.startswith("c"))
    assert tuple(map(int, plines[last].split()[:-1])) == C18
    plines[h] = "p cnf 19533 184335"
    del plines[last]
    parent.write_text("\n".join(plines) + "\n")
    assert sha(parent) == EXPECTED_PARENT

    added = []
    defs = []
    cards = []
    nextvar = nv
    for x, y in itertools.combinations(SENDERS, 2):
        q = []
        for z in U:
            nextvar += 1
            v = nextvar
            a, b = lit(x, z), lit(y, z)
            q.append(v)
            dc = [(-v, a, b), (-a, v), (-b, v)]
            defs.extend(dc)
            added.extend(dc)
        card = CardEnc.atleast(lits=q, bound=4, top_id=nextvar,
                               encoding=EncType.seqcounter)
        cc = [tuple(c) for c in card.clauses]
        assert cc and max(abs(a) for c in cc for a in c) > nextvar
        assert all(abs(a) <= card.nv for c in cc for a in c)
        nextvar = card.nv
        cards.append({"pair": [x, y], "q_first": q[0], "q_last": q[-1],
                      "U": U, "atleast": 4, "clauses": len(cc),
                      "max_variable": nextvar})
        added.extend(cc)

    # D3: each non-c colour occurs at 17 (their degrees sum to 42 and each is
    # at most 16), so three representatives have outside union at least 9.
    pair_clause_count = len(added)
    global_q = []
    for z in U:
        nextvar += 1
        v = nextvar
        edge_lits = [lit(x, z) for x in SENDERS]
        dc = [tuple([-v] + edge_lits)] + [(-a, v) for a in edge_lits]
        global_q.append(v)
        added.extend(dc)
    global_definition_clauses = len(added) - pair_clause_count
    global_card = CardEnc.atleast(lits=global_q, bound=9, top_id=nextvar,
                                  encoding=EncType.seqcounter)
    global_card_clauses = [tuple(c) for c in global_card.clauses]
    nextvar = global_card.nv
    added.extend(global_card_clauses)
    global_record = {"q_first": global_q[0], "q_last": global_q[-1],
                     "U": U, "atleast": 9, "senders": list(SENDERS),
                     "definition_clauses": global_definition_clauses,
                     "cardinality_clauses": len(global_card_clauses),
                     "max_variable": nextvar}

    # Retain exact source line bytes as text and append only the new clauses.
    first_header = next(i for i, s in enumerate(raw) if s.startswith("p "))
    out_lines = raw[:]
    out_lines[first_header] = f"p cnf {nextvar} {len(clauses)+len(added)}"
    out_lines.extend(" ".join(map(str, c)) + " 0" for c in added)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text("\n".join(out_lines) + "\n")
    out_raw, out_nv, out_clauses = read_dimacs(tmp)
    assert out_nv == nextvar and len(out_clauses) == len(clauses) + len(added)
    assert out_clauses[:len(clauses)] == clauses
    assert out_clauses[len(clauses):] == [tuple(c) for c in added]
    tmp.replace(OUT)
    manifest = {
        "target": "row 06861 parent + C18 + pairwise D outside-union >=4 and global D3 outside-union >=9",
        "source_gzip": str(SOURCE.relative_to(REPO)),
        "source_plain_sha256": EXPECTED_SOURCE,
        "frozen_parent_sha256": EXPECTED_PARENT,
        "source_variables": nv, "source_clauses": len(clauses),
        "M": sorted(M), "senders": list(SENDERS), "outside_universe": U,
        "pair_count": len(cards), "pair_definition_clauses": len(defs),
        "pair_cardinality_clauses": pair_clause_count-len(defs),
        "pair_total_clauses": pair_clause_count,
        "global": global_record,
        "variables": nextvar, "clauses": len(out_clauses),
        "sha256": sha(OUT), "bytes": OUT.stat().st_size,
        "encoding": "pair q<->(a OR b), three clauses, atleast4; global q<->OR_15 a, sixteen clauses, atleast9; PySAT sequential counters",
        "pairs": cards,
        "scope": "semantic strengthening only until a complete DRAT-verified UNSAT verdict exists"
    }
    (HERE / "work/dpair-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k:v for k,v in manifest.items() if k != "pairs"}, indent=2))

if __name__ == "__main__": main()
