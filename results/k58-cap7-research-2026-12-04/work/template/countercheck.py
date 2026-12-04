#!/usr/bin/env python3
"""Independent countercheck of the kit's monochrome-4-cycle trade invariant."""
import itertools
N=16
RULE=(0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE={21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}
def build(kind):
    M=[[0]*N for _ in range(N)]
    for i,j in itertools.combinations(range(N),2):
        c=RULE[i^j]
        if kind=='T' and 16*i+j in TRADE and c in (1,2):c=3-c
        M[i][j]=M[j][i]=c
    return M

def trade_count(M):
    n=len(M);count=[]
    for S in itertools.combinations(range(n),4):
        a,b,c,d=S
        for x,y,z,w in ((a,b,c,d),(a,b,d,c),(a,c,b,d)):
            cyc=[tuple(sorted(e)) for e in ((x,y),(y,z),(z,w),(w,x))]
            if len({M[i][j] for i,j in cyc})!=1:continue
            diagonal=[e for e in itertools.combinations(S,2) if e not in cyc]
            assert len(diagonal)==2
            if M[diagonal[0][0]][diagonal[0][1]] != M[diagonal[1][0]][diagonal[1][1]]:
                count.append((S,cyc,tuple(diagonal)))
                break  # count once per four-vertex set, never per orientation
    return count

for kind in ('U','T'):
    full=build(kind)
    reduced=[r[:15] for r in full[:15]]
    assert len(trade_count(full))==(0 if kind=='U' else 48)
    assert len(trade_count(reduced))==(0 if kind=='U' else 36)
    print(kind+'16 trades=',len(trade_count(full)),kind+'15 trades=',len(trade_count(reduced)))
print('Corrected enumeration: diagonal edges are the complement of each actual cycle.')
print('Using (M[a][c],M[b][d]) for all three cycle orders is invalid for the other two.')
# A genuine common-neighbourhood clique of one colour in a good 3-colouring is a
# monochromatic triangle exactly at size three, hence has at most two vertices.
print('Common-neighbourhood monochromatic clique bound: <=2, not 6.')
