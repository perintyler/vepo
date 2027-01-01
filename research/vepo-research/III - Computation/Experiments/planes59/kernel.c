static void evaluate_scores(void){
    unsigned tests=0;
    for(unsigned u=0;u<16;u++)for(unsigned v=0;v<16;v++)for(unsigned j=0;j<4;j++){
        original=j;
        unsigned a=u%4,b=u/4,c=v%4,d=v/4;
        Score x={500,a%2+(b%2)*2,a/2+(b/2)*2};
        Score y={510,c%2+(d%2)*2,c/2+(d/2)*2};
        int min=100000,max=-100000;
        for(int flip=0;flip<4;flip++){
            int value=-10;
            if(flip&1)value+=30*((int)a-(int)c)*(j&1?-1:1);
            if(flip&2)value+=30*((int)b-(int)d)*(j&2?-1:1);
            if(value<min)min=value;
            if(value>max)max=value;
        }
        int64_t lo,hi;
        extrema(x,y,&lo,&hi);assert(lo==min && hi==max);
        rejects=0;
        Score z=plus_score(x,y);
        if(a+c>=4 || b+d>=4)assert(rejects==65536);
        else assert(!rejects && z.v==1010 && mass(z,1)==30*(a+c) && mass(z,2)==30*(b+d));
        for(int r=-1;r<=1;r++){
            rejects=0;
            assert(cmp_score(x,y,r)==(r!=0));
            assert((rejects!=0)==(r<0?hi>=0:r>0?hi>0:lo<=0&&hi>=0&&lo!=hi));
        }
        rejects=0;
        if(lo> -200){
            x.v+=200;
            bool answer=higher(x,y,8,1800);
            assert(!answer && !!rejects==((hi+200)*9>1800));
        }
        tests++;
    }
    rejects=0;
    assert(!higher(flat(1u<<31),flat(0),1,1800)&&rejects==2048);
    rejects=0;
    Score large=plus_score(flat(UINT_MAX),flat(1));assert(large.v==0 && rejects==2048);
    rejects=0;
    assert(!higher(flat(200),flat(0),8,1800)&&!rejects);
    assert(!higher(flat(1),flat(0),UINT_MAX,1800)&&rejects==2048);
    rejects=0;
    Score top={500,UINT64_C(1)<<63,UINT64_C(1)<<63};
    original=top.low;
    int64_t lo,hi;extrema(top,flat(0),&lo,&hi);assert(lo==410&&hi==500);
    plus_score(top,top);assert(rejects==65536);
    rejects=0;
    TSPoint one={1,0,1};
    line_score((TSPoint){2,0,0},one);assert(rejects==131072);
    fprintf(stderr,"kernel %u %u\n",tests,ops_total);
    ops_total=0;
}
