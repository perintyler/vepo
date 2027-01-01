extern bool clean_heads(Stack *);
static bool ts_parser__better_version_exists(
  TSParser *self, StackVersion version, bool is_in_error, Score cost
) {
    assert(virtual_k==ref_k);
    unsigned a=L,b=H;
    ++sites;
    bool pure=!rejects && clean_heads(self->stack);
    if(!pure)++impure;
    bool original=raw_better(self,version,is_in_error,cost);
    if(!pure || rejects || (a==L && b==H))return original;
    unsigned lo=L,hi=H,budget=16;
    for(int direction=-1;direction<=1;direction+=2){
        while(budget && (direction<0?lo>a:hi<b)){
            L=direction<0?a:hi+1;
            H=direction<0?lo-1:b;
            virtual_k=direction<0?H:L;
            ++local_runs;--budget;
            bool candidate=raw_better(self,version,is_in_error,cost);
            if(rejects){
                ++local_declines;
                rejects=0;
                break;
            }
            assert(L<=virtual_k && virtual_k<=H);
            if(candidate!=original)break;
            if(direction<0)lo=L;else hi=H;
            ++extensions;
        }
    }
    virtual_k=ref_k;L=lo;H=hi;
    return original;
}

