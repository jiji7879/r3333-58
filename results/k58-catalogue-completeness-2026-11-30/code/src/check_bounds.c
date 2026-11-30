/* Verify that every graph6 line on stdin is a triangle-free graph with all
 * degrees in [dmin,dmax]; prints the count and any violation.
 *   usage: check_bounds DMIN DMAX < graphs.g6
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 16

static int parse(const char *s, uint32_t *A, int *np)
{
    const unsigned char *p = (const unsigned char *)s;
    if (*p < 63 || *p > 63 + MAXN) return -1;
    int n = (int)(*p - 63);
    *np = n;
    for (int i = 0; i < n; i++) A[i] = 0;
    p++;
    int bitpos = 0, cur = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (bitpos == 0) { cur = (int)(*p - 63); p++; }
            if ((cur >> (5 - bitpos)) & 1) { A[i] |= 1u << j; A[j] |= 1u << i; }
            bitpos = (bitpos + 1) % 6;
        }
    return n;
}

int main(int argc, char **argv)
{
    int dmin = atoi(argv[1]), dmax = atoi(argv[2]);
    char line[4096];
    long long cnt = 0, baddeg = 0, badtri = 0;
    int mindeg_seen = 99, maxdeg_seen = -1;
    while (fgets(line, sizeof line, stdin)) {
        size_t L = strlen(line);
        while (L && (line[L - 1] == '\n' || line[L - 1] == '\r')) line[--L] = 0;
        if (!L) continue;
        uint32_t A[MAXN];
        int n;
        if (parse(line, A, &n) < 0) { fprintf(stderr, "bad line\n"); return 2; }
        cnt++;
        for (int i = 0; i < n; i++) {
            int d = __builtin_popcount(A[i]);
            if (d < mindeg_seen) mindeg_seen = d;
            if (d > maxdeg_seen) maxdeg_seen = d;
            if (d < dmin || d > dmax) baddeg++;
        }
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++)
                if ((A[i] >> j & 1) && (A[i] & A[j])) { badtri++; }
    }
    printf("graphs=%lld degree_violations=%lld triangle_violations=%lld "
           "min_degree_seen=%d max_degree_seen=%d\n",
           cnt, baddeg, badtri, mindeg_seen, maxdeg_seen);
    return (baddeg || badtri) ? 1 : 0;
}
