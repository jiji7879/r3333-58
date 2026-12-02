#!/usr/bin/env python3
"""Case split of K58 row 00457a253b04 on the colour-1 neighbourhood of one more high-degree vertex.

The row needs at least four of the interchangeable class-1 vertices 17..29 to have at least 14
colour-1 neighbours outside class 1.  Without the twin symmetry clauses we may take 17, 18, 19, 20.
Vertex 17 then has at most 5 such neighbours in each of classes 0, 2, 3 (root caps), so its sizes
are (5,5,5), (4,5,5), (5,4,5) or (5,5,4); in class 0 they form a colour-1-free set of the pinned
colouring; in classes 2 and 3 the nine/nine interchangeable vertices may be taken first-come.
Each case fixes, for all 43 outside vertices, whether the edge to 17 has colour 1.

  python3 sender_cases.py list                      count the cases
  python3 sender_cases.py run --out DIR [--seconds 5] [--jobs 8] [--limit N] [--shape 555]
  python3 sender_cases.py summary --out DIR

`run` is a triage pass: Kissat with a short cap, no proof files, resumable (results.jsonl).
A refuted case here is a solver answer without a checked proof; an "open" case is undecided.
"""
import argparse, collections, json, os, subprocess, sys, tempfile, time
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDGES = list(combinations(range(58), 2)); P = 4 * len(EDGES); EI = {e: i for i, e in enumerate(EDGES)}
var = lambda a, b, c: 4 * EI[(min(a, b), max(a, b))] + 1 + c
A = list(range(1, 16)); C = list(range(30, 44)); D = list(range(44, 58))
SC, SD, TC, TD = list(range(30, 35)), list(range(44, 49)), list(range(35, 44)), list(range(49, 58))
GUARD = {17: 11598, 18: 12076, 19: 12554, 20: 13032}

def load(path):
    lines = [l for l in Path(path).read_text().split("\n") if l.strip()]
    pos = {}
    for l in lines[1:]:
        t = l.split()
        if len(t) == 2 and 0 < int(t[0]) <= P: pos[EDGES[(int(t[0]) - 1) // 4]] = (int(t[0]) - 1) % 4
    return lines[0].split(), "\n".join(lines[1:]) + "\n", pos

def cases(pos):
    free = lambda k: [s for s in combinations(A, k) if not any(pos[(a, b)] == 1 for a, b in combinations(s, 2))]
    canon = lambda spec, tw, k: [tuple(s) + tuple(tw[:k - j]) for j in range(min(k, 5) + 1) for s in combinations(spec, j)]
    for shape, (ka, kc, kd) in (("555", (5, 5, 5)), ("455", (4, 5, 5)), ("545", (5, 4, 5)), ("554", (5, 5, 4))):
        for a in free(ka):
            for c in canon(SC, TC, kc):
                for d in canon(SD, TD, kd):
                    yield shape, a, c, d

def units(case):
    _, a, c, d = case
    out = list(GUARD.values())
    for cls, s in ((A, a), (C, c), (D, d)):
        out += [var(17, y, 1) if y in s else -var(17, y, 1) for y in cls]
    return out

def solve(job):
    key, case, head, body, kissat, secs = job
    u = units(case)
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "q.cnf")
        with open(f, "w") as out:
            out.write(f"p cnf {head[2]} {int(head[3]) + len(u)}\n" + body + "".join(f"{x} 0\n" for x in u))
        t = time.time()
        r = subprocess.run([kissat, "-q", "--unsat", "--factor=false", f"--time={int(secs)}", f], capture_output=True, text=True)
    return {"case": key, "shape": case[0], "A": case[1], "C": case[2], "D": case[3],
            "result": {10: "SAT", 20: "UNSAT"}.get(r.returncode, "open"), "seconds": round(time.time() - t, 2)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("list", "run", "summary"))
    ap.add_argument("--formula", default=str(HERE / "capped.cnf"))
    ap.add_argument("--out", default=str(HERE / "sender_run"))
    ap.add_argument("--seconds", type=int, default=5)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shape", default="")
    ap.add_argument("--kissat", default=os.path.expanduser("~/k58-solver/nested-cc/bin/kissat"))
    a = ap.parse_args()
    out = Path(a.out); log = out / "results.jsonl"
    if a.command == "summary":
        rows = [json.loads(l) for l in log.read_text().split("\n") if l.strip()]
        t = collections.Counter((r["shape"], r["result"]) for r in rows)
        print(json.dumps({"cases_done": len(rows), "by_shape_and_result": {f"{k[0]} {k[1]}": v for k, v in sorted(t.items())},
                          "solver_seconds": round(sum(r["seconds"] for r in rows))}, indent=2)); return
    head, body, pos = load(a.formula)
    all_cases = [c for c in cases(pos) if not a.shape or c[0] == a.shape]
    if a.command == "list":
        print(json.dumps({"cases": len(all_cases), "by_shape": dict(collections.Counter(c[0] for c in all_cases))}, indent=2)); return
    if not os.access(a.kissat, os.X_OK): sys.exit(f"kissat not found at {a.kissat}")
    out.mkdir(parents=True, exist_ok=True)
    done = {json.loads(l)["case"] for l in log.read_text().split("\n") if l.strip()} if log.exists() else set()
    todo = [(i, c) for i, c in enumerate(all_cases) if f"{c[0]}:{i}" not in done]
    if a.limit: todo = todo[:a.limit]
    print(f"{len(all_cases)} cases, {len(done)} already done, running {len(todo)}", flush=True)
    t0 = time.time(); tally = collections.Counter()
    with ThreadPoolExecutor(a.jobs) as ex, log.open("a") as stream:
        for n, r in enumerate(ex.map(solve, [(f"{c[0]}:{i}", c, head, body, a.kissat, a.seconds) for i, c in todo]), 1):
            stream.write(json.dumps(r) + "\n"); stream.flush(); tally[r["result"]] += 1
            if n % 200 == 0: print(f"  {n}/{len(todo)} {dict(tally)} elapsed {int(time.time() - t0)}s", flush=True)
    print(f"finished: {dict(tally)}")
    if tally["SAT"]: print("A SAT answer means the row itself would be satisfiable: check it before anything else.")

if __name__ == "__main__":
    main()
