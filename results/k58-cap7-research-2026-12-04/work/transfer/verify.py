"""Exact integer verification of the exterior-transfer inequality and its consequences."""
from collections import Counter

def B_dp(m, s):
    INF = 10**9
    prev = [0] + [INF]*s
    for j in range(1, m+1):
        cur = [INF]*(s+1)
        for t in range(s+1):
            best = INF
            for a in range(t+1):
                v = prev[t-a] + a*(a-1)//2
                if v < best: best = v
            cur[t] = best
        prev = cur
    return prev[s]

def B_bal(m, s):
    q, r = divmod(s, m)
    return (m-r)*(q*(q-1)//2) + r*((q+1)*q//2)

print("B_dp vs closed form:")
for (m,s) in [(31,65),(32,78),(33,91),(34,104),(35,117),(25,36),(24,48),(26,24),(23,60),(22,72)]:
    a,b = B_dp(m,s), B_bal(m,s)
    print(f"  B({m},{s}) dp={a} closed={b} {'OK' if a==b else 'MISMATCH'}")
    assert a==b

print("\nTRANSFER INEQUALITY: nonadjacent pair of codegree t, cap Q  =>  B(26+t,13t) <= (Q-2)C(t,2)")
for t in range(1,10):
    m, s = 26+t, 13*t
    b = B_dp(m,s)
    row=[]
    for Q in (5,6,7,8):
        rhs = (Q-2)*t*(t-1)//2
        row.append(f"Q={Q}:{b}<={rhs}{'' if b<=rhs else ' IMPOSSIBLE'}")
    print(f" t={t} |P|={m} 13t={s} B={b}   " + "  ".join(row))

print("\nQ=6 tight case uniqueness: b_i=a_i-2, sum a=78 over 32 slots, sum a^2 = 2*60+78 = 198")
print("  => sum b = 14, sum b^2 = 14, b >= -2.  Since b(b-1)>=0 for b in {-2,-1,0,1} and 2 for b>=2,")
print("     sum b(b-1) = sum b^2 - sum b = 0 forces b in {0,1}: 14 ones, 18 zeros.")
print("  => multiset is 3^14 2^18, uniquely.  (sum a = 42+36 = 78, sum C(a,2) = 14*3 = 42)")
print("  check:", 14*3, "should equal sum C(a,2) = 60:", 60)

print("\nTriple bound table: independent triple, h common neighbours, cap Q.")
print("  necessary: B(|U|,12h) <= (Q-3)C(h,2) with |U| <= 10+3Q-h")
for Q in (5,6,7):
    ok=[]
    for h in range(1,9):
        m = 10+3*Q-h
        b = B_dp(m, 12*h)
        rhs = (Q-3)*h*(h-1)//2
        if b<=rhs: ok.append(h)
    print(f"  Q={Q}: admissible h = {ok}  => h <= {max(ok)}")

print("\n--- uniqueness of extremal multisets (exact, via the b=a-2 argument) ---")
def unique_check(n_slots, total, pairsum, expect):
    # a_i >= 0, sum a = total, sum C(a,2) = pairsum  =>  sum a^2 = 2*pairsum+total
    A2 = 2*pairsum + total
    # b = a-2
    sb  = total - 2*n_slots
    sb2 = A2 - 4*total + 4*n_slots
    ok = (sb2 - sb) == 0 and sb >= 0
    print(f"  slots={n_slots} sum={total} sumC={pairsum}: sum b={sb}, sum b^2={sb2}, "
          f"sum b(b-1)={sb2-sb} -> multiset = 3^{sb} 2^{n_slots-sb}  ({'unique' if ok else 'NOT the unique shape'})")
    # sanity: recompute
    ms = [3]*sb + [2]*(n_slots-sb)
    assert sum(ms)==total and sum(a*(a-1)//2 for a in ms)==pairsum, "reconstruction fails"
    print(f"    reconstruction check: sum={sum(ms)} sumC={sum(a*(a-1)//2 for a in ms)} ok, expected {expect}")
unique_check(32, 78, 60, "3^14 2^18")   # Q=6 tight case
unique_check(33, 91, 83, "3^25 2^8")    # seven-pair convexity minimum

print("\n--- the cap-7 design relaxation of section 5 is satisfiable ---")
# 7 marks; 25 triples + 8 pairs of a 7-set, pair multiplicity <= 5, triple multiplicity <= 2
from itertools import combinations
H = range(7)
alltrip = list(combinations(H,3)); allpair = list(combinations(H,2))
chosen = alltrip[:25]          # 25 of the 35 triples, each used once
pm = {p:0 for p in allpair}
for T in chosen:
    for p in combinations(T,2): pm[p]+=1
print("  pair multiplicities of 25 chosen triples: max =", max(pm.values()))
pairs8 = [p for p in allpair if pm[p]<=4][:8]
for p in pairs8: pm[p]+=1
print("  after adding 8 pairs (where multiplicity <=4): max pair multiplicity =", max(pm.values()))
print("  total size =", 25*3+8*2, " pair-sum =", sum(pm.values()), " triple multiplicity = 1 each")
