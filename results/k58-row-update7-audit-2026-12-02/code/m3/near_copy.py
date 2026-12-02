#!/usr/bin/env python3
"""Close open first-level cases of K58 row 00457a253b04 with the near-copy theorem.

Put this file next to sender_cases.py and capped.cnf (the k58-sender-cases folder).

A parent is an open first-level case: vertex 17 with its colour-1 neighbourhood Z fixed.
For x = 18, 19, 20 (the other three high-degree vertices of the case) this builds

    parent  +  "x has at most 14 of its colour-1 neighbours in Z (counting the root)"

and asks Kissat to refute it with a DRAT proof, which drat-trim then checks.  If two of
them are refuted and checked, two of 18, 19, 20 share at least 15 points with 17, which Lemma D
excludes (LEMMA_D.md: |Z_x ∪ Z_y ∪ Z_z| >= 19 for any three vertices of class 1); if all three
are, Theorem C (THEOREM.md, Lean-checked) excludes it.  The tool stops a parent as soon as two
proofs verify or two can no longer verify; --all-three runs the third anyway.

  python3 near_copy.py run [--limit 40] [--shuffle 1] [--seconds 300] [--jobs 8]
                           [--which all|hard|scattered] [--parent-cases 1092,1166] [--keep-proofs]
  python3 near_copy.py summary

Parents come from sender_run/results.jsonl (result "open").  Resumable: near_run/results.jsonl.
"""
import argparse, collections, json, os, random, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sender_cases as S
var, A, C, D = S.var, S.A, S.C, S.D
MARKED = [1, 3, 6, 7, 12]; W = set([0] + MARKED + list(range(30, 35)) + list(range(44, 49)))

def at_most(xs, k, top):
    """Sinz sequential counter: at most k of xs true.  Returns clauses, new top variable."""
    n = len(xs)
    if k >= n: return [], top
    s = [[top + i * k + j + 1 for j in range(k)] for i in range(n - 1)]; top += (n - 1) * k
    cl = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, n - 1):
        cl += [[-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]]
        for j in range(1, k): cl += [[-xs[i], -s[i - 1][j - 1], s[i][j]], [-s[i - 1][j], s[i][j]]]
        cl.append([-xs[i], -s[i - 1][k - 1]])
    cl.append([-xs[n - 1], -s[n - 2][k - 1]])
    return cl, top

def units17(case):
    out = list(S.GUARD.values())
    for cls, part in ((A, case[1]), (C, case[2]), (D, case[3])):
        out += [var(17, y, 1) if y in part else -var(17, y, 1) for y in cls]
    return out

def one(job):
    pc, case, head, body, a = job
    Z = list(case[1]) + list(case[2]) + list(case[3]); rec = dict(parent=pc, shape=case[0], overlap_17_marked=len((set(Z) | {0}) & W), steps=[])
    u = units17(case); t0 = time.time()
    for x in (18, 19, 20):
        cl, top = at_most([var(x, z, 1) for z in Z], a.threshold - 1, int(head[2]))
        d = tempfile.mkdtemp(dir=a.tmp or None); f = os.path.join(d, "q.cnf"); pr = os.path.join(d, "q.drat")
        with open(f, "w") as out:
            out.write(f"p cnf {top} {int(head[3]) + len(u) + len(cl)}\n" + body + "".join(f"{v} 0\n" for v in u) + "".join(" ".join(map(str, c)) + " 0\n" for c in cl))
        t = time.time()
        r = subprocess.run([a.kissat, "-q", "--unsat", "--factor=false", f"--time={int(a.seconds)}", f, pr], capture_output=True, text=True)
        step = dict(x=x, result={10: "SAT", 20: "UNSAT"}.get(r.returncode, "open"), seconds=round(time.time() - t, 1), verified=False)
        if r.returncode == 20:
            t = time.time(); c = subprocess.run([a.drat_trim, f, pr, "-t", str(a.check_seconds)], capture_output=True, text=True)
            step.update(verified="s VERIFIED" in c.stdout, check_seconds=round(time.time() - t, 1), proof_mb=round(os.path.getsize(pr) / 1e6, 1))
        if a.keep_proofs and step["verified"]:
            keep = Path(a.out) / "proofs"; keep.mkdir(parents=True, exist_ok=True)
            os.replace(f, keep / f"{pc}_x{x}.cnf"); os.replace(pr, keep / f"{pc}_x{x}.drat")
        subprocess.run(["rm", "-rf", d]); rec["steps"].append(step)
        nv = sum(1 for s in rec["steps"] if s["verified"]); left = 3 - len(rec["steps"])
        if nv + left < 2 or (nv >= 2 and not a.all_three): break
    nv = sum(1 for s in rec["steps"] if s["verified"])
    rec["closed"] = nv >= 2; rec["closed_by"] = "Theorem C (3 of 3)" if nv == 3 else "Lemma D (2 of 3)" if nv == 2 else None
    rec["seconds"] = round(time.time() - t0, 1)
    return rec

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("run", "summary", "selftest"))
    ap.add_argument("--formula", default=str(HERE / "capped.cnf"))
    ap.add_argument("--first", default=str(HERE / "sender_run" / "results.jsonl"))
    ap.add_argument("--out", default=str(HERE / "near_run"))
    ap.add_argument("--which", choices=("all", "hard", "scattered"), default="all")
    ap.add_argument("--parent-cases", default="")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--shuffle", type=int, default=1)
    ap.add_argument("--threshold", type=int, default=14)
    ap.add_argument("--seconds", type=int, default=300)
    ap.add_argument("--check-seconds", type=int, default=3600)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--tmp", default="")
    ap.add_argument("--keep-proofs", action="store_true")
    ap.add_argument("--all-three", action="store_true", help="also run the third x after two are verified (to close by Theorem C alone)")
    ap.add_argument("--kissat", default=os.path.expanduser("~/k58-solver/nested-cc/bin/kissat"))
    ap.add_argument("--drat-trim", default=os.path.expanduser("~/k58-solver/nested-cc/tools/drat-trim"))
    a = ap.parse_args()
    if a.command == "selftest":
        from itertools import product
        for n, k in ((6, 3), (7, 1), (5, 4), (8, 5)):
            cl, top = at_most(list(range(1, n + 1)), k, n)
            for bits in product((0, 1), repeat=n):
                val = {i + 1: bool(b) for i, b in enumerate(bits)}; aux = list(range(n + 1, top + 1)); ok = False
                for m in range(1 << len(aux)) if len(aux) <= 16 else []:
                    v = dict(val); v.update({x: bool(m >> i & 1) for i, x in enumerate(aux)})
                    if all(any(v[abs(l)] == (l > 0) for l in c) for c in cl): ok = True; break
                if len(aux) <= 16: assert ok == (sum(bits) <= k), (n, k, bits)
        print("counter encoding: ok"); return
    out = Path(a.out); log = out / "results.jsonl"
    if a.command == "summary":
        rows = [json.loads(l) for l in log.read_text().split("\n") if l.strip()]
        t = collections.Counter((r["overlap_17_marked"], r["closed"]) for r in rows)
        print(f"{len(rows)} parents tried; closed {sum(r['closed'] for r in rows)}, undecided {sum(not r['closed'] for r in rows)}")
        cb = collections.Counter(r.get("closed_by") or ("Theorem C (3 of 3)" if r["closed"] else None) for r in rows if r["closed"])
        if cb: print("closed by:", dict(cb))
        print("overlap(17, marked) : closed / undecided")
        for o in sorted({k[0] for k in t}): print(f"  {o:>2} : {t[(o, True)]} / {t[(o, False)]}")
        cl = sorted(r["seconds"] for r in rows if r["closed"])
        if cl: print(f"closed parents: median {cl[len(cl)//2]} s, max {cl[-1]} s (solve + check, three proofs)")
        bad = [r["parent"] for r in rows if any(s["result"] == "SAT" for s in r["steps"])]
        nv = [r["parent"] for r in rows if any(s["result"] == "UNSAT" and not s["verified"] for s in r["steps"])]
        if bad: print("SAT answers (keep and report these!):", bad)
        if nv: print("refuted but proof not verified:", nv)
        return
    for p, n in ((a.kissat, "kissat"), (a.drat_trim, "drat-trim")):
        if not os.access(p, os.X_OK): sys.exit(f"{n} not found at {p}")
    head, body, pos = S.load(a.formula); allc = list(S.cases(pos))
    if a.parent_cases: todo = [int(x) for x in a.parent_cases.split(",")]
    else:
        first = [json.loads(l) for l in Path(a.first).read_text().split("\n") if l.strip()]
        hard = lambda r: set(r["A"]) <= set(MARKED)
        todo = sorted(int(r["case"].split(":")[1]) for r in first if r["result"] == "open" and (a.which == "all" or hard(r) == (a.which == "hard")))
        random.Random(a.shuffle).shuffle(todo)
    out.mkdir(parents=True, exist_ok=True)
    done = {json.loads(l)["parent"] for l in log.read_text().split("\n") if l.strip()} if log.exists() else set()
    todo = [p for p in todo if p not in done]
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} parents to run ({len(done)} already done)", flush=True)
    t0 = time.time(); n_closed = 0
    with ThreadPoolExecutor(a.jobs) as ex, log.open("a") as stream:
        for n, r in enumerate(ex.map(one, [(p, allc[p], head, body, a) for p in todo]), 1):
            stream.write(json.dumps(r) + "\n"); stream.flush(); n_closed += r["closed"]
            print(f"{n}/{len(todo)} parent {r['parent']} overlap {r['overlap_17_marked']}: {'CLOSED' if r['closed'] else 'undecided'} "
                  f"{[(s['x'], s['result'], s['seconds']) for s in r['steps']]} | closed so far {n_closed}, elapsed {int(time.time() - t0)}s", flush=True)

if __name__ == "__main__":
    main()
