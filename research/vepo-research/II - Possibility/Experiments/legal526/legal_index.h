#define TAG 32768u
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
typedef struct {
    uint16_t root[COUNT(length_root)];
} State;

static unsigned flag(const unsigned char *mask, unsigned j) {
    return (mask[j / 8] >> (j % 8)) & 1u;
}

static int admitted(const unsigned char *mask) {
    if (mask[18] & 128u) return 0;
    for (unsigned i = 0; i < COUNT(representative); i++)
        if (flag(mask, i) != flag(mask, representative[i])) return 0;
    for (unsigned i = 0; i < COUNT(fixed_mask); i += 19) {
        unsigned j = 0;
        while (j < 19 && (mask[j] & fixed_mask[i+j]) == required_mask[i+j]) j++;
        if (j == 19) return 1;
    }
    return 0;
}

static unsigned walk(unsigned q, const unsigned char *mask) {
    while (q < TAG)
        q = successor[2*q + flag(mask, variable[q])];
    return q - TAG;
}

unsigned advice(const unsigned char *mask) {
    unsigned a = walk(message_root[0], mask);
    unsigned b = walk(message_root[1], mask);
    unsigned c = walk(message_root[2], mask);
    return a + 2*b + 6*c;
}

static unsigned decode(unsigned n, unsigned index, unsigned message) {
    unsigned k = program_base[index];
    if (program_base[index+1] - k > 1)
        k += n == 7 ? message % 2 : n == 10 ? message / 2 % 3 : message / 6;
    return program[k];
}

size_t size_state(void) { return sizeof(State); }

int configure(State *s, const unsigned char *mask) {
    if (!admitted(mask)) return -1;
    unsigned message = advice(mask);
    for (unsigned n = 0; n < COUNT(length_root); n++)
        s->root[n] = (uint16_t)decode(n, walk(length_root[n], mask), message);
    return 0;
}

int lookup(const State *s, const unsigned char *word, size_t n) {
    if (n >= COUNT(length_root)) return 0;
    unsigned q = s->root[n], cost = 0;
    uint64_t used[2] = {0, 0};
    while (q > WORD_COUNT) {
        unsigned k = q - WORD_COUNT - 1;
        unsigned j = position[k];
        used[j/64] |= UINT64_C(1) << (j%64);
        unsigned x = word[j];
        cost++;
        unsigned i = edge_base[k], end = edge_base[k+1];
        while (i < end && symbol[i] < x) i++;
        if (i == end || symbol[i] != x) return (int)(2*cost);
        q = destination[i];
    }
    if (!q) return 0;
    unsigned start = offset[q-1];
    for (unsigned j = 0; j < n; j++) {
        if ((used[j/64] >> (j%64)) & 1u) continue;
        cost++;
        if (word[j] != spelling[start+j]) return (int)(2*cost);
    }
    return (int)(2*cost+1);
}
