/* rupcheck: exact, add-only (plain-mode) RUP verifier for DIMACS CNF + DRAT proof.
 *
 * Semantics (deliberately identical to `drat-trim CNF PROOF -p -U`):
 *   - every non-empty clause line in the proof must be RUP w.r.t. the accumulated
 *     clause database (input clauses + all previously added clauses); deletion
 *     records ("d ...") are IGNORED, exactly like drat-trim's -p plain mode, so
 *     the database only grows;
 *   - the proof must contain the empty clause, and propagation from no
 *     assumptions must then reach a conflict;
 *   - no RAT step is ever attempted (-U): a clause that is not RUP is a failure.
 *
 * Exit 0 and "s VERIFIED" iff all of the above holds.  Exit 1 and
 * "s NOT VERIFIED" otherwise.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static void die(const char *msg) { fprintf(stderr, "c ERROR: %s\n", msg); exit(2); }

/* ---------- growable int32 arena ---------- */
static int32_t *arena; static size_t arena_n, arena_cap;
static size_t arena_push(size_t need) {
    if (arena_n + need > arena_cap) {
        size_t nc = arena_cap ? arena_cap : (1u << 22);
        while (nc < arena_n + need) nc += nc / 2;
        int32_t *p = realloc(arena, nc * sizeof(int32_t));
        if (!p) die("out of memory (arena)");
        arena = p; arena_cap = nc;
    }
    size_t off = arena_n; arena_n += need; return off;
}

/* ---------- clause database ---------- */
typedef struct { size_t off; int32_t len; int32_t w0, w1; } Clause;
static Clause *cls; static size_t cls_n, cls_cap;
static uint32_t *out_clause_index = NULL; /* the empty clause we found */
static size_t new_clause(int32_t len) {
    if (cls_n == cls_cap) {
        size_t nc = cls_cap ? cls_cap + cls_cap / 2 : (1u << 20);
        Clause *p = realloc(cls, nc * sizeof(Clause));
        if (!p) die("out of memory (clauses)");
        cls = p; cls_cap = nc;
    }
    cls[cls_n].off = arena_push(len ? (size_t)len : 1);
    cls[cls_n].len = len; cls[cls_n].w0 = 0; cls[cls_n].w1 = (len > 1 ? 1 : 0);
    return cls_n++;
}

/* ---------- watch lists: one per literal ---------- */
typedef struct { uint32_t *a; uint32_t n, cap; } Watch;
static Watch *watches; static int32_t nvars = 0;
static inline void watch_push(int32_t lit, uint32_t ci) {
    Watch *w = &watches[lit];
    if (w->n == w->cap) {
        uint32_t nc = w->cap ? w->cap + w->cap / 2 + 2 : 4;
        uint32_t *p = realloc(w->a, (size_t)nc * sizeof(uint32_t));
        if (!p) die("out of memory (watches)");
        w->a = p; w->cap = nc;
    }
    w->a[w->n++] = ci;
}

/* ---------- assignment / trail ---------- */
static int8_t *val;             /* val[lit] = 1 true, -1 false, 0 unassigned */
static int32_t *trail; static size_t trail_n, trail_cap, qhead;
static int global_conflict = 0;   /* level-0 inconsistency already derived */
static long long stale_drops = 0;
static inline void enqueue(int32_t lit) {           /* lit becomes TRUE */
    if (trail_n == trail_cap) {
        size_t nc = trail_cap ? trail_cap + trail_cap / 2 : (1u << 16);
        int32_t *p = realloc(trail, nc * sizeof(int32_t));
        if (!p) die("out of memory (trail)");
        trail = p; trail_cap = nc;
    }
    val[lit] = 1; val[lit ^ 1] = -1; trail[trail_n++] = lit;
}
static inline size_t lit_idx(int32_t signed_lit) {  /* 2*(v-1) + sign */
    int32_t v = signed_lit < 0 ? -signed_lit : signed_lit;
    return (size_t)2 * (size_t)(v - 1) + (signed_lit < 0 ? 1u : 0u);
}

static int propagate(void) {
    while (qhead < trail_n) {
        int32_t tl = trail[qhead++];        /* tl is true; tl^1 is false */
        int32_t fl = tl ^ 1;
        Watch *w = &watches[fl];
        uint32_t i = 0, j = 0;
        uint32_t wn = w->n;
        while (i < wn) {
            uint32_t ci = w->a[i++];
            Clause *c = &cls[ci];
            int32_t *body = arena + c->off;
            if (c->w1 >= c->len) { w->a[j++] = ci; continue; }  /* unit/empty: leave */
            if (body[c->w0] == fl) { int32_t t = c->w0; c->w0 = c->w1; c->w1 = t; }
            if (body[c->w1] != fl) { stale_drops++; continue; }     /* stale entry: drop */
            int32_t other = body[c->w0];
            if (val[other] == 1) { w->a[j++] = ci; continue; }
            int moved = 0;
            int32_t len = c->len;
            for (int32_t k = 0; k < len; k++) {
                if (k == c->w0) continue;
                int32_t l = body[k];
                if (val[l] != -1) {
                    c->w1 = k;
                    watch_push(l, ci);
                    moved = 1;
                    break;
                }
            }
            if (moved) continue;
            if (val[other] == -1) {                 /* conflict */
                w->a[j++] = ci;
                while (i < wn) w->a[j++] = w->a[i++];
                w->n = j;
                return 0;
            }
            enqueue(other);
            w->a[j++] = ci;
        }
        w->n = j;
    }
    return 1;
}

/* RUP check of `body` (literal indices), with undo of everything it assigned */
static int rup(int32_t *body, int32_t len) {
    if (global_conflict) return 1;
    size_t mark = trail_n;
    int conflict = 0;
    for (int32_t i = 0; i < len && !conflict; i++) {
        int32_t lit = body[i];
        if (val[lit] == 1) conflict = 1;            /* lit true => its negation fails */
        else if (val[lit] == 0) enqueue(lit ^ 1);   /* assume lit FALSE */
    }
    if (!conflict) conflict = !propagate();
    for (size_t i = mark; i < trail_n; i++) {
        int32_t t = trail[i];
        val[t] = 0; val[t ^ 1] = 0;
    }
    trail_n = mark; qhead = mark;
    return conflict;
}

/* ---------- fast token reader ---------- */
static char *fbuf; static size_t fsz, fpos;
static int read_file(const char *path, char **buf, size_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "c ERROR: cannot open %s\n", path); return 0; }
    if (fseek(f, 0, SEEK_END) != 0) die("seek");
    long n = ftell(f);
    if (n < 0) die("ftell");
    rewind(f);
    char *b = malloc((size_t)n + 2);
    if (!b) die("out of memory (file)");
    size_t got = fread(b, 1, (size_t)n, f);
    fclose(f);
    b[got] = 0; *buf = b; *size = got;
    return 1;
}

static int parse_int(char **p, char *end, long *out) {  /* returns 0 at EOF */
    char *s = *p;
    while (s < end && (*s == ' ' || *s == '\n' || *s == '\r' || *s == '\t')) s++;
    if (s >= end) { *p = s; return 0; }
    if (*s == 'c') { while (s < end && *s != '\n') s++; *p = s; return 0; }
    int neg = 0;
    if (*s == '-') { neg = 1; s++; }
    long v = 0; int any = 0;
    while (s < end && *s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; any = 1; }
    if (!any) { *p = s; return 0; }
    *out = neg ? -v : v; *p = s; return 1;
}

static void add_clause_lits(int32_t *lits, int32_t len, int dedup) {
    /* de-duplicate (and detect tautologies) */
    if (dedup && len > 1) {
        int32_t m = 0;
        for (int32_t i = 0; i < len; i++) {
            int32_t l = lits[i]; int skip = 0;
            for (int32_t j = 0; j < m; j++) {
                if (lits[j] == l) { skip = 1; break; }
                if (lits[j] == (l ^ 1)) { return; }   /* tautology: never unit, skip entirely */
            }
            if (!skip) lits[m++] = l;
        }
        len = m;
    }
    size_t ci = new_clause(len);
    int32_t *body = arena + cls[ci].off;
    for (int32_t i = 0; i < len; i++) body[i] = lits[i];
    if (len >= 1) watch_push(body[cls[ci].w0], (uint32_t)ci);
    if (len >= 2) watch_push(body[cls[ci].w1], (uint32_t)ci);
    if (len == 0) out_clause_index = (uint32_t *)1;
}


/* ---------- mode: unit-propagation screen over many pinned cases ----------
 * Input: BASE.cnf (the shared row formula) and a file with one case per line:
 *   <id> <lit1> ... <litk>
 * For each case we reset to the base fixpoint, assert all pins, propagate, and
 * report whether unit propagation alone reaches a conflict.  No search.
 */
static int upscreen(const char *base, const char *cases, const char *out) {
    if (!read_file(base, &fbuf, &fsz)) return 2;
    char *p = fbuf, *end = fbuf + fsz;
    long nv = 0; int hdr = 0;
    while (p < end) {
        if (*p == 'p') {
            p++;
            while (p < end && !(*p >= '0' && *p <= '9')) p++;
            long a, b;
            if (!parse_int(&p, end, &a) || !parse_int(&p, end, &b)) break;
            nv = a; hdr = 1; break;
        }
        while (p < end && *p != '\n') p++;
        if (p < end) p++;
    }
    if (!hdr || nv <= 0) die("no DIMACS header");
    nvars = (int32_t)nv;
    val = calloc((size_t)2 * nvars, sizeof(int8_t));
    watches = calloc((size_t)2 * nvars, sizeof(Watch));
    if (!val || !watches) die("out of memory");
    int32_t *lits = malloc(sizeof(int32_t) * (1u << 20));
    size_t lit_cap = 1u << 20, ln = 0;
    long tok; int have;
    while ((have = parse_int(&p, end, &tok)) != 0) {
        if (tok == 0) { add_clause_lits(lits, (int32_t)ln, 1); ln = 0; }
        else {
            if (ln == lit_cap) { lit_cap *= 2; lits = realloc(lits, sizeof(int32_t) * lit_cap); if (!lits) die("oom"); }
            lits[ln++] = (int32_t)lit_idx(tok);
        }
    }
    if (ln) add_clause_lits(lits, (int32_t)ln, 1);
    for (size_t ci = 0; ci < cls_n; ci++)
        if (cls[ci].len == 1) {
            int32_t l = arena[cls[ci].off];
            if (val[l] == 0) enqueue(l);
        }
    int base_ok = propagate();
    size_t base_mark = trail_n;
    free(fbuf);
    if (!base_ok) { printf("c base formula alone propagates to conflict\n"); return 0; }

    FILE *fc = fopen(cases, "r");
    if (!fc) { fprintf(stderr, "c ERROR: cannot open %s\n", cases); return 2; }
    FILE *fo = fopen(out, "w");
    if (!fo) { fprintf(stderr, "c ERROR: cannot write %s\n", out); return 2; }
    char line[8192];
    long long ncase = 0, nconf = 0;
    int32_t *pins = malloc(sizeof(int32_t) * 4096);
    while (fgets(line, sizeof(line), fc)) {
        char *s = line;
        while (*s == ' ' || *s == '\t') s++;
        if (*s == '\n' || *s == 0 || *s == 'c') continue;
        long id = strtol(s, &s, 10);
        size_t np = 0;
        while (1) {
            char *e;
            long v = strtol(s, &e, 10);
            if (e == s) break;
            s = e;
            if (v == 0) break;
            pins[np++] = (int32_t)lit_idx(v);
        }
        int conflict = 0;
        for (size_t i = 0; i < np && !conflict; i++) {
            int32_t l = pins[i];
            if (val[l] == 1) conflict = 1;             /* pin already false */
            else if (val[l] == 0) enqueue(l);
        }
        if (!conflict) conflict = !propagate();
        fprintf(fo, "%ld %d\n", id, conflict ? 1 : 0);
        ncase++; nconf += conflict;
        for (size_t i = base_mark; i < trail_n; i++) { int32_t t = trail[i]; val[t] = 0; val[t ^ 1] = 0; }
        trail_n = base_mark; qhead = base_mark;
    }
    fclose(fc); fclose(fo);
    printf("c cases=%lld propagation_conflicts=%lld\n", ncase, nconf);
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 5 && strcmp(argv[1], "--upscreen") == 0)
        return upscreen(argv[2], argv[3], argv[4]);
    if (argc < 3) { fprintf(stderr, "usage: %s CNF PROOF\n", argv[0]); return 2; }
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);

    if (!read_file(argv[1], &fbuf, &fsz)) return 2;
    char *p = fbuf, *end = fbuf + fsz;
    /* header */
    long nv = 0, nc = 0; int hdr = 0;
    while (p < end) {
        if (*p == 'p') {
            p++;
            while (p < end && !(*p >= '0' && *p <= '9')) p++;   /* skip the "cnf" token */
            long a, b;
            if (!parse_int(&p, end, &a) || !parse_int(&p, end, &b)) break;
            nv = a; nc = b; hdr = 1; break;
        }
        while (p < end && *p != '\n') p++;
        if (p < end) p++;
    }
    if (!hdr || nv <= 0) die("no DIMACS header");
    nvars = (int32_t)nv;
    val = calloc((size_t)2 * nvars, sizeof(int8_t));
    watches = calloc((size_t)2 * nvars, sizeof(Watch));
    if (!val || !watches) die("out of memory (globals)");
    long long in_clauses = 0;
    int32_t *lits = malloc(sizeof(int32_t) * 1u << 20);
    if (!lits) die("out of memory (scratch)");
    size_t lit_cap = 1u << 20, ln = 0;
    long tok;
    int have = 0, last = 0;
    while ((have = parse_int(&p, end, &tok)) != 0) {
        if (tok == 0) {
            add_clause_lits(lits, (int32_t)ln, 1);
            in_clauses++; ln = 0; last = 1;
        } else {
            if (ln == lit_cap) { lit_cap *= 2; int32_t *q = realloc(lits, sizeof(int32_t) * lit_cap); if (!q) die("oom scratch2"); lits = q; }
            lits[ln++] = (int32_t)lit_idx(tok);
            last = 0;
        }
    }
    if (ln) { add_clause_lits(lits, (int32_t)ln, 1); in_clauses++; }
    /* input unit clauses must already be on the trail */
    for (size_t ci = 0; ci < cls_n; ci++)
        if (cls[ci].len == 1) {
            int32_t l = arena[cls[ci].off];
            if (val[l] == -1) { printf("c input formula inconsistent\ns VERIFIED\n"); return 0; }
            if (val[l] == 0) enqueue(l);
        }
    int ok = propagate();
    if (!ok) {   /* input alone propagates to conflict: parent is UP-refutable */
        printf("c input formula unit-propagates to conflict\nc %lld input clauses\ns VERIFIED\n", in_clauses);
        clock_gettime(CLOCK_MONOTONIC, &t1);
        printf("c verification time: %.3f seconds\n", (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec));
        return 0;
    }
    free(fbuf);

    if (!read_file(argv[2], &fbuf, &fsz)) return 2;
    p = fbuf; end = fbuf + fsz;
    long long additions = 0, deletions = 0, failed_at = -1;
    int found_empty = 0;
    while (p < end) {
        char *s = p;
        while (s < end && (*s == ' ' || *s == '\n' || *s == '\r' || *s == '\t')) s++;
        int is_del = 0;
        if (s < end && (*s == 'd')) {
            char *t = s + 1;
            while (t < end && (*t == ' ' || *t == '\t')) t++;
            if (t < end && (*t == '-' || (*t >= '0' && *t <= '9'))) { is_del = 1; }
        }
        if (s < end && *s == 'c') { while (s < end && *s != '\n') s++; p = s; continue; }
        if (is_del) { s++; }   /* skip the 'd' */
        p = s;
        ln = 0;
        int sawzero = 0;
        while ((have = parse_int(&p, end, &tok)) != 0) {
            if (tok == 0) { sawzero = 1; break; }
            if (ln == lit_cap) { lit_cap *= 2; int32_t *q = realloc(lits, sizeof(int32_t) * lit_cap); if (!q) die("oom scratch3"); lits = q; }
            lits[ln++] = (int32_t)lit_idx(tok);
        }
        if (!sawzero && ln == 0 && !have) break;
        if (is_del) { deletions++; continue; }     /* plain mode: ignore */
        additions++;
        if (ln == 0) {
            if (!rup(lits, 0)) { failed_at = additions; break; }
            found_empty = 1;
            break;
        }
        if (!rup(lits, (int32_t)ln)) { failed_at = additions; break; }
        int32_t plen = (int32_t)ln;
        int32_t first = (plen >= 1) ? lits[0] : 0;
        add_clause_lits(lits, plen, 1);
        if (global_conflict) continue;
        if (plen == 1) {                      /* a proved unit is a permanent fact */
            if (val[first] == -1) { global_conflict = 1; }
            else if (val[first] == 0) { enqueue(first); if (!propagate()) global_conflict = 1; }
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double secs = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    printf("c %d variables, %lld input clauses, %lld additions, %lld deletions ignored\n", nvars, in_clauses, additions, deletions);
    if (found_empty && failed_at < 0) {
        printf("c 0 RAT lemmas (RUP-only mode)\n");
        printf("s VERIFIED\n");
        printf("c verification time: %.3f seconds\n", secs);
        return 0;
    }
    if (failed_at >= 0) printf("c failed to verify clause %lld (trail reaching %zu of %d vars, clauses %zu, stale-drops %lld)\n", failed_at, trail_n, nvars, cls_n, stale_drops);
    else printf("c no empty clause in proof\n");
    printf("s NOT VERIFIED\n");
    printf("c verification time: %.3f seconds\n", secs);
    return 1;
}
