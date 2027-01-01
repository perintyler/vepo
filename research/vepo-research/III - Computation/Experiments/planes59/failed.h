#ifndef SHADOW_COSTS_H_
#define SHADOW_COSTS_H_
#include <assert.h>
#include <stdint.h>
#include <limits.h>
#include <stdbool.h>
#include <tree_sitter/api.h>
_Static_assert(UINT_MAX==UINT32_MAX,"32-bit scores");
typedef struct {unsigned v; uint64_t low,high;} Score;
extern uint64_t original;
extern unsigned rejects,charges,ops,ops_total,comparisons,variable,depends;
static inline void tick(void){assert(++ops_total<=500000);++ops;}
static inline Score flat(unsigned v){return (Score){.v=v};}
static inline Score checked_constant(uint64_t c){
    if(c>UINT_MAX)rejects|=2048;
    return flat((unsigned)c);
}
static inline int mass(Score a,uint64_t mask){
    return 30*(__builtin_popcountll(a.low&mask)+2*__builtin_popcountll(a.high&mask));
}
static inline void extrema(Score a,Score b,int64_t *lo,int64_t *hi){
    uint64_t greater=(a.high&~b.high)|(~(a.high^b.high)&a.low&~b.low);
    uint64_t pos=greater^original;
    int64_t base=(int64_t)a.v-b.v;
    *lo=base+mass(a,~pos)-mass(b,~pos);
    *hi=base+mass(a,pos)-mass(b,pos);
}
static inline Score safe(Score a,int64_t base){
    int64_t lo=base-mass(a,original),hi=base+mass(a,~original);
    if(lo<0 || hi>UINT_MAX){
        rejects|=2048;
        return flat(a.v);
    }
    return a;
}
static inline Score plus_score(Score a,Score b){
    tick();
    int64_t value=(int64_t)a.v+b.v;
    a.v+=b.v;
    uint64_t carry=a.low&b.low;
    if((a.high&b.high)|(carry&(a.high|b.high)))rejects|=65536;
    a.low^=b.low;
    a.high^=b.high^carry;
    return safe(a,value);
}
static inline Score line_score(TSPoint a, TSPoint b){
    ++charges;tick();
    Score s=flat((a.row-b.row)*30u);
    if(a.active!=b.active)depends++;
    if(b.active&~a.active)rejects|=131072;
    s.low=a.active&~b.active;
    return safe(s,((int64_t)a.row-b.row)*30);
}
static inline bool cmp_score(Score a, Score b, int relation){
    ++comparisons;tick();
    int64_t base=(int64_t)a.v-b.v,lo=base,hi=base;
    extrema(a,b,&lo,&hi);
    if(lo!=hi)++variable;
    if(relation==0){
        if(lo<=0 && hi>=0 && lo!=hi)rejects|=4096;
        return base==0;
    }
    if(relation<0){
        if(lo<0 && hi>=0)rejects|=8192;
        return base<0;
    }
    if(lo<=0 && hi>0)rejects|=16384;
    return base<=0;
}
static inline bool higher(Score a,Score b,unsigned nodes,unsigned bound){
    tick();++comparisons;
    unsigned factor=nodes+1;
    int64_t lo=(int64_t)a.v-b.v,hi=lo;
    for(int i=0;i<64;++i){
        int64_t d=a.d[i]-b.d[i];
        if(d<0)lo+=d;else hi+=d;
    }
    if(lo!=hi)++variable;
    if(!factor || lo<0 || hi>UINT_MAX/factor)rejects|=2048;
    else if(lo*factor<=bound && hi*factor>bound)rejects|=32768;
    return (a.v-b.v)*factor>bound;
}
#endif
