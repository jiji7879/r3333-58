#!/usr/bin/env python3
"""Close one parent of K58 row 00457a253b04 by Theorem C, with a twin-symmetric case split.

Put this file next to near_copy.py, sender_cases.py and row.cnf (~/k58-sender-cases).

For a parent (vertex 17 with colour-1 neighbourhood Z fixed) and x in {18, 19, 20}, the claim
is that   F_x = row.cnf + parent units + "x has at most 14 colour-1 neighbours in Z ∪ {0}"
is unsatisfiable.  F_x is split into cases:

  level 1: x's colour-1 neighbours in class 0 (a set A) and in class 2 (a set C) are fixed;
  level 2: (only for level-1 cases still undecided) also x's set D in class 3.

A ranges over the colour-1-free 4- and 5-sets of the pinned class 0; C and D over 4- and
5-subsets of their class, taken up to permutations of the class's twins that keep Z fixed
(twins of class 2 are 35..43, of class 3 49..57; a representative uses the specials it
contains plus the FIRST twins inside Z and the FIRST twins outside Z).  Sizes: each class has
at most 5 (R(3,3) = 6: the set has no edge of colour 1 nor of the root's colour), and the
guard gives at least 14 in total, so each class has 4 or 5 and at most one has 4.
See README.md for why the symmetry and the size argument cover F_x completely.

Every refuted case is solved with a DRAT proof that drat-trim checks at once (unless
--no-check).  The parent is CLOSED when two of x = 18, 19, 20 are fully refuted and verified (Lemma D),
or all three (Theorem C).

  python3 near_split.py run --parent 1500 [--x 18,19,20] [--jobs 8] [--t1 20] [--t2 300]
  python3 near_split.py summary --parent 1500
  python3 near_split.py export --parent 1500 --x 18 --case 17   # write one case's CNF
"""
import argparse, collections, itertools, json, os, subprocess, sys, tempfile, time
from math import comb
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sender_cases as S
import near_copy as N
var = S.var
CLASS0 = list(range(1, 16)); CLASS2 = list(range(30, 44)); CLASS3 = list(range(44, 58))
SPEC2, TWIN2 = CLASS2[:5], CLASS2[5:]; SPEC3, TWIN3 = CLASS3[:5], CLASS3[5:]

def reps(spec, twins, Z, size):
    """Orbit representatives of size-subsets of spec+twins under twin permutations fixing Z, with orbit sizes."""
    tin = [t for t in twins if t in Z]; tout = [t for t in twins if t not in Z]; out = []
    for s in range(0, min(size, len(spec)) + 1):
        for sp in itertools.combinations(spec, s):
            for a in range(0, min(size - s, len(tin)) + 1):
                b = size - s - a
                if b <= len(tout): out.append((tuple(sp) + tuple(tin[:a]) + tuple(tout[:b]), comb(len(tin), a) * comb(len(tout), b)))
    assert sum(w for _, w in out) == comb(len(spec) + len(twins), size)
    return out

def edge(x, y): return var(min(x, y), max(x, y), 1)

def cube(x, cls, chosen): return [edge(x, y) if y in chosen else -edge(x, y) for y in cls]

def level1(a_sets, Z):
    c4, c5 = reps(SPEC2, TWIN2, Z, 4), reps(SPEC2, TWIN2, Z, 5); out = []
    for A in a_sets:
        for C, w in (c5 if len(A) == 4 else c4 + c5): out.append((A, C, w))
    return out

def level2(A, C, Z):
    sizes = (4, 5) if len(A) + len(C) == 10 else (5,)
    return [(D, w) for s in sizes for D, w in reps(SPEC3, TWIN3, Z, s)]

class Parent:
    def __init__(self, a, pc):
        self.head, self.body, pos = S.load(a.formula); allc = list(S.cases(pos)); case = allc[pc]
        self.a_sets = sorted({c[1] for c in allc}, key=lambda s: (-len(s), s))
        self.Z = set(case[1]) | set(case[2]) | set(case[3]); self.units = N.units17(case); self.case = case

    def formula(self, x, extra, path):
        cl, top = N.at_most([edge(x, z) for z in sorted(self.Z)], 13, int(self.head[2]))
        with open(path, "w") as f:
            f.write(f"p cnf {top} {int(self.head[3]) + len(self.units) + len(cl) + len(extra)}\n" + self.body
                    + "".join(f"{v} 0\n" for v in self.units) + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
                    + "".join(f"{l} 0\n" for l in extra))

def solve(a, P, x, extra, secs, proof=None):
    if proof is None: proof = not a.no_check
    d = tempfile.mkdtemp(dir=a.tmp); f = os.path.join(d, "q.cnf"); pr = os.path.join(d, "q.drat")
    P.formula(x, extra, f); t = time.time()
    pre = ["prlimit", f"--as={int(a.mem_gb * 2**30)}", "--"] if a.mem_gb else []
    r = subprocess.run(pre + [a.kissat, "-q", "--unsat", "--factor=false", f"--time={int(secs)}", f] + ([pr] if proof else []),
                       capture_output=True, text=True)
    res = {10: "SAT", 20: "UNSAT"}.get(r.returncode, "open"); st = round(time.time() - t, 2); ok = None; ct = 0
    if res == "UNSAT" and proof:
        t = time.time(); c = subprocess.run([a.drat_trim, f, pr, "-t", "7200"], capture_output=True, text=True); ok = "s VERIFIED" in c.stdout; ct = round(time.time() - t, 2)
    subprocess.run(["rm", "-rf", d]); return res, st, ok, ct

def run_x(a, P, pc, x):
    out = Path(a.out); log = out / f"{pc}_x{x}.jsonl"
    done = {}
    if log.exists():
        for l in log.read_text().split("\n"):
            if l.strip(): r = json.loads(l); done[r["key"]] = r
    L1 = level1(P.a_sets, P.Z); total = sum(w for *_, w in L1)
    retry_keys = set()
    if a.retry_open is not None:
        keys = [k for k, r in done.items() if "." in k and r["result"] == "open"]
        if a.retry_open: keys = keys[:a.retry_open]
        print(f"retrying {len(keys)} undecided level-2 cases with --t2 {a.t2} s", flush=True)
        for k in keys: del done[k]
        retry_keys = set(keys)
        print("  (no proofs are written during the retry; afterwards run `prove` for the cases that were refuted)", flush=True)
    print(f"parent {pc} x={x}: {len(L1)} level-1 cases standing for {total} assignments of classes 0 and 2", flush=True)
    t0 = time.time(); tally = collections.Counter()
    def do(job):
        key, A, C, D, w = job
        extra = cube(x, CLASS0, A) + cube(x, CLASS2, C) + (cube(x, CLASS3, D) if D is not None else [])
        res, st, ok, ct = solve(a, P, x, extra, a.t1 if D is None else a.t2, proof=False if key in retry_keys else None)
        return dict(key=key, A=A, C=C, D=D, weight=w, result=res, seconds=st, verified=ok, check_seconds=ct)
    jobs1 = [(f"{i}", A, C, None, w) for i, (A, C, w) in enumerate(L1) if f"{i}" not in done]
    if a.sample:
        import random; jobs1 = random.Random(a.sample).sample(jobs1, min(a.sample, len(jobs1)))
    with ThreadPoolExecutor(a.jobs) as ex, log.open("a") as stream:
        for n, r in enumerate(ex.map(do, jobs1), 1):
            stream.write(json.dumps(r) + "\n"); stream.flush(); done[r["key"]] = r; tally[r["result"]] += 1
            if n % 250 == 0 or n == len(jobs1): print(f"  level 1: {n}/{len(jobs1)} {dict(tally)} elapsed {int(time.time() - t0)}s", flush=True)
        jobs2 = []
        for i, (A, C, w) in enumerate(L1):
            r = done.get(f"{i}")
            if r and r["result"] == "open":
                for j, (D, w2) in enumerate(level2(A, C, P.Z)):
                    if f"{i}.{j}" not in done: jobs2.append((f"{i}.{j}", A, C, D, w * w2))
        if jobs2: print(f"  level 2: {len(jobs2)} cases (splitting {sum(1 for r in done.values() if r['result'] == 'open' and '.' not in r['key'])} undecided level-1 cases on class 3)", flush=True)
        tally = collections.Counter()
        for n, r in enumerate(ex.map(do, jobs2), 1):
            stream.write(json.dumps(r) + "\n"); stream.flush(); done[r["key"]] = r; tally[r["result"]] += 1
            if n % 250 == 0 or n == len(jobs2): print(f"  level 2: {n}/{len(jobs2)} {dict(tally)} elapsed {int(time.time() - t0)}s", flush=True)
    return status(P, pc, x, done, L1)

def status(P, pc, x, done, L1):
    ok = bad = unp = 0; opens = []; sat = []
    for i, (A, C, w) in enumerate(L1):
        r = done.get(f"{i}")
        if r is None: opens.append((f"{i}", "not run")); continue
        if r["result"] == "UNSAT": ok += r["verified"] is True; bad += r["verified"] is False; unp += r["verified"] is None; continue
        if r["result"] == "SAT": sat.append(r["key"]); continue
        for j, (D, w2) in enumerate(level2(A, C, P.Z)):
            q = done.get(f"{i}.{j}")
            if q is None: opens.append((f"{i}.{j}", "not run"))
            elif q["result"] == "UNSAT": ok += q["verified"] is True; bad += q["verified"] is False; unp += q["verified"] is None
            elif q["result"] == "SAT": sat.append(q["key"])
            else: opens.append((q["key"], dict(A=A, C=C, D=D)))
    closed = not opens and not sat and not bad and not unp
    return dict(parent=pc, x=x, refuted_cases=ok, refuted_without_proof=unp, proof_failures=bad, sat=sat, open=len(opens), closed=closed, open_list=opens[:10])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("run", "summary", "export", "prove"))
    ap.add_argument("--parent", type=int, required=True)
    ap.add_argument("--x", default="18,19,20")
    ap.add_argument("--case", default="")
    ap.add_argument("--formula", default=str(HERE / "row.cnf"))
    ap.add_argument("--out", default=str(HERE / "split_run"))
    ap.add_argument("--t1", type=int, default=20)
    ap.add_argument("--t2", type=int, default=300)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--mem-gb", type=float, default=0, help="memory cap per solver in GB (a solver that hits it counts as undecided)")
    ap.add_argument("--retry-open", type=int, nargs="?", const=0, default=None, help="re-run undecided level-2 cases (optionally only the first N) with --t2")
    ap.add_argument("--sample", type=int, default=0, help="test only: run a random sample of level-1 cases")
    ap.add_argument("--kissat", default=os.path.expanduser("~/k58-solver/nested-cc/bin/kissat"))
    ap.add_argument("--drat-trim", default=os.path.expanduser("~/k58-solver/nested-cc/tools/drat-trim"))
    a = ap.parse_args(); xs = [int(v) for v in a.x.split(",")]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); a.tmp = str(out / "tmp"); Path(a.tmp).mkdir(exist_ok=True)
    P = Parent(a, a.parent)
    if a.command == "export":
        L1 = level1(P.a_sets, P.Z); i, _, j = a.case.partition("."); A, C, _ = L1[int(i)]
        D = level2(A, C, P.Z)[int(j)][0] if j else None; x = xs[0]
        f = out / f"{a.parent}_x{x}_case{a.case}.cnf"
        P.formula(x, cube(x, CLASS0, A) + cube(x, CLASS2, C) + (cube(x, CLASS3, D) if D else []), f); print(f, dict(A=A, C=C, D=D)); return
    if a.command == "prove":
        for x in xs:
            log = out / f"{a.parent}_x{x}.jsonl"; done = {}
            for l in log.read_text().split("\n"):
                if l.strip(): r = json.loads(l); done[r["key"]] = r
            todo = [r for r in done.values() if r["result"] == "UNSAT" and r["verified"] is None]
            print(f"x={x}: {len(todo)} cases refuted without a proof; re-solving them with proofs, {a.jobs} at a time", flush=True)
            def pr(r):
                extra = cube(x, CLASS0, r["A"]) + cube(x, CLASS2, r["C"]) + (cube(x, CLASS3, r["D"]) if r["D"] else [])
                res, st, ok, ct = solve(a, P, x, extra, max(120, 3 * r["seconds"]), proof=True)
                r = dict(r); r.update(result=res if res != "open" else "UNSAT", verified=ok if res == "UNSAT" else None, proof_seconds=st, check_seconds=ct)
                return r
            with ThreadPoolExecutor(a.jobs) as ex, log.open("a") as stream:
                for n, r in enumerate(ex.map(pr, todo), 1):
                    stream.write(json.dumps(r) + "\n"); stream.flush()
                    print(f"  {n}/{len(todo)} case {r['key']}: verified={r['verified']}", flush=True)
        a.command = "summary"
    if a.command == "run":
        for p, n in ((a.kissat, "kissat"), (a.drat_trim, "drat-trim")):
            if not os.access(p, os.X_OK) and not (n == "drat-trim" and a.no_check): sys.exit(f"{n} not found at {p}")
        res = [run_x(a, P, a.parent, x) for x in xs]
    else:
        res = []
        for x in xs:
            log = out / f"{a.parent}_x{x}.jsonl"; done = {}
            if log.exists():
                for l in log.read_text().split("\n"):
                    if l.strip(): r = json.loads(l); done[r["key"]] = r
            res.append(status(P, a.parent, x, done, level1(P.a_sets, P.Z)))
            opens = [dict(key=k, A=r["A"], C=r["C"], D=r["D"], seconds=r["seconds"],
                          shared_with_17=len(({0} | set(r["A"]) | set(r["C"]) | set(r["D"] or ())) & (P.Z | {0})),
                          shared_with_16=len(({0} | set(r["A"]) | set(r["C"]) | set(r["D"] or ())) & {0, 1, 3, 6, 7, 12, 30, 31, 32, 33, 34, 44, 45, 46, 47, 48}))
                     for k, r in done.items() if "." in k and r["result"] == "open"]
            if opens:
                f = out / f"{a.parent}_x{x}.open.json"; f.write_text(json.dumps(opens, indent=0))
                hist = collections.Counter((o["shared_with_17"], o["shared_with_16"]) for o in opens)
                print(f"x={x}: {len(opens)} undecided level-2 cases written to {f.name}; by (shared with 17, shared with 16): {dict(sorted(hist.items()))}")
    for r in res: print(json.dumps({k: v for k, v in r.items() if k != "open_list"}), *(["   open:", r["open_list"]] if r["open"] else []))
    good = sorted(r["x"] for r in res if r["closed"] and r["x"] in (18, 19, 20))
    if len(good) == 3:
        print(f"parent {a.parent}: CLOSED (x = 18, 19, 20 all refuted with verified proofs; Theorem C)")
    elif len(good) == 2:
        print(f"parent {a.parent}: CLOSED by Lemma D (x = {good[0]} and {good[1]} refuted with verified proofs)")
    elif good:
        print(f"parent {a.parent}: x = {good[0]} complete. F_18, F_19, F_20 are the same formula up to swapping the "
              f"class-1 twins 18, 19, 20 (all three guards are true, 17 is fixed), so this closes the parent "
              f"if that symmetry argument is accepted; otherwise run a second x.")
    else:
        print(f"parent {a.parent}: not closed yet")

if __name__ == "__main__":
    main()
