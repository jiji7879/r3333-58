import concurrent.futures, gzip, hashlib, itertools, json, os, shutil, subprocess, sys, time
M1 = ".ultramath/smx51xxba/m1"
sys.path.insert(0, M1 + "/tools")
import enc
OUT = "research/arm147-revisit/work/u7check"
os.makedirs(OUT, exist_ok=True)
DRAT = ".scratch/satcheck/bin/drat-trim"
B = json.load(open(M1 + "/wit/Uminus_14_6.json"))["words"][:14]
EXPECTED = {
 14: ("cnf/pinB_sort_U_14_7_from_U6.cnf", "a27238e35ddaf7f52350cc694482f6ca86408726b405af554f93eebc8ffadedd", "out/pinB_sort_U7.drat"),
 12: ("cnf/pin12_sort_ladder1.cnf", "ffb5c95fb03e99cff43a3b3bb75a9a654c3e746d0833e51a793a60b632470132", "out/pin12_ladder1.drat"),
 11: ("cnf/pin11_sort_ladder1.cnf", "3bce442d72dc9b66eba288ab5d205fac44f59aa5f14ff4c948f639abca784d54", "out/pin11_ladder1.drat"),
 10: ("cnf/pin10_sort_ladder1.cnf", "6688d896521993bf14e109c54a590772cdf22901ee731ec114c8464046a6f97a", "out/pin10_ladder1.drat"),
  9: ("cnf/pin9_sort_ladder2.cnf", "6c2b6e47f083bf4d89e82ebc150a13dfb60d88b75848462b49f4fae7726509a4", "out/pin9_ladder2.drat.gz"),
  8: ("cnf/pin8_sort_ladder2.cnf", "fce2082365ded7636d1ecc16ee85c2fed283bfc19681f0a74a14ce48b40a281d", "out/pin8_ladder2.drat.gz"),
  7: ("cnf/pin7_sort_ladder3.cnf", "3929f07f323a64418b57dbb55166121dbeb6e0ae2a05ea48a70ffd111ee6b326", "out/pin7_ladder3.drat.gz")}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def one(item):
    npin, (crel, expected, prel) = item
    blocks = ([(npin, 14)] if npin < 14 else []) + [(14, 21)]
    base = f"{OUT}/pin{npin}"; cnf = base + ".cnf"; proof = base + ".drat"
    C, N, pool = enc.build("k15_template_Uminus_aut10_m4.col", [14, 7], xt=True,
                           extra=False, fix=B[:npin], sort_blocks=blocks, out=cnf)
    ch = sha(cnf)
    out = {"npin": npin, "sha_matches": ch == expected, "cnf_sha256": ch,
           "member_cnf_identical": ch == sha(M1 + "/" + crel)}
    src = M1 + "/" + prel
    if src.endswith(".gz"):
        with gzip.open(src, "rb") as fi, open(proof, "wb") as fo: shutil.copyfileobj(fi, fo)
    else:
        proof = src
    t = time.time()
    p = subprocess.run([DRAT, cnf, proof], capture_output=True, text=True)
    text = p.stdout + p.stderr
    open(base + ".trim.log", "w").write(text)
    out.update(drat_seconds=round(time.time()-t, 1), verified="s VERIFIED" in text,
               notes=[l.strip() for l in text.splitlines() if any(x in l for x in ("VERIFIED", "clauses in core", "RAT lemmas"))])
    json.dump(out, open(base + ".json", "w"), indent=1)
    if os.path.exists(cnf): os.remove(cnf)
    if proof.startswith(OUT) and os.path.exists(proof): os.remove(proof)
    print(json.dumps(out), flush=True)
    return out

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    results = list(ex.map(one, EXPECTED.items()))
print("DONE", len(results), all(r["verified"] and r["sha_matches"] and r["member_cnf_identical"] for r in results), flush=True)
