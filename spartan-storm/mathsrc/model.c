/* SPARTAN STORM - payout model and fast simulator
 *
 * build : gcc -O3 -march=native -o model model.c -lm          (needs a CPU with AVX-512 VBMI, like the one in this box)
 * run   : ./model configs/B.json base   1000000000 1          whole game, 1x a spin, bonuses played out when 4 gates land
 *         ./model configs/B.json boost  1000000000 1          the same with the boost on
 *         ./model configs/B.json night|flood|free|random N seed   one bought bonus per round (random = the random fight)
 *         ./model configs/B.json night  1000000 1 2            the same bonus with 2 extra spins at the start (5 gates)
 *         ./model configs/B.json spins|boostspins N seed       ordinary spins only, bonuses counted but not played (for tuning)
 *         ./model configs/B.json life   20000 1               how many spins 100 bets last
 *         ./model configs/A.json scan   night 1000000 0        plays rounds number 0, 1, 2 ... and writes a 16-byte note about each (see `scan`)
 *         ./model configs/A.json book   night < list           writes rounds down as events (EVENTS.md); list: new id, round number
 *         ./model configs/B.json test   tests.json            the hand-worked boards
 *         ./model configs/B.json trace  night 5               one round written out board by board
 *         ./model configs/B.json probe  flood 1 2 0 1 0 1e6    what one spin is worth with 2 wilds (x1) standing (used for tuning)
 * Every run prints one JSON object with plain counts. Money is counted in tenths of the bet (0.1x), always whole numbers.
 *
 * RULES (one place, so the game front and the books can copy them)
 *  board      6 columns x 5 rows. Cells are numbered column*5+row, row 0 is the top.
 *  win        a paying symbol wins when its count, wilds helping, is 8 or more. No more than 2 wilds (wilds_that_count) may help
 *             to make the count, so at least 6 must be the real symbol. Without this limit 3 standing wilds give 19 tumbles a spin
 *             and 4 never stop. Every wild on the board still joins every win and multiplies it, also those that do not count.
 *             Win = pay(symbol, count) x all wild multipliers multiplied x round step.
 *  challenger lands only with the first board of a spin, never in the tumbles. He has 2 health. Each winning symbol kind that has a winning cell (its own or a wild in the win) straight above, below,
 *             left or right of him takes 1. At 0 he turns into a wild with a multiplier, in his place, ready for the NEXT win.
 *  tumble     winning symbols and the wilds in the win go, the rest drop, new symbols fall in from the top. Again until nothing pays.
 *  gates      stay on the board through the tumbles and are counted when the tumbling stops. 4 start a bonus with 10 spins,
 *             5 give it 2 spins more, 6 or more give it 5 more. Inside a bonus 3 or more gates in one spin add 5 spins, every time.
 *             A bought bonus always starts like 4 gates: 10 spins.
 *  boost      costs 3 bets a spin. Same rules, pays and bonuses, only the gates fall more often: 5 times the chance of a bonus.
 *             Its wins are written in single bets, so its RTP is the average divided by 3.
 *  night      10 spins. Beaten challengers are counted over the whole bonus; when a spin is over every 3 beaten win a round:
 *             +3 spins and the step for all wins goes x1 -> x2 -> x3 ...
 *  flood/free 10 spins. Wilds made from beaten challengers stay for the whole bonus and are not used up; the rest falls past them.
 *             flood: they float to new random cells before every spin. free: they keep their cell.
 *             Wilds standing + living challengers are never more than max_wilds.
 *  cap        a round stops at once when it reaches the cap (50,000x).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <immintrin.h>

enum { NPAY = 9, NCELL = 30, NBAND = 4, NMUL = 10, MAXW = 10 };
#define GATE 15
#define CHAL 16                 /* 16 + health left */
#define WILD 32                 /* 32 = plain laurel (x1), 32 + i = laurel with multiplier number i */
#define ALL 0x3FFFFFFFu
#define pop(x) __builtin_popcount(x)
#define ctz(x) __builtin_ctz(x)
#define likely(x) __builtin_expect(!!(x), 1)
#define unlikely(x) __builtin_expect(!!(x), 0)
#define INL static inline __attribute__((always_inline))
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef int64_t i64;

static const char *NAME[NPAY] = {"helmet", "shield", "sword", "trident", "cup", "jug", "horn", "torch", "shackles"};
enum { M_BASE, M_NIGHT, M_FLOOD, M_FREE, NMODE };
static const char *MODE[NMODE] = {"base", "night", "flood", "free"};

/* ------------------------------------------------------------------ a small JSON reader */
typedef struct J { char t; double n; char *s; struct J *k, *v; int c; } J;      /* t: n number, s text, a list, o object, 0 none */
static char *jp;
static void die(const char *m) { fprintf(stderr, "error: %s\n", m); exit(1); }
static void js(void) { while (*jp == ' ' || *jp == '\n' || *jp == '\t' || *jp == '\r' || *jp == ',' || *jp == ':') jp++; }
static J jparse(void) {
    J r; memset(&r, 0, sizeof r); js();
    if (*jp == '"') { char *e = ++jp; while (*e && *e != '"') e++; r.t = 's'; r.s = strndup(jp, e - jp); jp = e + 1; }
    else if (*jp == '{' || *jp == '[') {
        int ob = *jp == '{'; r.t = ob ? 'o' : 'a'; jp++; int cap = 0;
        for (js(); *jp && *jp != '}' && *jp != ']'; js()) {
            if (r.c == cap) { cap = cap ? cap * 2 : 8; r.v = realloc(r.v, cap * sizeof(J)); if (ob) r.k = realloc(r.k, cap * sizeof(J)); }
            if (ob) r.k[r.c] = jparse();
            r.v[r.c++] = jparse();
        }
        jp++;
    }
    else if (!strncmp(jp, "true", 4)) { r.t = 'n'; r.n = 1; jp += 4; }
    else if (!strncmp(jp, "false", 5)) { r.t = 'n'; jp += 5; }
    else if (!strncmp(jp, "null", 4)) { jp += 4; }
    else { char *e; r.t = 'n'; r.n = strtod(jp, &e); if (e == jp) die("bad JSON"); jp = e; }
    return r;
}
static J jfile(const char *f) {
    FILE *h = fopen(f, "rb"); if (!h) die(f);
    fseek(h, 0, SEEK_END); long n = ftell(h); rewind(h); char *b = calloc(n + 1, 1); if (fread(b, 1, n, h) != (size_t)n) die(f); fclose(h); jp = b; return jparse();
}
static J *get(J *o, const char *k) { if (o && o->t == 'o') for (int i = 0; i < o->c; i++) if (!strcmp(o->k[i].s, k)) return &o->v[i]; return 0; }
static J *need(J *o, const char *k) { J *r = get(o, k); if (!r) { fprintf(stderr, "missing in config: %s\n", k); exit(1); } return r; }
static double num(J *o, const char *k, double d) { J *r = get(o, k); return r ? r->n : d; }

/* ------------------------------------------------------------------ random numbers: xoshiro256++, 8 streams side by side */
static __m512i S0, S1, S2, S3;
enum { NSB = 64 }; static u64 SB[NSB] __attribute__((aligned(64))); static int SI = NSB;
static u64 sm64(u64 *x) { u64 z = (*x += 0x9E3779B97F4A7C15ull); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); }
static void seed(u64 s) { u64 a[4][8], x = s * 0x2545F4914F6CDD1Dull + 0x1234567; for (int i = 0; i < 8; i++) for (int j = 0; j < 4; j++) a[j][i] = sm64(&x); S0 = _mm512_loadu_si512(a[0]); S1 = _mm512_loadu_si512(a[1]); S2 = _mm512_loadu_si512(a[2]); S3 = _mm512_loadu_si512(a[3]); SI = NSB; }
INL __m512i rv(void) {
    __m512i r = _mm512_add_epi64(_mm512_rol_epi64(_mm512_add_epi64(S0, S3), 23), S0), t = _mm512_slli_epi64(S1, 17);
    S2 = _mm512_xor_si512(S2, S0); S3 = _mm512_xor_si512(S3, S1); S1 = _mm512_xor_si512(S1, S2); S0 = _mm512_xor_si512(S0, S3); S2 = _mm512_xor_si512(S2, t); S3 = _mm512_rol_epi64(S3, 45); return r;
}
static __attribute__((noinline)) void rfill(void) { for (int i = 0; i < NSB; i += 8) _mm512_store_si512(SB + i, rv()); SI = 0; }
INL u64 r64(void) { if (unlikely(SI == NSB)) rfill(); return SB[SI++]; }
INL u32 below(u32 n) { return (u32)(((r64() >> 32) * n) >> 32); }
INL double r01(void) { return (r64() >> 11) * 0x1p-53; }

/* ------------------------------------------------------------------ symbols per cell: chances in 1/65536 */
typedef struct { __m512i t[10]; } Thr;                        /* edges between: 9 paying, wild, gate */
typedef struct { int n; Thr *t; } Ctx;             /* one set of falling symbols, one entry for every choice of thick symbols */
static __m256i CODE;
INL __m256i draw(const Thr *t) {
    __m512i r = rv(), s = _mm512_setzero_si512(), one = _mm512_set1_epi16(1);
    for (int i = 0; i < 10; i++) s = _mm512_mask_add_epi16(s, _mm512_cmpgt_epu16_mask(r, t->t[i]), s, one);
    return _mm256_shuffle_epi8(CODE, _mm512_cvtepi16_epi8(s));
}
static void mkthr(Thr *T, const double *w, double wild, double gate) {
    double p[11], tot = 0, a = 0; for (int i = 0; i < NPAY; i++) tot += w[i];
    for (int i = 0; i < NPAY; i++) p[i] = w[i] / tot * (1 - wild - gate);
    p[9] = wild; p[10] = gate;
    for (int i = 0; i < 10; i++) { a += p[i]; long e = lround(a * 65536); if (e < 1) e = 1; if (e > 65536 || (i == 9 && gate <= 0)) e = 65536; T->t[i] = _mm512_set1_epi16((short)(e - 1)); }
}
static void mkctx(Ctx *c, const double *w, double wild, double gate, int nh, double boost) {
    int n = 0, q = 0; for (int m = 0; m < 512; m++) n += pop(m) == nh; if (!n) die("thick_symbols"); c->n = n;      /* every way to choose nh thick symbols out of 9 */
    c->t = aligned_alloc(64, n * sizeof(Thr));
    for (int m = 0; m < 512; m++) if (pop(m) == nh) { double v[NPAY]; for (int k = 0; k < NPAY; k++) v[k] = w[k] * (m >> k & 1 ? boost : 1); mkthr(&c->t[q++], v, wild, gate); }
}

/* ------------------------------------------------------------------ the config */
static i64 CAP; static int HEALTH, WILDHIT, WCOUNT, NEEDG, NMULT; static int PAY[NPAY][NCELL + 1]; static u8 BAND[NCELL + 1]; static i64 MULT[NMUL + 1];
static u32 NB[32]; static u64 FALL[32][32]; static __m256i COL0;      /* FALL[locked rows][emptied rows]: where each of the 5 cells of a column gets its symbol from */
static Ctx CB, CC, CN, CS[2][MAXW + 1];                       /* base, base with a challenger, night, flood/free by number of wilds standing */
static u32 CH_T, CH2_T, BON[3]; static double PLAIN[NPAY];     /* PLAIN: the ordinary symbol weights, for the quiet board of a buy */
static u32 MODD[NMODE][MAXW + 1][NMUL], CHN[NMODE][MAXW + 1][8];
static int SPINS[NMODE], ROUNDN, ROUNDX, MAXR, MAXWILD[NMODE], XGATE[8], AGAINN, AGAINX; static double COST = 1;
static u32 cumu(double x) { double v = x * 4294967296.0; return v >= 4294967295.0 ? 0xFFFFFFFFu : (u32)v; }
static void cum(J *a, u32 *o, int n) { double s = 0, t = 0; if (!a || a->c > n) die("odds list"); for (int i = 0; i < a->c; i++) s += a->v[i].n; for (int i = 0; i < n; i++) { if (i < a->c) t += a->v[i].n; o[i] = i >= a->c - 1 ? 0xFFFFFFFFu : cumu(t / s); } }
INL int pick(const u32 *c) { u32 r = r64() >> 32; int i = 0; while (r > c[i]) i++; return i; }   /* number i with the odds in the list */
static void weights(J *o, double *w) { for (int i = 0; i < NPAY; i++) w[i] = need(o, NAME[i])->n; }
static void load(const char *f, int boost) {
    J c = jfile(f); double w[NPAY]; CAP = llround(num(&c, "cap", 50000) * 10); HEALTH = num(&c, "health", 2); WILDHIT = num(&c, "wild_in_win_hits", 1); WCOUNT = num(&c, "wilds_that_count", 2); NEEDG = num(&c, "gates_needed", 4);
    u8 code[32]; for (int i = 0; i < 32; i++) { int j = i & 15; code[i] = j < 9 ? j : j == 9 ? WILD : j == 10 ? GATE : CHAL + HEALTH; } CODE = _mm256_loadu_si256((void *)code);
    for (int lk = 0; lk < 32; lk++) for (int g = 0; g < 32; g++) {        /* 0-4: the old symbol of that row, 32-36: the 1st to 5th new symbol of this column */
        int src[5], n = 0, fresh = pop(g & ~lk), q = 0; for (int j = 0; j < fresh; j++) src[n++] = 32 + j; for (int j = 0; j < 5; j++) if (!((lk | g) >> j & 1)) src[n++] = j;
        FALL[lk][g] = 0; for (int j = 0; j < 5; j++) FALL[lk][g] |= (u64)(lk >> j & 1 ? j : src[q++]) << (8 * j);
    }
    u8 c0[32]; for (int i = 0; i < 32; i++) c0[i] = i < 30 ? i / 5 * 5 : 0; COL0 = _mm256_loadu_si256((void *)c0);
    for (int i = 0; i < 6; i++) for (int j = 0; j < 5; j++) { u32 m = 0; if (j) m |= 1u << (i * 5 + j - 1); if (j < 4) m |= 1u << (i * 5 + j + 1); if (i) m |= 1u << (i * 5 - 5 + j); if (i < 5) m |= 1u << (i * 5 + 5 + j); NB[i * 5 + j] = m; }
    J *b = need(&c, "bands"), *p = need(&c, "pay"); for (int n = 0; n <= NCELL; n++) { int q = -1; for (int i = 0; i < b->c; i++) if (n >= b->v[i].n) q = i; BAND[n] = q < 0 ? 0 : q; for (int k = 0; k < NPAY; k++) PAY[k][n] = q < 0 ? 0 : (int)lround(need(p, NAME[k])->v[q].n * 10); }
    J *m = need(&c, "multipliers"); NMULT = m->c; if (NMULT > NMUL) die("too many multipliers"); MULT[0] = 1; for (int i = 0; i < NMULT; i++) MULT[i + 1] = llround(m->v[i].n);
    J *o = need(&c, "bonus_odds"); double a = need(o, "night")->n, d = need(o, "flood")->n, e = need(o, "free")->n; BON[0] = cumu(a / (a + d + e)); BON[1] = cumu((a + d) / (a + d + e)); BON[2] = 0xFFFFFFFFu;
    J *x = need(&c, "extra_spins_by_gates"); for (int i = 0; i < 8; i++) XGATE[i] = i < NEEDG ? 0 : (int)x->v[i - NEEDG < x->c ? i - NEEDG : x->c - 1].n;      /* list starts at gates_needed */
    J *ag = need(&c, "gates_in_a_bonus"); AGAINN = need(ag, "needed")->n; AGAINX = need(ag, "extra_spins")->n;
    J *z = need(&c, "base"), *bo = boost ? need(&c, "boost") : 0; if (boost) COST = need(bo, "cost")->n;
    double gate = need(boost ? bo : z, "gate_per_cell")->n, wild = num(z, "wild_per_cell", 0); weights(need(z, "weights"), w); memcpy(PLAIN, w, sizeof PLAIN); mkctx(&CB, w, wild, gate, num(z, "thick_symbols", 0), num(boost && get(bo, "thick_times") ? bo : z, "thick_times", 1));
    J *q = need(z, "challenger_spin"); J *cw = get(q, "weights"); if (cw) weights(cw, w); CH_T = cumu(need(q, "chance")->n); CH2_T = cumu(num(q, "second_challenger", 0)); mkctx(&CC, w, num(q, "wild_per_cell", wild), gate, num(q, "thick_symbols", 0), num(q, "thick_times", 1)); for (int i = 0; i <= MAXW; i++) cum(need(z, "multiplier_odds"), MODD[M_BASE][i], NMUL);
    J *n = need(&c, "night"); SPINS[M_NIGHT] = need(n, "spins")->n; ROUNDN = need(n, "beaten_for_a_round")->n; ROUNDX = need(n, "extra_spins")->n; MAXR = num(n, "max_rounds", 9); weights(need(n, "weights"), w);
    mkctx(&CN, w, num(n, "wild_per_cell", 0), num(n, "gate_per_cell", 0), num(n, "thick_symbols", 0), num(n, "thick_times", 1)); for (int i = 0; i <= MAXW; i++) { cum(need(n, "multiplier_odds"), MODD[M_NIGHT][i], NMUL); cum(need(n, "challengers_per_spin"), CHN[M_NIGHT][i], 8); }
    for (int g = 0; g < 2; g++) {
        int M = M_FLOOD + g; n = need(&c, MODE[M]); SPINS[M] = need(n, "spins")->n; MAXWILD[M] = need(n, "max_wilds")->n; if (MAXWILD[M] > MAXW) die("max_wilds"); weights(need(n, "weights"), w);
        J *ch = need(n, "challengers_per_spin_by_wilds"), *mo = need(n, "multiplier_odds_by_wilds"), *th = need(n, "thick_times_by_wilds"); int nh = num(n, "thick_symbols", 0);
        for (int i = 0; i <= MAXWILD[M]; i++) { int k = i < ch->c ? i : ch->c - 1; cum(&ch->v[k], CHN[M][i], 8); k = i < mo->c ? i : mo->c - 1; cum(&mo->v[k], MODD[M][i], NMUL); k = i < th->c ? i : th->c - 1; mkctx(&CS[g][i], w, 0, num(n, "gate_per_cell", 0), nh, th->v[k].n); }
    }
}

/* ------------------------------------------------------------------ what is counted */
enum { NT = 18 };
static const i64 TH[NT] = {1, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 250000, 499999, 500000};   /* tenths */
typedef struct {
    u64 spins, winspins, steps, landed, hit1, beaten, used, chspins, chbeatspins, maxsteps, coefN[NPAY][NBAND]; double coef[NPAY][NBAND];
    u64 stephist[16];
} MS;
typedef struct { u64 n, sum; unsigned __int128 sq; u64 cnt[NT], bs[NT]; unsigned __int128 bq[NT]; i64 max; } PS;    /* a payout: rounds, total, squares; the same three for the wins between two marks */
typedef struct { u64 n, nobeat, rounds[16], wilds[MAXW + 1], capped, spins, beaten, start, again, withagain, longest, won; } BS;     /* a bonus */
static u64 HB[50001];                           /* what the bonuses paid, every 0.1x counted (5,000x and more in the last one) */
static MS ms[NMODE]; static PS all, bon[NMODE]; static BS bs[NMODE]; static u64 part[6], gates[8], capped; static int TR, NOBONUS;
INL void put(PS *p, i64 w) { p->n++; if (w) { unsigned __int128 q = (unsigned __int128)w * w; p->sum += w; p->sq += q; if (w > p->max) p->max = w; int i = 0; while (i + 1 < NT && w >= TH[i + 1]) i++; p->cnt[i]++; p->bs[i] += w; p->bq[i] += q; } }

/* ------------------------------------------------------------------ one spin with all its tumbles */
typedef struct { const Thr *t; const u8 *script; int pos, end; } Pool;          /* what falls in: drawn from t, or (tests) a list written by hand, column by column from the left */
typedef struct { i64 win; int steps, beaten; u32 lock; } Res;
static const char CH_[] = "HSWTCJOFK";                                      /* helmet shield sWord trident cup jug hOrn torch(Fire) shacKles */
static void show(const u8 *b, u32 lock) {
    for (int j = 0; j < 5; j++) { printf("   "); for (int i = 0; i < 6; i++) { u8 v = b[i * 5 + j]; char s[8]; if (v < 9) sprintf(s, "%c", CH_[v]); else if (v == GATE) strcpy(s, "#"); else if (v & WILD) sprintf(s, "x%d%s", (int)MULT[v & 31], lock >> (i * 5 + j) & 1 ? "*" : ""); else if (v & CHAL) sprintf(s, "(%d)", v & 7); else strcpy(s, "."); printf("%5s", s); } printf("\n"); }
}
static __m256i scripted(Pool *P, u32 gone) {
    u8 o[32] __attribute__((aligned(32))) = {0}; for (int i = 0; i < 6; i++) for (int j = 0; j < pop(gone >> (5 * i) & 31); j++) { if (P->pos >= P->end) die("test: refill list too short"); o[i * 5 + j] = P->script[P->pos++]; }
    return _mm256_load_si256((void *)o);
}
INL __m256i tumble(__m256i v, __m256i fresh, u32 gone, u32 lock) {          /* everything drops at once: one shuffle of the old board and the new symbols */
    u64 c[6]; for (int i = 0; i < 6; i++) c[i] = FALL[lock >> (5 * i) & 31][gone >> (5 * i) & 31];
    __m256i x = _mm256_set_epi64x(c[4] >> 32 | c[5] << 8, c[3] >> 8 | c[4] << 32, c[1] >> 24 | c[2] << 16 | c[3] << 56, c[0] | c[1] << 40);
    return _mm256_permutex2var_epi8(v, _mm256_add_epi8(x, COL0), fresh);
}
/* ------------------------------------------------------------------ writing a round down as events, exactly as in EVENTS.md */
static int REC, NEV, KC; static i64 RT; static char *JB; static size_t JN, JC;      /* RT: the round so far (tenths). KC: beaten in this round of the tournament */
static void jw(const char *t) { size_t n = strlen(t); if (JN + n + 32 > JC) { JC = JC * 2 + n + 4096; JB = realloc(JB, JC); } memcpy(JB + JN, t, n); JN += n; }
static void ji(i64 v) { char t[24]; int i = 23, neg = v < 0; t[i] = 0; u64 x = neg ? -v : v; do t[--i] = '0' + x % 10; while (x /= 10); if (neg) t[--i] = '-'; jw(t + i); }
static void ev(const char *t) { if (NEV++) jw(","); jw("{\"t\":\""); jw(t); jw("\""); }
static void jat(int c) { jw("["); ji(c / 5); jw(","); ji(c % 5); jw("]"); }
static void jcells(u32 m) { jw("["); for (u32 q = m; q; q &= q - 1) { jat(ctz(q)); if (q & (q - 1)) jw(","); } jw("]"); }
static void jcell(u8 v) { jw("\""); if (v < NPAY) jw(NAME[v]); else if (v == GATE) jw("gate"); else if (v & WILD) { jw("wild"); if (v & 31) ji(MULT[v & 31]); } else { jw("ch"); ji(v & 7); } jw("\""); }
static void jgrid(const u8 *b) { jw(",\"grid\":["); for (int i = 0; i < 6; i++) { jw(i ? ",[" : "["); for (int j = 0; j < 5; j++) { if (j) jw(","); jcell(b[i * 5 + j]); } jw("]"); } jw("]"); }
static void ev_reveal(const char *mode, const u8 *b, int left, int step) { ev("reveal"); jw(",\"mode\":\""); jw(mode); jw("\""); jgrid(b); if (left >= 0) { jw(",\"left\":"); ji(left); } if (step) { jw(",\"step\":"); ji(step); } }
static void ev_win(const u8 *b, u32 kb, const u32 *K, int help, u32 W, i64 step, i64 base, i64 amt) {
    ev("win"); jw(",\"wins\":["); for (u32 q = kb; q; q &= q - 1) { int k = ctz(q), n = pop(K[k]) + help; jw("{\"s\":\""); jw(NAME[k]); jw("\",\"n\":"); ji(n); jw(",\"at\":"); jcells(K[k]); jw(",\"amt\":"); ji(PAY[k][n] * 10); jw(q & (q - 1) ? "}," : "}"); }
    i64 m = 1; jw("],\"wilds\":["); for (u32 q = W; q; q &= q - 1) { int c = ctz(q); jw("{\"at\":"); jat(c); jw(",\"m\":"); ji(b[c] & 31 ? MULT[b[c] & 31] : 0); m *= MULT[b[c] & 31]; jw(q & (q - 1) ? "}," : "}"); }
    RT += amt; jw("],\"base\":"); ji(base * 10); jw(",\"mult\":"); ji(m); jw(",\"step\":"); ji(step); jw(",\"amt\":"); ji(amt * 10); jw(",\"total\":"); ji(RT * 10); jw("}");
}
static void ev_amt(const char *t) { ev(t); jw(",\"amt\":"); ji(RT * 10); jw("}"); }
static void ev_tumble(const u8 *b, u32 gone, u32 lock) {
    ev("tumble"); jgrid(b); jw(",\"from\":["); for (int i = 0; i < 6; i++) { u32 g = gone >> (5 * i) & 31, lk = lock >> (5 * i) & 31; int r = pop(g & ~lk); u64 f = FALL[lk][g]; jw(i ? ",[" : "["); for (int j = 0; j < 5; j++) { int x = f >> (8 * j) & 255; if (j) jw(","); ji(x < 32 ? x : x - 32 - r); } jw("]"); } jw("]}");
}

/* sticky: wilds with a multiplier stay (lock). room: how much may still be won before the cap */
INL Res resolve(u8 *b, Pool *P, const int mode, u32 lock, i64 step, i64 room) {
    const int sticky = mode >= M_FLOOD; Res R = {0, 0, 0, lock}; MS *m = &ms[mode];
    __m256i v = _mm256_load_si256((void *)b);
    for (;;) {
        u32 W = _mm256_test_epi8_mask(v, _mm256_set1_epi8(WILD)) & ALL, K[NPAY], kb = 0; int nw = pop(W); if (nw > WCOUNT) nw = WCOUNT;
        for (int k = 0; k < NPAY; k++) { K[k] = _mm256_cmpeq_epi8_mask(v, _mm256_set1_epi8(k)) & ALL; int n = pop(K[k]); kb |= (u32)(n + nw >= 8 && n) << k; }
        if (likely(!kb)) break;
        i64 mul = step, pay = 0; u32 gone = 0;
        for (u32 w = W; w; w &= w - 1) mul *= MULT[b[ctz(w)] & 31];
        if (mul > 1000000000) mul = 1000000000;
        for (u32 q = kb; q; q &= q - 1) { int k = ctz(q), n = pop(K[k]) + nw; pay += PAY[k][n]; m->coef[k][BAND[n]] += mul; m->coefN[k][BAND[n]]++; gone |= K[k]; }
        pay *= mul; R.win += pay; R.steps++; if (mode == M_BASE) part[mul > 1] += pay;
        for (u32 w = W; w; w &= w - 1) if ((b[ctz(w)] & 31) && !sticky) m->used++;
        if (unlikely(TR)) { printf("  win %d:", R.steps); for (u32 q = kb; q; q &= q - 1) { int k = ctz(q), n = pop(K[k]) + nw; printf(" %s x%d pays %.1f", NAME[k], n, PAY[k][n] / 10.); } printf("  times %lld = %.1f\n", (long long)mul, pay / 10.); }
        if (unlikely(REC)) ev_win(b, kb, K, nw, W, step, pay / mul, R.win > room ? pay - (R.win - room) : pay);
        if (unlikely(R.win >= room)) { if (mode == M_BASE) part[mul > 1] -= R.win - room; R.win = room; if (unlikely(REC)) ev_amt("max"); break; }
        int hc[8], hh[8], nh = 0, bc[8], bm[8], nb = 0;
        u32 C = _mm256_test_epi8_mask(v, _mm256_set1_epi8(CHAL)) & ALL;                                  /* challengers next to a win */
        while (unlikely(C)) {
            int c = ctz(C), h = 0; C &= C - 1;
            for (u32 q = kb; q; q &= q - 1) h += (NB[c] & (K[ctz(q)] | (WILDHIT ? W : 0))) != 0;
            if (!h) continue;
            int hp = (b[c] & 7) - h; if ((b[c] & 7) == HEALTH) m->hit1++;
            if (unlikely(REC) && nh < 8) { hc[nh] = c; hh[nh++] = hp > 0 ? hp : 0; }
            if (hp > 0) { v = _mm256_mask_set1_epi8(v, 1u << c, CHAL + hp); continue; }
            int i = 1 + pick(MODD[mode][sticky ? pop(lock) : 0]); v = _mm256_mask_set1_epi8(v, 1u << c, WILD + i); R.beaten++; m->beaten++; if (sticky) lock |= 1u << c;
            if (unlikely(REC) && nb < 8) { bc[nb] = c; bm[nb++] = MULT[i]; }
            if (unlikely(TR)) printf("  challenger at column %d row %d beaten: wild x%d\n", c / 5 + 1, c % 5 + 1, (int)MULT[i]);
        }
        gone |= sticky ? W & ~lock : W;
        if (unlikely(REC && nh)) {
            ev("hurt"); jw(",\"list\":["); for (int i = 0; i < nh; i++) { jw(i ? ",{\"at\":" : "{\"at\":"); jat(hc[i]); jw(",\"hp\":"); ji(hh[i]); jw("}"); } jw("]}");
            if (nb) { ev("beaten"); jw(",\"list\":["); for (int i = 0; i < nb; i++) { jw(i ? ",{\"at\":" : "{\"at\":"); jat(bc[i]); jw(",\"m\":"); ji(bm[i]); if (mode == M_NIGHT) { KC++; jw(",\"beaten\":"); ji(KC < ROUNDN ? KC : ROUNDN); } jw("}"); } jw("]}"); }
        }
        v = tumble(v, likely(P->t != 0) ? draw(P->t) : scripted(P, gone), gone, lock); _mm256_store_si256((void *)b, v);
        if (unlikely(REC)) ev_tumble(b, gone, lock);
        if (unlikely(TR)) show(b, lock);
    }
    R.lock = lock; m->spins++; m->steps += R.steps; if (R.steps) { m->winspins++; m->stephist[R.steps > 15 ? 15 : R.steps]++; if ((u64)R.steps > m->maxsteps) m->maxsteps = R.steps; } return R;
}
static void place(u8 *b, int n, u32 *busy, int mode) {            /* challengers on free random cells */
    while (n-- > 0) { u32 c; do c = below(NCELL); while (*busy >> c & 1); *busy |= 1u << c; b[c] = CHAL + HEALTH; ms[mode].landed++; }
}
typedef struct { u8 b[32] __attribute__((aligned(32))); } Brd;

/* ------------------------------------------------------------------ the three bonuses. room = most that can still be won */
INL int gatesof(const u8 *b) { return pop(_mm256_cmpeq_epi8_mask(_mm256_load_si256((void *)b), _mm256_set1_epi8(GATE)) & ALL); }
static u32 gatemask(const u8 *b) { return _mm256_cmpeq_epi8_mask(_mm256_load_si256((void *)b), _mm256_set1_epi8(GATE)) & ALL; }
static void ev_more(const u8 *b, int left) { ev("more"); jw(",\"at\":"); jcells(gatemask(b)); jw(",\"add\":"); ji(AGAINX); jw(",\"left\":"); ji(left); jw("}"); }
static __attribute__((noinline)) i64 night(i64 room, int extra) {
    Brd B; BS *s = &bs[M_NIGHT]; int left = SPINS[M_NIGHT] + extra, round = 0, kills = 0, beaten = 0, ag = 0; u64 played = 0; i64 tot = 0; s->n++; s->start += left;
    while (left > 0) {
        left--; s->spins++; played++; int h = CN.n > 1 ? below(CN.n) : 0; Pool P = {&CN.t[h], 0, 0, 0}; _mm256_store_si256((void *)B.b, draw(P.t)); u32 busy = 0; int n = pick(CHN[M_NIGHT][0]); place(B.b, n, &busy, M_NIGHT); if (n) ms[M_NIGHT].chspins++;
        if (TR) { printf(" night spin, %d left, x%d, %d of %d beaten\n", left, round + 1, kills, ROUNDN); show(B.b, 0); }
        if (unlikely(REC)) { ev_reveal("night", B.b, left, round + 1); jw("}"); KC = kills; }
        Res r = resolve(B.b, &P, M_NIGHT, 0, round + 1, room - tot); tot += r.win; beaten += r.beaten; if (tot >= room) { s->capped++; break; }
        if (r.beaten && n) ms[M_NIGHT].chbeatspins++;
        int g = gatesof(B.b); if (g >= AGAINN) { ag++; left += AGAINX; if (TR) printf(" GATES: +%d spins\n", AGAINX); if (unlikely(REC)) ev_more(B.b, left); }
        for (kills += r.beaten; kills >= ROUNDN; ) {
            kills -= ROUNDN; if (round >= MAXR) continue;
            round++; left += ROUNDX; if (TR) printf(" ROUND WON: +%d spins, wins now x%d\n", ROUNDX, round + 1);
            if (unlikely(REC)) { ev("round"); jw(",\"round\":"); ji(round); jw(",\"add\":"); ji(ROUNDX); jw(",\"step\":"); ji(round + 1); jw(",\"left\":"); ji(left); jw(",\"beaten\":"); ji(kills); jw("}"); }
        }
    }
    s->again += ag; s->withagain += ag > 0; if (played > s->longest) s->longest = played; s->won += round;
    s->rounds[round > 15 ? 15 : round]++; s->beaten += beaten; if (!beaten) s->nobeat++; put(&bon[M_NIGHT], tot); return tot;
}
static __attribute__((noinline)) i64 sticky(int M, i64 room, int extra) {
    Brd B; BS *s = &bs[M]; int nw = 0, beaten = 0, mx = MAXWILD[M], ag = 0, left = SPINS[M] + extra; u64 played = 0; u8 cell[MAXW], code[MAXW]; i64 tot = 0; s->n++; s->start += left;
    for (; left > 0; left--) {
        s->spins++; played++; u32 lock = 0;
        u8 was[MAXW]; memcpy(was, cell, sizeof was);
        if (M == M_FLOOD) for (int i = 0; i < nw; i++) { u32 c; do c = below(NCELL); while (lock >> c & 1); cell[i] = c; lock |= 1u << c; }
        else for (int i = 0; i < nw; i++) lock |= 1u << cell[i];
        Ctx *C = &CS[M - M_FLOOD][nw]; int h = C->n > 1 ? below(C->n) : 0; Pool P = {&C->t[h], 0, 0, 0}; _mm256_store_si256((void *)B.b, draw(P.t)); for (int i = 0; i < nw; i++) B.b[cell[i]] = code[i];
        u32 busy = lock; int n = nw < mx ? pick(CHN[M][nw]) : 0; if (n > mx - nw) n = mx - nw; place(B.b, n, &busy, M); if (n) ms[M].chspins++;
        if (TR) { printf(" %s spin, %d left\n", MODE[M], left - 1); show(B.b, lock); }
        if (unlikely(REC)) {
            ev_reveal(MODE[M], B.b, left - 1, 0);
            if (M == M_FLOOD && nw) { jw(",\"float\":["); for (int i = 0; i < nw; i++) { jw(i ? ",{\"from\":" : "{\"from\":"); jat(was[i]); jw(",\"to\":"); jat(cell[i]); jw(",\"m\":"); ji(MULT[code[i] & 31]); jw("}"); } jw("]"); }
            jw("}");
        }
        Res r = resolve(B.b, &P, M, lock, 1, room - tot); tot += r.win; beaten += r.beaten; if (r.beaten && n) ms[M].chbeatspins++;
        for (u32 a = r.lock & ~lock; a; a &= a - 1) { cell[nw] = ctz(a); code[nw++] = B.b[ctz(a)]; }
        if (tot >= room) { s->capped++; break; }
        if (gatesof(B.b) >= AGAINN) { ag++; left += AGAINX; if (TR) printf(" GATES: +%d spins\n", AGAINX); if (unlikely(REC)) ev_more(B.b, left - 1); }
    }
    s->again += ag; s->withagain += ag > 0; if (played > s->longest) s->longest = played;
    s->wilds[nw]++; s->beaten += beaten; if (!beaten) s->nobeat++; put(&bon[M], tot); return tot;
}
static int LK, LS;                                             /* what the last round was: bonus 1-3 (0 none) and the spins it began with */
INL i64 bonus(int k, i64 room, int extra) { return k == 0 ? night(room, extra) : sticky(M_FLOOD + k - 1, room, extra); }

/* ------------------------------------------------------------------ one bought or paid round */
static void ev_fight(u32 at, int k, int spins) { ev("gates"); jw(",\"at\":"); jcells(at); jw(",\"spins\":"); ji(spins); jw("}"); ev("fight"); jw(",\"winner\":\""); jw(MODE[k + 1]); jw("\"}"); ev("enter"); jw(",\"mode\":\""); jw(MODE[k + 1]); jw("\",\"spins\":"); ji(spins); jw("}"); }
static i64 bought(int q) {                                     /* q: 0-2 the bonus, -1 the fight decides. A quiet board with 4 gates in 4 columns comes first; it pays nothing */
    u8 b[32] __attribute__((aligned(32))); int n[NPAY]; double tot = 0; for (int k = 0; k < NPAY; k++) tot += PLAIN[k];
    for (;;) { memset(n, 0, sizeof n); int top = 0; for (int i = 0; i < NCELL; i++) { double x = r01() * tot; int k = 0; while (k < NPAY - 1 && (x -= PLAIN[k]) >= 0) k++; b[i] = k; if (++n[k] > top) top = n[k]; } if (top < 7) break; }
    int col[6] = {0, 1, 2, 3, 4, 5}; u32 at = 0; for (int i = 0; i < NEEDG; i++) { int j = i + below(6 - i), t = col[i]; col[i] = col[j]; col[j] = t; int c = col[i] * 5 + below(5); b[c] = GATE; at |= 1u << c; }
    b[30] = b[31] = 255; int k = q < 0 ? pick(BON) : q; LK = k + 1; LS = SPINS[M_NIGHT + k]; if (REC) { ev_reveal("base", b, -1, 0); jw("}"); ev_fight(at, k, LS); }
    i64 w = bonus(k, CAP, 0); if (REC) ev_amt("total"); return w;
}
INL i64 play(void) {
    Brd B; u64 u = r64(); int ch = (u32)u < CH_T, n = 0; const Ctx *C = ch ? &CC : &CB; int h = C->n > 1 ? below(C->n) : 0; Pool P = {&C->t[h], 0, 0, 0}; _mm256_store_si256((void *)B.b, draw(P.t));
    if (unlikely(ch)) { u32 busy = 0; n = 1 + ((u >> 32) < CH2_T); place(B.b, n, &busy, M_BASE); ms[M_BASE].chspins++; }
    if (unlikely(TR)) { printf(" spin\n"); show(B.b, 0); }
    if (unlikely(REC)) { ev_reveal("base", B.b, -1, 0); jw("}"); }
    Res r = resolve(B.b, &P, M_BASE, 0, 1, CAP); i64 w = r.win; if (unlikely(r.beaten)) ms[M_BASE].chbeatspins++;
    int g = gatesof(B.b); if (g > 7) g = 7; gates[g]++;
    LK = 0; LS = 0;
    if (unlikely(g >= NEEDG) && w < CAP && !NOBONUS) { int k = pick(BON); LK = k + 1; LS = SPINS[M_NIGHT + k] + XGATE[g]; if (unlikely(REC)) ev_fight(gatemask(B.b), k, LS); if (TR) printf(" %d GATES: %s, %d extra spins\n", g, MODE[k + 1], XGATE[g]); i64 x = bonus(k, CAP - w, XGATE[g]); if (unlikely(REC)) ev_amt("total"); HB[x > 50000 ? 50000 : x]++; part[2 + k] += x; w += x; }
    if (w >= CAP) capped++;
    return w;
}

/* ------------------------------------------------------------------ hand-worked boards */
static int code_of(const char *s) { if (!strcmp(s, "#")) return GATE; if (*s == '(') return CHAL + atoi(s + 1); if (*s == 'x') { int v = atoi(s + 1); for (int i = 0; i <= NMULT; i++) if (MULT[i] == v) return WILD + i; die("test: multiplier not in the list"); } const char *p = strchr(CH_, *s); if (!p || s[1]) die("test: unknown symbol"); return p - CH_; }
static void rows(J *r, u8 *b) { if (r->c != 5) die("test: 5 rows"); for (int j = 0; j < 5; j++) { char l[200], *t; snprintf(l, 200, "%s", r->v[j].s); int i = 0; for (t = strtok(l, " "); t; t = strtok(0, " ")) b[i++ * 5 + j] = code_of(t); if (i != 6) die("test: 6 columns"); } }
static int tests(const char *f) {
    J t = jfile(f); int bad = 0;
    for (int q = 0; q < t.c; q++) {
        J *o = &t.v[q], *x = need(o, "expect"); Brd B; memset(&B, 0, sizeof B); B.b[30] = B.b[31] = 255; rows(need(o, "board"), B.b); int mode = 0; for (int i = 0; i < NMODE; i++) if (!strcmp(need(o, "mode")->s, MODE[i])) mode = i;
        u8 pool[512]; int n = 0; J *f_ = get(o, "falls"); if (f_) { char *l = strdup(f_->s); for (char *a = strtok(l, " "); a; a = strtok(0, " ")) pool[n++] = code_of(a); }
        u32 lock = 0; if (mode >= M_FLOOD) for (int i = 0; i < NCELL; i++) if (B.b[i] & WILD) lock |= 1u << i;
        J *mm = get(o, "beaten_becomes"); u32 keep[NMODE][MAXW + 1][NMUL]; memcpy(keep, MODD, sizeof keep); if (mm) for (int i = 0; i <= MAXW; i++) for (int k = 0; k < NMUL; k++) MODD[mode][i][k] = MULT[k + 1] < mm->n ? 0 : 0xFFFFFFFFu;
        if (mm) for (int i = 0; i <= MAXW; i++) for (int k = 0; k < NMUL; k++) if (MULT[k + 1] < mm->n) MODD[mode][i][k] = 0;
        J *pt = get(o, "pay"); int kp[NPAY][NCELL + 1]; memcpy(kp, PAY, sizeof kp); if (pt) for (int k = 0; k < NPAY; k++) { J *l = get(pt, NAME[k]); if (l) for (int c = 8; c <= NCELL; c++) PAY[k][c] = lround(l->v[BAND[c]].n * 10); }
        Pool P = {0, pool, 0, n}; int was = TR; Res r = mode == M_BASE ? resolve(B.b, &P, M_BASE, 0, 1, CAP) : mode == M_NIGHT ? resolve(B.b, &P, M_NIGHT, 0, (i64)num(o, "step", 1), CAP) : mode == M_FLOOD ? resolve(B.b, &P, M_FLOOD, lock, 1, CAP) : resolve(B.b, &P, M_FREE, lock, 1, CAP); TR = was; memcpy(MODD, keep, sizeof keep); memcpy(PAY, kp, sizeof kp);
        int g = 0; for (int i = 0; i < NCELL; i++) g += B.b[i] == GATE; int ok = llround(need(x, "win")->n * 10) == r.win && need(x, "tumbles")->n == r.steps && num(x, "beaten", 0) == r.beaten && num(x, "gates", 0) == g; J *e = get(x, "board"); if (e) { u8 z[30]; rows(e, z); ok &= !memcmp(z, B.b, 30); } if (P.pos != n) ok = 0;
        printf("%s  %-58s win %.1f  tumbles %d  beaten %d  gates %d\n", ok ? "ok  " : "BAD ", need(o, "name")->s, r.win / 10., r.steps, r.beaten, g); if (!ok) { bad++; show(B.b, r.lock); printf("   falls used %d of %d\n", P.pos, n); }
    }
    printf("%d boards, %d wrong\n", t.c, bad); return bad != 0;
}

/* ------------------------------------------------------------------ reports */
static void ps(const char *n, PS *p) {
    printf("\"%s\":{\"n\":%llu,\"sum_tenths\":%llu,\"sq_tenths\":%.17g,\"max\":%.1f,\"at_least\":{", n, (unsigned long long)p->n, (unsigned long long)p->sum, (double)p->sq, p->max / 10.); u64 a[NT + 1]; a[NT] = 0; for (int i = NT - 1; i >= 0; i--) a[i] = a[i + 1] + p->cnt[i];
    for (int i = 0; i < NT; i++) printf("%s\"%g\":%llu", i ? "," : "", TH[i] / 10., (unsigned long long)a[i]);
    printf("},\"sum_from\":{"); for (int i = 0; i < NT; i++) printf("%s\"%g\":%llu", i ? "," : "", TH[i] / 10., (unsigned long long)p->bs[i]);          /* money in wins from this mark up to the next */
    printf("},\"sq_from\":{"); for (int i = 0; i < NT; i++) printf("%s\"%g\":%.17g", i ? "," : "", TH[i] / 10., (double)p->bq[i]); printf("}}");
}
static void report(const char *mode, u64 n, u64 sd, double sec) {
    printf("{\"mode\":\"%s\",\"cost\":%g,\"rounds\":%llu,\"seed\":%llu,\"seconds\":%.1f,\"cap\":%.0f,", mode, COST, (unsigned long long)n, (unsigned long long)sd, sec, CAP / 10.); ps("total", &all);
    printf(",\"capped_rounds\":%llu,\"part_sum_tenths\":{\"plain\":%llu,\"challenger\":%llu,\"night\":%llu,\"flood\":%llu,\"free\":%llu},\"gates\":[", (unsigned long long)capped, (unsigned long long)part[0], (unsigned long long)part[1], (unsigned long long)part[2], (unsigned long long)part[3], (unsigned long long)part[4]); for (int i = 0; i < 8; i++) printf("%s%llu", i ? "," : "", (unsigned long long)gates[i]); printf("]");
    u64 nb = 0; for (int i = 0; i <= 50000; i++) nb += HB[i];
    if (nb) { printf(",\"bonus_quarters\":["); for (int q = 1; q < 4; q++) { u64 a = 0; int i = 0; while (i < 50000 && (a += HB[i]) < (nb * q + 3) / 4) i++; printf("%s%.1f", q > 1 ? "," : "", i / 10.); } printf("]"); }
    for (int i = 1; i < NMODE; i++) if (bon[i].n) { char s[20]; sprintf(s, "pay_%s", MODE[i]); printf(","); ps(s, &bon[i]); }
    for (int i = 0; i < NMODE; i++) if (ms[i].spins) {
        MS *m = &ms[i]; printf(",\"%s\":{\"spins\":%llu,\"winning_spins\":%llu,\"tumbles\":%llu,\"most_tumbles\":%llu,\"challengers\":%llu,\"challengers_hit\":%llu,\"challengers_beaten\":%llu,\"wilds_used\":%llu,\"spins_with_challenger\":%llu,\"spins_with_beaten\":%llu,", MODE[i], (unsigned long long)m->spins, (unsigned long long)m->winspins, (unsigned long long)m->steps, (unsigned long long)m->maxsteps, (unsigned long long)m->landed, (unsigned long long)m->hit1, (unsigned long long)m->beaten, (unsigned long long)m->used, (unsigned long long)m->chspins, (unsigned long long)m->chbeatspins);
        printf("\"tumbles_hist\":["); for (int k = 0; k < 16; k++) printf("%s%llu", k ? "," : "", (unsigned long long)m->stephist[k]);
        printf("],\"coef\":["); for (int k = 0; k < NPAY; k++) { printf("%s[", k ? "," : ""); for (int d = 0; d < NBAND; d++) printf("%s%.17g", d ? "," : "", m->coef[k][d]); printf("]"); }
        printf("],\"wins\":["); for (int k = 0; k < NPAY; k++) { printf("%s[", k ? "," : ""); for (int d = 0; d < NBAND; d++) printf("%s%llu", d ? "," : "", (unsigned long long)m->coefN[k][d]); printf("]"); } printf("]");
        if (i) { BS *b = &bs[i]; printf(",\"bonuses\":%llu,\"nothing_beaten\":%llu,\"capped\":%llu,\"bonus_spins\":%llu,\"beaten\":%llu,\"start_spins\":%llu,\"more_spins\":%llu,\"with_more_spins\":%llu,\"longest\":%llu,\"rounds_sum\":%llu,\"rounds_won\":[", (unsigned long long)b->n, (unsigned long long)b->nobeat, (unsigned long long)b->capped, (unsigned long long)b->spins, (unsigned long long)b->beaten, (unsigned long long)b->start, (unsigned long long)b->again, (unsigned long long)b->withagain, (unsigned long long)b->longest, (unsigned long long)b->won); for (int k = 0; k < 16; k++) printf("%s%llu", k ? "," : "", (unsigned long long)b->rounds[k]); printf("],\"wilds_at_end\":["); for (int k = 0; k <= MAXW; k++) printf("%s%llu", k ? "," : "", (unsigned long long)b->wilds[k]); printf("]"); }
        printf("}");
    }
    printf("}\n");
}
static int cmpi(const void *a, const void *b) { int x = *(int *)a, y = *(int *)b; return (x > y) - (x < y); }

int main(int c, char **v) {
    if (c < 4) { fprintf(stderr, "use: model config.json base|boost|night|flood|free|random|life|test|trace  rounds|file|mode  [seed]\n"); return 2; }
    const char *m = v[2]; load(v[1], !strncmp(m, "boost", 5)); int extra = c > 5 ? atoi(v[5]) : 0; NOBONUS = !strcmp(m, "spins") || !strcmp(m, "boostspins"); u64 sd = c > 4 ? strtoull(v[4], 0, 10) : 1; seed(sd); struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    if (!strcmp(m, "test")) return tests(v[3]);
    if (!strcmp(m, "trace")) { TR = 1; int k = -1; for (int i = 1; i < NMODE; i++) if (!strcmp(v[3], MODE[i])) k = i - 1; i64 w = k < 0 ? play() : bonus(k, CAP, 0); printf("TOTAL %.1f\n", w / 10.); return 0; }
    if (!strcmp(m, "scan") || !strcmp(m, "book")) {      /* every round has a number and can be played again from it. scan: number, pay in tenths, bonus, first spins. book: the round as events */
        if (!strcmp(v[3], "boost")) load(v[1], 1);
        int q = -9, sc = *m == 's'; const char *all_[] = {"base", "boost", "night", "flood", "free", "random"}; for (int i = 0; i < 6; i++) if (!strcmp(v[3], all_[i])) q = i < 2 ? -2 : i < 5 ? i - 2 : -1; if (q == -9) die("scan/book: mode");
        u64 salt = 0; for (const char *p = v[3]; *p; p++) salt = salt * 131 + *p; u32 KEEP[NMODE][MAXW + 1][NMUL], RICH[NMUL]; memcpy(KEEP, MODD, sizeof KEEP); for (int i = 0; i < NMUL; i++) RICH[i] = i < NMULT - 1 ? cumu(.7 * (i + 1) / (NMULT - 1)) : 0xFFFFFFFFu;
        u64 N = sc ? strtod(v[4], 0) : ~0ull, from = sc && c > 5 ? strtoull(v[5], 0, 10) : 0, list = sc && c > 6 ? strtod(v[6], 0) : ~0ull, id = 0, no = 0, over = sc && c > 7 ? strtod(v[7], 0) * 10 : 0; REC = !sc; static char ob[1 << 20]; setvbuf(stdout, ob, _IOFBF, sizeof ob);
        for (u64 i = 0; i < N; i++) {
            if (sc) no = from + i; else if (scanf("%lu %lu", &id, &no) != 2) break;
            int rich = no >> 62 & 1; if (rich) for (int a_ = 0; a_ < NMODE; a_++) for (int k = 0; k <= MAXW; k++) memcpy(MODD[a_][k], RICH, sizeof RICH);     /* rounds number 2^62 and up are played with many big numbers: only used to find real 50,000x rounds */
            seed(salt * 0x9E3779B97F4A7C15ull + no); JN = NEV = 0; RT = 0; i64 w = q == -2 ? play() : bought(q); if (rich) memcpy(MODD, KEEP, sizeof KEEP);
            if (sc) { if (LK || i < list) if ((u64)w >= over) { struct { u64 no; u32 pay; u8 k, s, a, b; } o = {no, w, LK, LS, 0, 0}; fwrite(&o, 16, 1, stdout); } }
            else { ev_amt("end"); if (RT != w) die("book does not add up"); printf("{\"id\":%lu,\"payoutMultiplier\":%ld,\"events\":[", id, w * 10); fwrite(JB, 1, JN, stdout); fputs("]}\n", stdout); }
        }
        fflush(stdout); return 0;
    }
    if (!strcmp(m, "probe")) {       /* probe <mode> <seed> <wilds> <thick symbols> <thick times> <challengers> <rounds>: what one spin is worth with x1 wilds standing */
        if (c < 10) die("probe mode seed wilds thick times challengers rounds");
        J cf = jfile(v[1]); double w[NPAY]; weights(need(need(&cf, v[3]), "weights"), w); int nw = atoi(v[5]), nh = atoi(v[6]), nc = atoi(v[8]); u64 N = strtod(v[9], 0), sum = 0, win = 0, st = 0, bt = 0;
        Ctx C; mkctx(&C, w, 0, 0, nh, atof(v[7])); MULT[1] = 1; memset(MODD[M_FREE], 255, sizeof MODD[M_FREE]);
        for (u64 i = 0; i < N; i++) {
            Brd B; int h = C.n > 1 ? below(C.n) : 0; Pool P = {&C.t[h], 0, 0, 0}; _mm256_store_si256((void *)B.b, draw(P.t)); u32 lock = 0;
            for (int q = 0; q < nw; q++) { u32 x; do x = below(NCELL); while (lock >> x & 1); lock |= 1u << x; B.b[x] = WILD; }
            u32 busy = lock; place(B.b, nc, &busy, M_FREE); Res r = resolve(B.b, &P, M_FREE, lock, 1, CAP); sum += r.win; win += r.steps > 0; st += r.steps; bt += r.beaten;
        }
        printf("%-6s wilds %d  thick %d x%-4s chal %d | win 1 in %.2f  tumbles/spin %.2f  pays %.3fx a spin  beaten %.3f a spin\n", v[3], nw, nh, v[7], nc, N / (double)win, st / (double)N, sum / 10. / N, bt / (double)N); return 0;
    }
    u64 n = strtod(v[3], 0);
    if (!strcmp(m, "life")) {        /* a player brings 100 bets and plays 1 a spin: after how many spins is it gone? */
        int L = 10000, *o = malloc(n * sizeof(int)); u64 up = 0, alive[4] = {0}; for (u64 i = 0; i < n; i++) { i64 bal = 1000; int s = 0, top = 0; while (bal >= 10 && s < L) { bal += play() - 10; s++; if (bal >= 2000) top = 1; } o[i] = s; up += top; alive[0] += s >= 200; alive[1] += s >= 500; alive[2] += s >= 1000; alive[3] += s >= 2000; }
        qsort(o, n, sizeof(int), cmpi); printf("{\"mode\":\"life\",\"players\":%llu,\"seed\":%llu,\"bring\":100,\"limit\":%d,\"p10\":%d,\"p25\":%d,\"median\":%d,\"p75\":%d,\"p90\":%d,\"doubled\":%.6f,\"alive200\":%.6f,\"alive500\":%.6f,\"alive1000\":%.6f,\"alive2000\":%.6f}\n", (unsigned long long)n, (unsigned long long)sd, L, o[n / 10], o[n / 4], o[n / 2], o[n * 3 / 4], o[n * 9 / 10], up / (double)n, alive[0] / (double)n, alive[1] / (double)n, alive[2] / (double)n, alive[3] / (double)n); return 0;
    }
    if (!strcmp(m, "base") || !strcmp(m, "boost") || NOBONUS) for (u64 i = 0; i < n; i++) put(&all, play());
    else { int k = -1; for (int i = 1; i < NMODE; i++) if (!strcmp(m, MODE[i])) k = i - 1; if (k < 0 && strcmp(m, "random")) die("unknown mode"); for (u64 i = 0; i < n; i++) { int q = k < 0 ? pick(BON) : k; i64 w = bonus(q, CAP, extra); part[2 + q] += w; HB[w > 50000 ? 50000 : w]++; if (w >= CAP) capped++; put(&all, w); } }
    clock_gettime(CLOCK_MONOTONIC, &b); report(m, n, sd, b.tv_sec - a.tv_sec + 1e-9 * (b.tv_nsec - a.tv_nsec)); return 0;
}
