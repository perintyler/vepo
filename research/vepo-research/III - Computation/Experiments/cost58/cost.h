#ifndef SHADOW_COSTS_H_
#define SHADOW_COSTS_H_
#include <assert.h>
#include <stdint.h>
#include <limits.h>
#include <stdbool.h>
#include <tree_sitter/api.h>
_Static_assert(UINT_MAX==UINT32_MAX,"32-bit scores");
typedef struct {unsigned v; int64_t d[64];} Score;
extern uint64_t original;
extern unsigned rejects,charges,ops,ops_total,comparisons,variable,depends;
static inline void tick(void){assert(++ops_total<=500000);++ops;}
static inline Score flat(unsigned v){return (Score){.v=v};}
static inline Score checked_constant(uint64_t c){
    if(c>UINT_MAX)rejects|=2048;
    return flat((unsigned)c);
}
static inline Score safe(Score a,int64_t base){
    int64_t lo=base,hi=base;
    for(int i=0;i<64;i++){
        if(a.d[i]<0)lo+=a.d[i];else hi+=a.d[i];
    }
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
    for(int i=0;i<64;++i)a.d[i]+=b.d[i];
    return safe(a,value);
}
static inline Score line_score(TSPoint a, TSPoint b){
    ++charges;tick();
    Score s=flat((a.row-b.row)*30u);
    if(a.active!=b.active)depends++;
    for(int i=0;i<64;++i){
        int x=(a.active>>i)&1,y=(b.active>>i)&1;
        s.d[i]=(x-y)*((original>>i)&1?-30:30);
    }
    return safe(s,((int64_t)a.row-b.row)*30);
}
static inline bool cmp_score(Score a, Score b, int relation){
    ++comparisons;tick();
    int64_t base=(int64_t)a.v-b.v,lo=base,hi=base;
    for(int i=0;i<64;i++){
        int64_t d=a.d[i]-b.d[i];
        if(d<0)lo+=d;else hi+=d;
    }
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
