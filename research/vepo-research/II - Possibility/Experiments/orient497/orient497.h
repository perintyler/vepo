#define COUNT(a) (sizeof(a)/sizeof((a)[0]))
typedef struct {
    uint32_t score[COUNT(rootpos)];
    unsigned char flags[COUNT(updates)-1];
    unsigned char missing[COUNT(degree)];
} State;
size_t size_state(void) {return sizeof(State);}
void init(State *s) {
    memset(s,0,sizeof(State));
    for (unsigned j=0;j<COUNT(rootpos);j++) s->score[j]=initcost[j];
    for (unsigned i=0;i<COUNT(degree);i++) s->missing[i]=degree[i];
}
int touches(State *s,unsigned b) {
    int work=0;
    if (b>=COUNT(updates)-1) return -1;
    unsigned on=(s->flags[b]^=1)^orientation[b];
    for (unsigned k=updates[b];k<updates[b+1];k++) {
        unsigned i=product[k], old=s->missing[i];
        s->missing[i]=(unsigned char)(on ? old-1 : old+1);
        if (old && s->missing[i]) continue;
        for (unsigned t=fan[i];t<fan[i+1];t++) {
            work++;
            uint32_t d=change[t]>>1;
            if ((change[t]&1)==on) d=0u-d;
            s->score[owner[t]]+=d;
        }
    }
    return work;
}
int toggle(State *s,unsigned b) {return touches(s,b)<0?-1:0;}
uint32_t score_at(const State *s,unsigned j) {return s->score[j];}
static int holds(const State *s,unsigned c) {
    if (!c) return 1;
    for (unsigned k=clause[c-1];k<clause[c];k++) {
        unsigned u=literal[k];
        if (s->flags[u>>1]==(u&1)) return 1;
    }
    return 0;
}
static int live(const State *s,size_t n) {
    return n<COUNT(alive) && roots[n]<roots[n+1] && holds(s,alive[n]);
}
static unsigned best(const State *s,unsigned n) {
    unsigned j=roots[n];
    for (unsigned i=j+1;i<roots[n+1];i++) if (s->score[i]<s->score[j]) j=i;
    return j;
}
int selected(const State *s,unsigned n) {return live(s,n)?(int)rootpos[best(s,n)]:-1;}
uint32_t weighted(const State *s,unsigned n) {return live(s,n)?s->score[best(s,n)]:0;}
int measured(const State *s, const unsigned char *x, size_t n, unsigned *steps) {
    *steps=0;
    if (!live(s,n)) return 0;
    unsigned j=best(s,n), r=rootpos[j], b=x[r], i=first[j], q;
    while (i<first[j+1] && label[i]!=b) i++;
    if (i==first[j+1]) return 2;
    q=program[i];
    while (q>=COUNT(pos)) { unsigned t=q-COUNT(pos); q=s->flags[flag[t]]?hi[t]:lo[t]; }
    uint16_t keys[LIMIT];
    unsigned base=firstword[n], w=textbase[n], len=0;
#if POST
    for (unsigned k=posting[i]; k<posting[i+1]; k++) {
        unsigned u=member[k];
        (*steps)++;
        if (holds(s,guard[base+u])) keys[len++]=(uint16_t)u;
    }
#else
    for (unsigned u=0; u<firstword[n+1]-base; u++) {
        (*steps)++;
        if (text[w+u*n+r]==b && holds(s,guard[base+u])) keys[len++]=(uint16_t)u;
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
