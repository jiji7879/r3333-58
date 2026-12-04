/* Census of all triangle-free 15-regular circulant graphs on Z_58:
   for each, record q_max = max over d not in S of cnt(d)  (max codegree; adjacent pairs have 0)
   and exact alpha.  Outputs the (q_max, alpha) table.
*/
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define N 58
static const uint64_t M58 = ((uint64_t)1 << N) - 1;
static inline int pc(uint64_t x) { return __builtin_popcountll(x); }
static inline uint64_t rot(uint64_t m, int d) {
    if (d == 0) return m;
    return ((m << d) | (m >> (N - d))) & M58;
}
static uint64_t adj[N];
static int best;
/* greedy clique cover of G[P]: an upper bound on alpha(G[P]) */
static int greedy_colour_bound(uint64_t P) {
    int cnt = 0; uint64_t U = P;
    while (U) {
        cnt++;
        int v = __builtin_ctzll(U);
        U &= ~((uint64_t)1 << v);
        uint64_t cand = adj[v] & U;
        while (cand) {
            int w = __builtin_ctzll(cand);
            U &= ~((uint64_t)1 << w);
            cand &= adj[w];
        }
    }
    return cnt;
}
static void expand(uint64_t P, int cur) {
    if (!P) { if (cur > best) best = cur; return; }
    if (cur + pc(P) <= best) return;
    if (cur + greedy_colour_bound(P) <= best) return;
    int bv = -1, bd = -1; uint64_t U = P;
    while (U) { int v = __builtin_ctzll(U); U &= U - 1; int d = pc(adj[v] & P);
                if (d > bd) { bd = d; bv = v; } }
    expand(P & ~adj[bv] & ~((uint64_t)1 << bv), cur + 1);
    expand(P & ~((uint64_t)1 << bv), cur);
}
static int alpha_of(uint64_t S) {
    /* circulant: i ~ i+d for d in S.  neighbours of i = rot(S,i) */
    for (int i = 0; i < N; i++) adj[i] = rot(S, i);
    best = 0; expand(M58, 0); return best;
}
int main(void) {
    int pair[28]; for (int i = 0; i < 28; i++) pair[i] = i + 1;
    long long qhist[64][64]; memset(qhist, 0, sizeof qhist);
    long long tf = 0;
    int idx[7];
    for (idx[0]=0; idx[0]<28; idx[0]++) for (idx[1]=idx[0]+1; idx[1]<28; idx[1]++)
    for (idx[2]=idx[1]+1; idx[2]<28; idx[2]++) for (idx[3]=idx[2]+1; idx[3]<28; idx[3]++)
    for (idx[4]=idx[3]+1; idx[4]<28; idx[4]++) for (idx[5]=idx[4]+1; idx[5]<28; idx[5]++)
    for (idx[6]=idx[5]+1; idx[6]<28; idx[6]++) {
        uint64_t mask = (uint64_t)1 << 29;
        for (int k = 0; k < 7; k++) { int s = pair[idx[k]];
            mask |= ((uint64_t)1 << s) | ((uint64_t)1 << (N - s)); }
        int ok = 1;
        for (int d = 1; d < N && ok; d++) if (mask >> d & 1) if (pc(mask & rot(mask, d))) ok = 0;
        if (!ok) continue;
        tf++;
        int qmax = 0;
        for (int d = 1; d < N; d++) if (!(mask >> d & 1)) { int c = pc(mask & rot(mask, d)); if (c > qmax) qmax = c; }
        int bip = 1;
        for (int d = 2; d < N; d += 2) if (mask >> d & 1) bip = 0;
        int a = bip ? 29 : alpha_of(mask);
        qhist[qmax][a]++;
        if (qmax <= 9 && a <= 20 && !bip)
            printf("qmax=%d alpha=%d  S=29+-(%d,%d,%d,%d,%d,%d,%d)\n", qmax, a,
                   pair[idx[0]],pair[idx[1]],pair[idx[2]],pair[idx[3]],pair[idx[4]],pair[idx[5]],pair[idx[6]]);
    }
    printf("\ntriangle-free 15-regular circulants on Z_58: %lld\n", tf);
    printf("qmax \\ alpha");
    for (int a = 0; a < 64; a++) { int any = 0; for (int q = 0; q < 64; q++) if (qhist[q][a]) any = 1; if (any) printf("%6d", a); }
    printf("\n");
    for (int q = 0; q < 64; q++) {
        int any = 0; for (int a = 0; a < 64; a++) if (qhist[q][a]) any = 1;
        if (!any) continue;
        printf("%12d", q);
        for (int a = 0; a < 64; a++) {
            int any2 = 0; for (int qq = 0; qq < 64; qq++) if (qhist[qq][a]) any2 = 1;
            if (any2) printf("%6lld", qhist[q][a]);
        }
        printf("\n");
    }
    return 0;
}
