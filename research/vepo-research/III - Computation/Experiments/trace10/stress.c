typedef struct { unsigned off,state,eof; Mask allow; } Event;
static Event expected[8192];
static Mask last[LIMIT], mainonly[LIMIT];
static unsigned seen[LIMIT], at,n,divergence,seed=20261219;
static unsigned rng(void){seed=seed*1664525u+1013904223u;return seed;}
static void event(unsigned off,unsigned state,unsigned ch,unsigned eof){
    assert(at<8192);
    Event e={off,state,eof,{{0,0}}};
    if(!eof)e.allow=table[state][ch];
    if(recording){
        expected[at]=e;
        if(!eof){
            seen[off]++;last[off]=e.allow;
            if(state<165)for(int j=0;j<2;j++)mainonly[off].allow[j]&=e.allow.allow[j];
        }
    }else if(at>=n || e.off!=expected[at].off || e.state!=expected[at].state ||
      e.eof!=expected[at].eof || memcmp(&e.allow,&expected[at].allow,sizeof(Mask)))divergence=1;
    at++;
}
// MAIN
static int ok(Mask m,int c){return (m.allow[c/64]>>(c%64))&1;}
static void trial(TSParser *p,const char *s){
    unsigned length=strlen(s),repeated=0,changed=0,total=0,multi=0;
    assert(length<128);
    char a[128],b[128],v[128];
    memset(mainonly,-1,sizeof mainonly);memset(last,-1,sizeof last);memset(seen,0,sizeof seen);
    Work w={0};
    at=0;
    TSTree *anchor=parse(p,s,NULL,1,&w);issue(anchor,a);ts_tree_delete(anchor);n=at;
    for(int j=0;j<length;j++)repeated+=seen[j]>1;
    for(int i=0;i<128;i++){
        strcpy(v,s);int edits=0;
        for(int j=0;j<length;j++){
            unsigned char choices[128];int k=0;
            for(int c=1;c<128;c++)if((c==10)==(s[j]==10)&&ok(cert[j],c))choices[k++]=c;
            assert(k && ok(cert[j],s[j]));v[j]=choices[(rng()>>8)%k];edits+=v[j]!=s[j];
        }
        changed+=edits>0;multi+=edits>1;total+=edits;
        at=divergence=0;
        TSTree *t=parse(p,v,NULL,0,&w);issue(t,b);ts_tree_delete(t);
        assert(!divergence && at==n && !strcmp(a,b));
    }
    printf("source=%zu issue=[%s] steps=%u repeated=%u changed=%u multi=%u edits=%u",strlen(s),a,n,repeated,changed,multi,total);
    for(int method=0;method<2;method++){
        unsigned relaxed=0,trace=0,wrong=0;
        for(int j=0;j<length;j++)for(int c=1;c<128 && relaxed<64;c++){
            if((c==10)!=(s[j]==10)||ok(cert[j],c)||!ok((method?last:mainonly)[j],c))continue;
            strcpy(v,s);v[j]=c;relaxed++;at=divergence=0;
            TSTree *t=parse(p,v,NULL,0,&w);issue(t,b);ts_tree_delete(t);
            trace+=divergence||at!=n;
            if(strcmp(a,b)&&!wrong++)printf(" witness%d=%d/%d->%d:[%s]",method,j,(int)s[j],c,b);
        }
        printf(" %s=%u/%u/%u",method?"last":"main",relaxed,trace,wrong);
    }
    printf(" work=%ld/%ld/%ld\n",w.calls,w.main,w.kw);
    assert(w.calls<=257 && w.main+w.kw<1000000);
}
int main(void){
    const char *cases[]={"package p\nvar X0000 = 345\n","package p\nfunc f(){return}\n",
    "package p\nvar x = @\nfunc z( {","package p\n/*a*/ var h = 0x0A\n",
    "package p\nvar p= 08 + 1\n","package p\n// a\nfunc f(x int) { if x>1 { x++ } }\n",
    "package p\nvar (X = 'q'\nY = \"\\a\")\n","func (*F[T]) ( % !!!\n\n",
    "package p\r\nvar\t_ = `foo\nbar`\n","package p\nvar z = 1.7e+09i\n",
    "package p\nvar _ = []byte{0b111, 0o70, 0x10}\n", "package p\nfunc main(){for{break}}\n"};
    assert(fread(table,1,sizeof table,stdin)==sizeof table);
    TSParser *p=ts_parser_new();assert(ts_parser_set_language(p,tree_sitter_go()));
    for(int i=0;i<12;i++)trial(p,cases[i]);
    ts_parser_delete(p);
}
