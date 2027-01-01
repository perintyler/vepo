/* The caller owns one State per independent file assignment. */
#define ARRAY_LEN(a) (sizeof(a) / sizeof((a)[0]))
typedef struct {
    uint32_t score[ARRAY_LEN(rootpos)];
    unsigned char flags[ARRAY_LEN(updates) - 1];
    unsigned char missing[ARRAY_LEN(degree)];
} State;

size_t size_state(void) { return sizeof(State); }

void init(State *s) {
    memset(s, 0, sizeof(State));
    for (unsigned j = 0; j < ARRAY_LEN(rootpos); j++) s->score[j] = initcost[j];
    for (unsigned i = 0; i < ARRAY_LEN(degree); i++) s->missing[i] = degree[i];
}

/* Return the number of signed changes applied, or -1 for an invalid file. */
int touches(State *s, unsigned b) {
    if (b >= ARRAY_LEN(updates) - 1) return -1;
    int work = 0;
    s->flags[b] ^= 1;
    unsigned on = s->flags[b] ^ orientation[b];
    for (unsigned k = updates[b]; k < updates[b+1]; k++) {
        unsigned i = product[k], old = s->missing[i];
        s->missing[i] = (unsigned char)(on ? old - 1 : old + 1);
        if (old && s->missing[i]) continue;
        for (unsigned t = fan[i]; t < fan[i+1]; t++) {
            /* Low bit is sign. Intermediate sums wrap modulo 2^32. */
            uint32_t d = change[t] >> 1;
            if ((change[t] & 1) == on) d = 0u - d;
            s->score[owner[t]] += d;
            work++;
        }
    }
    return work;
}

int toggle(State *s, unsigned b) { return touches(s, b) < 0 ? -1 : 0; }

uint32_t score_at(const State *s, unsigned j) {
    return j < ARRAY_LEN(rootpos) ? s->score[j] : 0;
}

/* Guards and continuation choices use the physical file bits. */
#include "file_guard.h.in"
static unsigned best(const State *s, unsigned n) {
    unsigned j = roots[n];
    for (unsigned i = j + 1; i < roots[n+1]; i++)
        if (s->score[i] < s->score[j]) j = i;
    return j;
}

int selected(const State *s, unsigned n) {
    return live(s, n) ? (int)rootpos[best(s, n)] : -1;
}

uint32_t weighted(const State *s, unsigned n) {
    return live(s, n) ? s->score[best(s, n)] : 0;
}

#include "file_lookup.h.in"
