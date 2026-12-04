/* Cayley graphs of D_29 = <r,s | r^29=s^2=1, srs=r^{-1}>, degree 15, S=S^{-1}.
   S = {s r^i : i in I}  (involutions, |I| = k odd)  union  {r^m, r^-m : m in M} (|M| = (15-k)/2).
   Triangle-free <=> no s,t in S with st in S, which splits into
     (T1) no difference of two distinct elements of I lies in +-M
     (T2) I + m and I - m are disjoint from I for every m in M
     (T3) M + m and M - m meet M only at 0, and 2m not in +-M  (m in M)
   Cap-7 <=> every two distinct vertices have <= 7 common neighbours.
   For k = 15 (S all involutions) the graph is bipartite with parts <r>, D\<r>,
   and the codegree of a pair inside <r> is |I cap (I+k)|, so averaging over the 28
   nonzero k already forces some codegree 210/28 = 7.5 > 7: all bipartite cases die by hand.
*/
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define N 58
static const uint64_t M58 = ((uint64_t)1 << N) - 1;
static inline int pc(uint64_t x){ return __builtin_popcountll(x); }
static int mul(int a, int b){
    int i = a % 29, e = a / 29, j = b % 29, f = b / 29;
    if (!e && !f) return (i + j) % 29;
    if (!e &&  f) return 29 + ((j - i) % 29 + 29) % 29;
    if ( e && !f) return 29 + (i + j) % 29;
    return ((j - i) % 29 + 29) % 29;
}
static uint64_t neig[N];
static int best;
static int clique_cover(uint64_t P){
    int cnt = 0; uint64_t U = P;
    while (U){ cnt++; int v = __builtin_ctzll(U); U &= ~((uint64_t)1<<v);
        uint64_t c = neig[v] & U;
        while (c){ int w = __builtin_ctzll(c); U &= ~((uint64_t)1<<w); c &= neig[w]; } }
    return cnt;
}
static void expand(uint64_t P, int cur){
    if (!P){ if (cur > best) best = cur; return; }
    if (cur + pc(P) <= best) return;
    if (cur + clique_cover(P) <= best) return;
    int bv = -1, bd = -1; uint64_t U = P;
    while (U){ int v = __builtin_ctzll(U); U &= U-1; int d = pc(neig[v] & P); if (d > bd){ bd = d; bv = v; } }
    expand(P & ~neig[bv] & ~((uint64_t)1<<bv), cur+1);
    expand(P & ~((uint64_t)1<<bv), cur);
}
static int alpha_of(uint64_t S){
    for (int v = 0; v < N; v++){ uint64_t nb = 0, W = S;
        while (W){ int d = __builtin_ctzll(W); W &= W-1; nb |= (uint64_t)1<<mul(v,d); }
        neig[v] = nb; }
    best = 0; expand(M58, 0); return best;
}
/* returns qmax if <=7 else -1 ; also requires triangle-freeness already known */
static int qmax7(uint64_t S){
    uint64_t nb[N];
    for (int v = 0; v < N; v++){ uint64_t b = 0, W = S;
        while (W){ int d = __builtin_ctzll(W); W &= W-1; b |= (uint64_t)1<<mul(v,d); } nb[v] = b; }
    int qm = 0;
    for (int x = 0; x < N; x++) for (int y = x+1; y < N; y++){
        if (nb[x] >> y & 1) continue;
        int c = pc(nb[x] & nb[y]);
        if (c > qm){ qm = c; if (qm > 7) return -1; }
    }
    return qm;
}

static long long cand = 0, tri = 0, cap = 0;
static int Iarr[15], Marr[7], K, NB;
static int best_alpha;

static void tryM(uint64_t iset){
    /* T3 checks on M */
    for (int t = 0; t < NB; t++) for (int u = 0; u < NB; u++){
        int s1 = (Marr[t] + Marr[u]) % 29;
        if (s1){ int e = s1 < 15 ? s1 : 29 - s1;
            for (int w = 0; w < NB; w++) if (Marr[w] == e) return; }
        int s2 = ((Marr[t] - Marr[u]) % 29 + 29) % 29;
        if (s2){ int e = s2 < 15 ? s2 : 29 - s2;
            for (int w = 0; w < NB; w++) if (Marr[w] == e) return; }
    }
    uint64_t S = 0;
    for (int t = 0; t < K; t++) S |= (uint64_t)1 << (29 + Iarr[t]);
    for (int t = 0; t < NB; t++){ S |= (uint64_t)1 << Marr[t]; S |= (uint64_t)1 << (29 - Marr[t]); }
    tri++; cand++;
    int q = qmax7(S);
    if (q < 0) return;
    cap++;
    int a = alpha_of(S);
    printf("CAP7: k=%d |M|=%d qmax=%d alpha=%d S=", K, NB, q, a);
    for (int d = 0; d < N; d++) if (S >> d & 1) printf("%d ", d);
    printf("\n"); fflush(stdout);
    if (a < best_alpha) best_alpha = a;
}
static void chooseM(int start, int depth, uint64_t iset, int badmask){
    if (depth == NB){ tryM(iset); return; }
    for (int m = start; m < 15; m++){
        if (badmask >> m & 1) continue;
        Marr[depth] = m;
        chooseM(m+1, depth+1, iset, badmask);
    }
}
static void chooseI(int start, int depth){
    if (depth == K){
        uint64_t iset = 0;
        for (int t = 0; t < K; t++) iset |= (uint64_t)1 << Iarr[t];
        /* badmask over m = 1..14: T2 and T1 */
        int badmask = 0;
        for (int m = 1; m <= 14; m++){
            int bad = 0;
            for (int s = 0; s < 29; s++) if (iset >> s & 1){
                if ((iset >> ((s+m)%29) & 1) || (iset >> (((s-m)%29+29)%29) & 1)) bad = 1;
            }
            for (int t = 0; t < K && !bad; t++) for (int u = t+1; u < K && !bad; u++){
                int d = ((Iarr[u]-Iarr[t]) % 29 + 29) % 29;
                if (!d) continue;
                int e = d < 15 ? d : 29 - d;
                if (e == m) bad = 1;
            }
            if (bad) badmask |= 1 << m;
        }
        /* also m with 2m in +-M handled inside tryM */
        chooseM(1, 0, iset, badmask);
        return;
    }
    for (int i = start; i < 29; i++){ Iarr[depth] = i; chooseI(i+1, depth+1); }
}
int main(int argc, char **argv){
    int k = argc > 1 ? atoi(argv[1]) : 1;
    K = k; NB = (15 - k) / 2; best_alpha = 999;
    chooseI(0, 0);
    printf("k=%2d |M|=%d : triangle-free candidates %lld, cap7 survivors %lld\n", K, NB, tri, cap);
    return 0;
}
