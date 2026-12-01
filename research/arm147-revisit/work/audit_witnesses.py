"""Definition-only check of the 12 recorded (14,k)+XT SAT witnesses."""
import itertools, json, os, collections
ROOT = ".ultramath/smwrmwgf7/m4/wit"
ART = "artifacts/"

def load_template(path):
    t = open(path).read().split(); n, ncol = int(t[0]), int(t[1])
    vals = list(map(int, t[2:2+n*n]))
    return [[vals[i*n+j] for j in range(n)] for i in range(n)]

def check(path):
    d = json.load(open(path))
    T = load_template(ART + d["template"])
    sizes = d["sizes"]; words = d["words"]
    pairs = {(x,y): f for x,y,f in d["paircols"]}
    assert len(words) == sum(sizes) and all(len(w) == 15 for w in words)
    offs = []; acc = 0
    for s in sizes: offs.append((acc, acc+s)); acc += s
    def arm(x):
        return next(i for i,(lo,hi) in enumerate(offs) if lo <= x < hi)
    bad = []
    for x,w in enumerate(words):
        if w.count(0) != 5: bad.append(("zero-count",x))
        for f in (1,2,3):
            ind = [a for a in range(15) if w[a] == f]
            for a,b in itertools.combinations(ind,2):
                if T[a][b] == f-1: bad.append(("part-independence",x,f,a,b))
    for i,(lo,hi) in enumerate(offs):
        profile = sorted(sum(words[x][a] == 0 for x in range(lo,hi)) for a in range(15))
        if any(v > 5 for v in profile): bad.append(("coverage-upper",i,profile))
        if hi-lo >= 14 and profile != [4]*5+[5]*10:
            bad.append(("full-arm-profile",i,profile))
    N = len(words)
    for x,y in itertools.combinations(range(N),2):
        p = (x,y); f = pairs.get(p)
        allowed = set(range(4))
        if arm(x) == arm(y): allowed.discard(arm(x)+1)
        if f not in allowed: bad.append(("pair-not-allowed",p,f))
        if any(words[x][a] == f and words[y][a] == f for a in range(15)):
            bad.append(("parts-not-disjoint",p,f))
    assert len(pairs) == N*(N-1)//2 == len(set(pairs))
    for x,y,z in itertools.combinations(range(N),3):
        f = pairs[x,y]
        if pairs[x,z] == f and pairs[y,z] == f:
            bad.append(("monochromatic-triangle",x,y,z,f))
    # Slot caps E5 and column caps E6 independently from the selection.
    for i,(lo,hi) in enumerate(offs):
        g = i+1
        for x in range(lo,hi):
            for f in range(4):
                if f == g: continue
                c = sum(pairs[min(x,y),max(x,y)] == f for y in range(lo,hi) if y != x)
                if c > 5: bad.append(("E5",i,x,f,c))
        for a in range(15):
            for f in range(4):
                if f == g: continue
                c = sum(words[x][a] == f for x in range(lo,hi))
                if c > 5: bad.append(("E6",i,a,f,c))
    return bad

allbad = {}
for path in sorted(os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.endswith(".json")):
    bad = check(path)
    allbad[os.path.basename(path)] = bad
    print(os.path.basename(path), "PASS" if not bad else f"FAIL {len(bad)} {bad[:3]}")
print("checked", len(allbad), "witnesses; total failures", sum(map(len, allbad.values())))
assert len(allbad) == 12 and not any(allbad.values())
