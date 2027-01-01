extern unsigned width_k,ref_k,L,H,forced,detail,intervened,checks;
extern int active_run;
static inline int slope(Score a){
    if((a.low && a.low!=span_of(0,width_k)) || (a.high && a.high!=span_of(0,width_k))) rejects|=131072;
    return 30*((a.low!=0)+(a.high!=0));
}
static inline bool answer(int64_t x,int kind){
    ++checks;
    return kind==0? x==0:kind<0? x<0:kind==1?x<=0:x>0;
}
// Evaluate distance from the original reference, after shifting any threshold.
static inline bool constrain(int64_t at,int64_t delta,int kind){
    bool r=answer(at,kind);
    if(detail)fprintf(stderr,"test %u %d %lld %lld %d %u %u\n",comparisons,kind,(long long)at,(long long)delta,r,L,H);
    if(forced==comparisons){
        ++intervened;
        rejects|=1048576;
        return !r;
    }
    if(!delta)return r;
    ++variable;
    if(kind==0){
        if(!at)L=H=ref_k;
        else if(at%delta==0){
            int64_t where=(int64_t)ref_k-at/delta;
            if(where>=L && where<ref_k)L=(unsigned)where+1;
            if(where<=H && where>ref_k)H=(unsigned)where-1;
        }
        return r;
    }
    if(answer(at+delta*((int64_t)L-ref_k),kind)!=r){
        unsigned x=L,y=ref_k;
        while(x+1<y){
            unsigned m=(x+y)/2;
            if(answer(at+delta*((int64_t)m-ref_k),kind)==r)y=m;else x=m;
        }
        L=y;
    }
    if(answer(at+delta*((int64_t)H-ref_k),kind)!=r){
        unsigned x=ref_k,y=H;
        while(x+1<y){
            unsigned m=(x+y)/2;
            if(answer(at+delta*((int64_t)m-ref_k),kind)==r)x=m;else y=m;
        }
        H=x;
    }
    return r;
}
static inline bool cmp_score(Score a, Score b, int relation){
    ++comparisons;tick();
    int x=slope(a),y=slope(b);
    return constrain((int64_t)a.v-b.v,x-y,relation);
}
static inline bool higher(Score a,Score b,unsigned nodes,unsigned bound){
    tick();++comparisons;
    unsigned factor=nodes+1;
    int64_t at=(int64_t)a.v-b.v;
    int x=slope(a),y=slope(b);
    int64_t delta=x-y,p=at+delta*((int64_t)L-ref_k),q=at+delta*((int64_t)H-ref_k);
    if(!factor || p<0 || q<0 || p>UINT_MAX/factor || q>UINT_MAX/factor){
        rejects|=2048;
        return (a.v-b.v)*factor>bound;
    }
    return constrain(at*factor-bound,delta*factor,2);
}
#endif
