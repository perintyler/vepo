/* Appended to the generated arrays. A caller owns one State per dictionary. */
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))

typedef struct {
    uint32_t score[COUNT(rootpos)];
    uint16_t bucket[COUNT(label)], chosen[COUNT(mass)], live[COUNT(mass)];
    uint16_t raw[COUNT(stride)];
    unsigned char flags[COUNT(updates)-1];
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
    s->flags[flag]^=1;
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
static int enabled(const State *s, unsigned id) {
    unsigned c=guard[id];
    if (!c) return 1;
    for (unsigned k=clause[c-1]; k<clause[c]; k++) {
        unsigned u=literal[k];
        if (s->flags[u>>1]==(u&1)) return 1;
    }
    return 0;
}

int measured(const State *s, const unsigned char *x, size_t n, unsigned *steps) {
    *steps=0;
    if (n >= COUNT(mass) || !s->live[n]) return 0;
    unsigned j=s->chosen[n], r=rootpos[j], b=x[r], i=first[j], q;
    while (i<first[j+1] && label[i]!=b) i++;
    if (i==first[j+1] || !(q=program[start[i]+s->bucket[i]])) return 2;
    uint16_t keys[LIMIT];
    unsigned base=firstword[n], w=textbase[n], len=0;
#if POST
    for (unsigned k=posting[i]; k<posting[i+1]; k++) {
        unsigned u=member[k];
        (*steps)++;
        if (enabled(s,base+u)) keys[len++]=(uint16_t)u;
    }
#else
    for (unsigned u=0; u<firstword[n+1]-base; u++) {
        (*steps)++;
        if (text[w+u*n+r]==b && enabled(s,base+u)) keys[len++]=(uint16_t)u;
    }
#endif
    uint64_t seen[2]={0,0};
    unsigned cursor=0, used=1;
    seen[r>>6] |= UINT64_C(1)<<(r&63);
    while (len && used<n) {
        if (q>1) r=pos[q];
        else {
            while (seen[cursor>>6] & (UINT64_C(1)<<(cursor&63))) cursor++;
            r=cursor;
        }
        seen[r>>6] |= UINT64_C(1)<<(r&63);
        b=x[r];
        used++;
        unsigned prev=q;
        q=1;
        for (unsigned h=offset[prev]; h<offset[prev+1]; h++)
            if (testbyte[h]==b) {q=nextid[h];break;}
        unsigned keep=0;
        *steps+=len;
        for (unsigned h=0; h<len; h++) {
            unsigned u=keys[h];
            if (text[w+u*n+r]==b) keys[keep++]=(uint16_t)u;
        }
        len=keep;
    }
    return (int)(2*used+(len!=0));
}
int lookup(const State *s, const unsigned char *x, size_t n) {
    unsigned steps;
    return measured(s,x,n,&steps);
}
#undef COUNT
