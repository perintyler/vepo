#ifndef SPANS_H_
#define SPANS_H_
#include <stdint.h>
extern unsigned rejects;
extern unsigned lf[2049],joined,segments;
static inline unsigned start_of(uint64_t a){return (unsigned)(a>>32);}
static inline unsigned end_of(uint64_t a){return (unsigned)a;}
static inline uint64_t span_of(unsigned l,unsigned h){
    if(h>2048 || l>h){rejects|=8;return 0;}
    return l==h?0:((uint64_t)l<<32)|h;
}
static inline unsigned weight(uint64_t a){return lf[end_of(a)]-lf[start_of(a)];}
static inline unsigned width_of(uint64_t a){return end_of(a)-start_of(a);}
static inline uint64_t concat(uint64_t a,uint64_t b){
    if(!a || !b)return a|b;
    extern int may_defer,collision;
    if(end_of(a)!=start_of(b)){
        if(may_defer)collision=1;else rejects|=4;
        return a;
    }
    return span_of(start_of(a),end_of(b));
}
static inline uint64_t erase_edge(uint64_t a,uint64_t b){
    if(!b)return a;
    if(start_of(a)==start_of(b))return span_of(end_of(b),end_of(a));
    if(end_of(a)==end_of(b))return span_of(start_of(a),start_of(b));
    rejects|=8;
    return 0;
}
#endif
