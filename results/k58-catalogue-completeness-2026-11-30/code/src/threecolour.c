/* Independent exhaustive enumerator of good 3-colourings of K_n, given the
 * colour-0 class graph.
 *
 * Input : graph6 lines on stdin (triangle-free G on n in [14,16] vertices, the
 *         colour-0 class of a good 3-colouring).
 * Output: one line per colouring: n(n-1)/2 chars '0','1','2' for the colour of
 *         every edge (i,j), i<j, in lexicographic pair order.  Diagnostics on
 *         stderr.
 *
 * Exact and untruncated.  G is the colour-0 class; the complement H (a spanning
 * graph) must be 2-coloured so that the colour-1 and colour-2 classes are
 * triangle-free and every vertex has colour-c degree <= 5 for each c -- the
 * R(3,3)=6 bound, since six neighbours in one colour would contain a
 * monochromatic triangle.  The three colour degrees sum to n-1, so each is also
 * >= n-1-10: 3 for n=14, 4 for n=15, 5 for n=16.  That lower bound is used for
 * pruning and is a consequence of R(3,3)=6, not a profile assumption.
 *
 * Search: vertices in a fixed order (greedy max-closure: repeatedly take the
 * vertex with the most already-placed H-neighbours, ties by larger H-degree;
 * ORDER_DEGREE=1 in the environment selects plain decreasing-H-degree order,
 * which yields the same set of colourings at higher cost).  At step k the
 * colours of all pairs among order[0..k-1] are fixed; the colours of the pairs
 * from order[k] to earlier vertices are enumerated exhaustively with checks
 *   - no monochromatic triangle through order[k],
 *   - every colour degree stays <= 5,
 *   - every colour degree can still reach its lower bound.
 * All search state is passed by value so backtracking is exact.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 16
#define MAXHIST 300

static int n;
static uint32_t adj[MAXN];      /* colour-0 class G (input)              */
static uint32_t H[MAXN];        /* complement of G                       */
static int order[MAXN];
static uint32_t prevm[MAXN];    /* H-neighbours of v earlier in order    */
static uint32_t nextm[MAXN];    /* H-neighbours of v later in order      */
static uint32_t clr[2][MAXN];   /* clr[c][v]: colour-(c+1) neighbours set so far */
static int degc[2][MAXN];
static int need[MAXN];
static uint32_t unplaced;
static long long ngraph = 0, nsol = 0, ngraph_with = 0, nbad = 0;
static long long hist[MAXHIST];
static long long nnodes = 0;

static void place(int k);

static void emit_solution(void)
{
    int i, j;
    for (j = 1; j < n; j++)
        for (i = 0; i < j; i++) {
            int c;
            if ((adj[i] >> j) & 1) c = 0;
            else if ((clr[0][i] >> j) & 1) c = 1;
            else c = 2;
            putchar('0' + c);
        }
    putchar('\n');
}

/* full independent re-check of a leaf: all triangles, all degree bounds */
static int verify_leaf(void)
{
    int i, j, k;
    static int col[MAXN][MAXN];
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) col[i][j] = -1;
    for (j = 1; j < n; j++)
        for (i = 0; i < j; i++) {
            int c;
            if ((adj[i] >> j) & 1) c = 0;
            else if ((clr[0][i] >> j) & 1) c = 1;
            else if ((clr[1][i] >> j) & 1) c = 2;
            else return 0;
            col[i][j] = col[j][i] = c;
        }
    for (i = 0; i < n; i++) {
        int d[3] = {0, 0, 0};
        for (j = 0; j < n; j++) if (j != i) d[col[i][j]]++;
        if (d[0] > 5 || d[1] > 5 || d[2] > 5) return 0;
        if (d[0] < need[i] || d[1] < need[i] || d[2] < need[i]) return 0;
    }
    for (k = 2; k < n; k++) for (j = 1; j < k; j++) for (i = 0; i < j; i++)
        if (col[i][j] == col[i][k] && col[i][k] == col[j][k]) return 0;
    return 1;
}

/* k = level of `cur`, cur = vertex being placed, pend = its earlier H-neighbours
 * still undecided, A1/A2 = decided sets with colour 1 / colour 2 */
static void assign_step(int k, int cur, uint32_t pend, uint32_t A1, uint32_t A2)
{
    nnodes++;
    if (pend) {
        int v = __builtin_ctz(pend);
        uint32_t rest = pend & ~(1u << v);
        int c;
        for (c = 0; c < 2; c++) {
            uint32_t A = c ? A2 : A1;
            if (degc[c][v] >= 5) continue;
            if (__builtin_popcount(A) >= 5) continue;
            int bad = 0;
            uint32_t T = A;
            while (T) {
                int w = __builtin_ctz(T); T &= T - 1;
                if ((clr[c][w] >> v) & 1) { bad = 1; break; }
            }
            if (bad) continue;
            if (c) assign_step(k, cur, rest, A1, A2 | (1u << v));
            else   assign_step(k, cur, rest, A1 | (1u << v), A2);
        }
        return;
    }
    {
        uint32_t later = unplaced & ~(1u << cur);
        int c, ok = 1;
        for (c = 0; c < 2; c++)
            if (__builtin_popcount(c ? A2 : A1) + __builtin_popcount(nextm[cur]) < need[cur]) return;
        clr[0][cur] = A1; degc[0][cur] = __builtin_popcount(A1);
        clr[1][cur] = A2; degc[1][cur] = __builtin_popcount(A2);
        for (c = 0; c < 2; c++) {
            uint32_t A = c ? A2 : A1;
            while (A) {
                int w = __builtin_ctz(A); A &= A - 1;
                clr[c][w] |= 1u << cur; degc[c][w]++;
                if (degc[c][w] + __builtin_popcount(H[w] & later) < need[w]) ok = 0;
            }
        }
        if (ok) {
            uint32_t save = unplaced;
            unplaced = later;
            place(k + 1);
            unplaced = save;
        }
        for (c = 0; c < 2; c++) {
            uint32_t A = c ? A2 : A1;
            while (A) {
                int w = __builtin_ctz(A); A &= A - 1;
                clr[c][w] &= ~(1u << cur); degc[c][w]--;
            }
        }
        clr[0][cur] = clr[1][cur] = 0; degc[0][cur] = degc[1][cur] = 0;
    }
}

static void place(int k)
{
    if (k == n) {
        if (!verify_leaf()) { nbad++; return; }
        nsol++;
        emit_solution();
        return;
    }
    int v = order[k];
    assign_step(k, v, prevm[v], 0, 0);
}

/* greedy static order: repeatedly take the unplaced vertex with the most
 * already-placed H-neighbours, breaking ties by larger H-degree */
static void greedy_order(void)
{
    int chosen = 0;
    uint32_t used = 0;
    int i;
    for (i = 0; i < n; i++) order[i] = i;
    for (int k = 0; k < n; k++) {
        int best = -1, bestc = -1, bestd = -1;
        for (int v = 0; v < n; v++) {
            if (used >> v & 1) continue;
            int c = __builtin_popcount(H[v] & used);
            int d = __builtin_popcount(H[v]);
            if (c > bestc || (c == bestc && d > bestd) || (c == bestc && d == bestd && v < best)) {
                best = v; bestc = c; bestd = d;
            }
        }
        order[k] = best; used |= 1u << best; chosen++;
    }
    (void)chosen;
}

static int cmp_deg(const void *a, const void *b)
{
    int x = *(const int *)a, y = *(const int *)b;
    int dx = __builtin_popcount(H[x]), dy = __builtin_popcount(H[y]);
    if (dx != dy) return dy - dx;
    return x - y;
}

static int parse_graph6(const char *s, uint32_t *A)
{
    int i, j;
    const unsigned char *p = (const unsigned char *)s;
    if (*p < 63 || *p > 63 + MAXN) return -1;
    n = (int)(*p - 63);
    if (n < 2 || n > MAXN) return -1;
    for (i = 0; i < n; i++) A[i] = 0;
    p++;
    int bitpos = 0, curch = 0;
    for (j = 1; j < n; j++)
        for (i = 0; i < j; i++) {
            if (bitpos == 0) { curch = (int)(*p - 63); p++; }
            int bit = (curch >> (5 - bitpos)) & 1;
            bitpos = (bitpos + 1) % 6;
            if (bit) { A[i] |= 1u << j; A[j] |= 1u << i; }
        }
    return n;
}

int main(void)
{
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        size_t L = strlen(line);
        while (L && (line[L - 1] == '\n' || line[L - 1] == '\r')) line[--L] = 0;
        if (!L) continue;
        if (parse_graph6(line, adj) < 0) { fprintf(stderr, "bad graph6: %s\n", line); return 2; }
        int i, j;
        uint32_t full = (1u << n) - 1;
        for (i = 0; i < n; i++) {
            H[i] = full & ~(adj[i] | (1u << i));
            need[i] = (n - 1) - 10;
            if (need[i] < 0) need[i] = 0;
            if (__builtin_popcount(adj[i]) > 5) { fprintf(stderr, "colour-0 degree > 5\n"); return 2; }
        }
        for (i = 0; i < n; i++) for (j = i + 1; j < n; j++)
            if (((adj[i] >> j) & 1) && (adj[i] & adj[j])) { fprintf(stderr, "input not triangle-free\n"); return 2; }
        if (getenv("ORDER_DEGREE")) { for (i = 0; i < n; i++) order[i] = i; qsort(order, n, sizeof(int), cmp_deg); }
        else greedy_order();
        for (i = 0; i < n; i++) {
            uint32_t before = 0, after = 0;
            for (j = 0; j < n; j++) {
                if (!((H[order[i]] >> order[j]) & 1)) continue;
                if (j < i) before |= 1u << order[j]; else if (j > i) after |= 1u << order[j];
            }
            prevm[order[i]] = before; nextm[order[i]] = after;
        }
        for (i = 0; i < n; i++) { clr[0][i] = clr[1][i] = 0; degc[0][i] = degc[1][i] = 0; }
        unplaced = full;
        long long before = nsol;
        place(0);
        ngraph++;
        long long got = nsol - before;
        if (got) ngraph_with++;
        hist[got < MAXHIST - 1 ? got : MAXHIST - 1]++;
    }
    fprintf(stderr, "graphs=%lld with_solution=%lld colourings=%lld bad=%lld nodes=%lld\n", ngraph, ngraph_with, nsol, nbad, nnodes);
    for (int k = 0; k < MAXHIST; k++) if (hist[k]) fprintf(stderr, "  per_graph_hist[%d]=%lld\n", k, hist[k]);
    return 0;
}
