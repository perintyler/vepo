/* Appended to the generated arrays. A caller owns one State per dictionary. */
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))

typedef struct {
    uint32_t score[COUNT(rootpos)];
    uint16_t bucket[COUNT(label)], chosen[COUNT(fixed)], live[COUNT(fixed)];
    uint8_t on[COUNT(lengths)];
} State;

size_t size_state(void) { return sizeof(State); }

static void best(State *s, unsigned n) {
    unsigned j = roots[n];
    for (unsigned i = j + 1; i < roots[n+1]; i++)
        if (s->score[i] < s->score[j]) j = i;
    s->chosen[n] = (uint16_t)j;
}

void init(State *s) {
    memset(s, 0, sizeof(*s));
    for (unsigned n = 0; n < COUNT(fixed); n++) {
        s->live[n] = fixed[n];
        for (unsigned j = roots[n]; j < roots[n+1]; j++) {
            uint32_t z = mass[n];
            for (unsigned i = first[j]; i < first[j+1]; i++) z += cost[start[i]];
            s->score[j] = z;
        }
        best(s, n);
    }
}

int toggle(State *s, unsigned flag) {
    if (flag >= COUNT(lengths)) return -1;
    unsigned n = lengths[flag], k = updates[flag];
    if (s->on[flag]) s->live[n]--;
    else s->live[n]++;
    s->on[flag] ^= 1;
    /* Exactly one byte class changes at every retained position. */
    for (unsigned j = roots[n]; j < roots[n+1]; j++, k++) {
        unsigned i = (uint32_t)change[k] >> 16;
        s->score[j] -= cost[start[i] + s->bucket[i]];
        s->bucket[i] ^= (uint16_t)change[k];
        s->score[j] += cost[start[i] + s->bucket[i]];
    }
    best(s, n);
    return 0;
}

int selected(const State *s, unsigned n) {
    if (n >= COUNT(fixed) || !s->live[n]) return -1;
    return rootpos[s->chosen[n]];
}

uint32_t weighted(const State *s, unsigned n) {
    if (n >= COUNT(fixed) || !s->live[n]) return 0;
    return s->score[s->chosen[n]];
}

/* Return twice the number of input byte probes plus the membership bit. */
int lookup(const State *s, const unsigned char *x, size_t n) {
    if (n >= COUNT(fixed) || !s->live[n]) return 0;
    unsigned j = s->chosen[n], used = 1, q = 0;
    unsigned char c = x[rootpos[j]];
    for (unsigned i = first[j]; i < first[j+1]; i++) {
        if (label[i] == c) {
            q = program[start[i] + s->bucket[i]];
            break;
        }
    }
    while (q > 1 && q < COUNT(pos)) {
        c = x[pos[q]];
        used++;
        unsigned old = q;
        q = 0;
        for (unsigned i = offset[old]; i < offset[old+1]; i++) {
            if (testbyte[i] == c) {
                q = nextid[i];
                break;
            }
        }
    }
    if (q >= COUNT(pos)) {
        unsigned tail = q - COUNT(pos), w = textoff[tail], o = probeoff[tail];
        while (used < n) {
            unsigned i = sequence[o++];
            used++;
            if (x[i] != text[w+i]) return (int)(2 * used);
        }
        q = 1;
    }
    return (int)(2 * used + q);
}
#undef COUNT
