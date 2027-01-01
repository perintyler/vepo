static int value(uint64_t s,unsigned x) {
    int amount=0;
    for(unsigned i=start_of(s);i<end_of(s);i++)amount+=30*((x>>i)&1);
    return amount;
}
static void evaluate_scores(void){
    unsigned tests=0;
    uint64_t t[7]={0};
    int n=1;
    for(unsigned i=0;i<3;++i)for(unsigned j=i+1;j<=3;++j)t[n++]=span_of(i,j);
    for(unsigned ref=0;ref<8;++ref){
      for(unsigned i=0;i<3;++i)lf[i+1]=lf[i]+((ref>>i)&1);
      for(int k=0;k<2401;++k){
        Score a={500,t[k%7],t[(k/7)%7]},b={501,t[(k/49)%7],t[k/343]};
        int64_t lo,hi;extrema(a,b,&lo,&hi);
        int min=10000,max=-10000;
        for(unsigned x=0;x<8;++x){
            int y=-1+value(a.low,x)+value(a.high,x)-value(b.low,x)-value(b.high,x)
              -value(a.low,ref)-value(a.high,ref)+value(b.low,ref)+value(b.high,ref);
            if(y<min)min=y;
            if(y>max)max=y;
            tests++;
        }
        assert(lo==min && hi==max);
      }
    }
    rejects=0;
    Score a={500,span_of(0,1),span_of(2,3)},b={500,span_of(4,5),0};
    plus_score(a,b);assert(rejects==65536);
    rejects=0;
    b.low=span_of(1,2);
    Score z=plus_score(a,b);
    assert(!rejects && z.low==span_of(0,3) && !z.high);
    erase_edge(span_of(0,5),span_of(1,2));assert(rejects==8);
    fprintf(stderr,"kernel %u\n",tests);
    ops_total=0;
}
