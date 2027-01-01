#define ARRAY_LEN(a) (sizeof(a)/sizeof((a)[0]))
typedef struct {
    unsigned char flags[(FILE_COUNT + 7) / 8], budget;
} State;

size_t size_state(void) { return sizeof(State); }

void init(State *s) { memset(s, 0, sizeof(State)); }

int toggle(State *s, unsigned k) {
    if (k >= FILE_COUNT) return -1;
    s->flags[k >> 3] ^= (unsigned char)(1u << (k & 7));
    return 0;
}

int select_budget(State *s, unsigned k) {
    if (k > FILE_COUNT) return -1;
    s->budget = (unsigned char)k;
    return 0;
}

static unsigned bit_at(const State *s, unsigned k) {
    return (s->flags[k >> 3] >> (k & 7)) & 1u;
}

static unsigned best(const State *s, unsigned n) {
    unsigned j = roots[n];
    while (j+1 < roots[n+1] && start[j+1] <= s->budget) j++;
    return branch[j] + (feature[j] != FILE_COUNT && bit_at(s, feature[j]));
}

#include "file_guard.h.in"
int selected(const State *s, unsigned n) {
    return live(s, n) ? (int)rootpos[best(s, n)] : -1;
}

#include "file_lookup.h.in"
