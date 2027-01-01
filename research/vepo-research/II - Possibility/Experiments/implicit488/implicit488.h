/* Appended to the generated arrays. A caller owns one State per dictionary. */
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))

typedef struct {
    uint32_t score[COUNT(rootpos)];
    uint16_t bucket[COUNT(label)], chosen[COUNT(mass)], live[COUNT(mass)];
    uint16_t raw[COUNT(stride)];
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
    for (unsigned n=0; n<COUNT(mass); n++) {
        for (unsigned j=roots[n]; j<roots[n+1]; j++) {
            uint32_t z=mass[n];
            for (unsigned i=first[j]; i<first[j+1]; i++) {
                z+=cost[start[i]];
                if (j==roots[n] && program[start[i]]) s->live[n]++;
            }
            s->score[j]=z;
        }
        best(s,n);
    }
}

int toggle(State *s, unsigned flag) {
    if (flag>=COUNT(updates)-1) return -1;
    uint8_t dirty[COUNT(mass)]={0};
    for (unsigned k=updates[flag]; k<updates[flag+1]; k++) {
        unsigned i=dest[k], j=owner[k], n=lengths[k], a=digit[k];
        unsigned old=s->bucket[i], entry=start[i]+old;
        s->score[j]-=cost[entry];
        if (j==roots[n] && program[entry]) s->live[n]--;
        if (a) {
            unsigned u=s->raw[a], v=u^flipbit[k];
            int delta=(int)remap[base[a]+v]-(int)remap[base[a]+u];
            s->raw[a]=(uint16_t)v;
            s->bucket[i]=(uint16_t)((int)old+(int)stride[a]*delta);
        } else {
            s->bucket[i]=(uint16_t)(old^flipbit[k]);
        }
        entry=start[i]+s->bucket[i];
        if (j==roots[n] && program[entry]) s->live[n]++;
        s->score[j]+=cost[entry];
        dirty[n]=1;
    }
    for (unsigned n=0;n<COUNT(mass);n++) if (dirty[n]) best(s,n);
    return 0;
}

int selected(const State *s, unsigned n) {
    if (n >= COUNT(mass) || !s->live[n]) return -1;
    return rootpos[s->chosen[n]];
}

uint32_t weighted(const State *s, unsigned n) {
    if (n >= COUNT(mass) || !s->live[n]) return 0;
    return s->score[s->chosen[n]];
}

/* Return twice the number of input byte probes plus the membership bit. */
int lookup(const State *s, const unsigned char *x, size_t n) {
    if (n >= COUNT(mass) || !s->live[n]) return 0;
    unsigned j = s->chosen[n], used = 1, q = 0;
    uint64_t seen[2] = {0,0};
    unsigned r=rootpos[j];
    seen[r>>6] |= UINT64_C(1) << (r&63);
    unsigned char c = x[r];
    for (unsigned i = first[j]; i < first[j+1]; i++) {
        if (label[i] == c) {
            q = program[start[i] + s->bucket[i]];
            break;
        }
    }
    while (q > 1 && q < COUNT(pos)) {
        r=pos[q];
        seen[r>>6] |= UINT64_C(1) << (r&63);
        c = x[r];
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
        while (sequence[o]) {
            unsigned i=sequence[o++]-1;
            seen[i>>6] |= UINT64_C(1) << (i&63);
            used++;
            if (x[i] != text[w+i]) return (int)(2*used);
        }
        for (unsigned i=0; i<n; i++) {
            if (seen[i>>6] & (UINT64_C(1) << (i&63))) continue;
            used++;
            if (x[i] != text[w+i]) return (int)(2 * used);
        }
        q = 1;
    }
    return (int)(2 * used + q);
}
#undef COUNT
