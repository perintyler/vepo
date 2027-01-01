extern unsigned cut,all_slots;
static inline int vector_score(Score q,int side){
    int count=0;
    uint64_t spans[2]={q.low,q.high};
    for(int i=0;i<2;i++)if(spans[i]){
        unsigned l=start_of(spans[i]),r=end_of(spans[i]);
        if(l!=0 && l!=cut)rejects|=131072;
        if(r!=cut && r!=all_slots)rejects|=131072;
        count+=side?r==all_slots:l==0;
    }
    return 30*count;
}
static inline bool record_decision(Score a, Score b,int kind,unsigned f,unsigned bound){
    ++comparisons;tick();
    int64_t x=vector_score(a,0)-vector_score(b,0);
    int64_t y=vector_score(a,1)-vector_score(b,1);
    int64_t base=(int64_t)a.v-b.v;
    bool answer;
    if(kind==2){
        // higher is called only after cmp_score has proved b < a.
        assert(base>0);
        int64_t lo,hi;
        extrema(a,b,&lo,&hi);
        if(!f || hi>UINT_MAX/f){
            rejects|=2048;
            return (a.v-b.v)*f>bound;
        }
        answer=(a.v-b.v)*f>bound;
    }else answer=kind<0?base<0:kind==0?base==0:base<=0;
    if(x || y){
        ++variable;
        int64_t intercept=base-x*lf[cut]-y*(lf[all_slots]-lf[cut]);
        fprintf(stderr,"%d %lld %lld %lld %d\n",kind,(long long)(intercept*f-bound),(long long)(x*f),(long long)(y*f),answer);
    }
    return answer;
}
static inline bool cmp_score(Score a, Score b, int relation){
    return record_decision(a,b,relation,1,0);
}
static inline bool higher(Score a,Score b,unsigned nodes,unsigned bound){
    return record_decision(a,b,2,nodes+1,bound);
}
#endif
