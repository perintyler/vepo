static inline int64_t intercept(Score a,int64_t base){
    return base-30*(int64_t)(weight(a.low)+weight(a.high));
}
static inline void extrema(Score a,Score b,int64_t *lo,int64_t *hi){
    *lo=*hi=intercept(a,a.v)-intercept(b,b.v);
    if(a.low==b.low && a.high==b.high)return;
    uint64_t t[4]={a.low,a.high,b.low,b.high};
    unsigned at[8],n=0;
    int step[8];
    for(int i=0;i<4;++i)if(t[i]){
        at[n]=start_of(t[i]);step[n++]=i<2?1:-1;
        at[n]=end_of(t[i]);step[n++]=i<2?-1:1;
    }
    for(unsigned i=1;i<n;i++){
        unsigned x=at[i],j=i;
        int d=step[i];
        while(j && at[j-1]>x){at[j]=at[j-1];step[j]=step[j-1];--j;}
        at[j]=x;step[j]=d;
    }
    int d=0;
    for(unsigned i=1;i<n;++i){
        d+=step[i-1];
        int64_t v=30*(int64_t)d*(at[i]-at[i-1]);
        if(v<0)*lo+=v;else *hi+=v;
        segments++;
    }
}
static inline Score safe(Score a,int64_t base){
    int64_t lo=intercept(a,base),hi=lo+30*(int64_t)(width_of(a.low)+width_of(a.high));
    if(lo<0 || hi>UINT_MAX){ rejects|=2048;return flat(a.v); }
    return a;
}
static inline Score plus_score(Score a,Score b){
    tick();
    int64_t value=(int64_t)a.v+b.v;
    uint64_t t[4]={a.low,a.high,b.low,b.high};
    for(int i=0;i<4;i++)if(t[i]){
        for(int j=0;j<4;j++)if(t[j] && end_of(t[i])==start_of(t[j])){
            t[i]=span_of(start_of(t[i]),end_of(t[j]));
            t[j]=0;
            ++joined;
            j=-1;
        }
    }
    Score q=flat(a.v+b.v);
    for(int i=0;i<4;i++)if(t[i]){
        if(!q.low)q.low=t[i];
        else if(!q.high)q.high=t[i];
        else rejects|=65536;
    }
    return safe(q,value);
}
static inline Score line_score(TSPoint a,TSPoint b){
    ++charges;tick();
    if(a.active!=b.active)depends++;
    Score s=flat((a.row-b.row)*30u);
    s.low=erase_edge(a.active,b.active);
    return safe(s,((int64_t)a.row-b.row)*30);
}

