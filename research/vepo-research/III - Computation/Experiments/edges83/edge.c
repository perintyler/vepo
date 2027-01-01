#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <tree_sitter/api.h>
const TSLanguage *tree_sitter_go(void);
static unsigned visits,logs,reuse,all,calls;
void visit(const void *unused,unsigned state){
    assert(++all<=3000000);
    ++visits;
}
static void capture(void *u,TSLogType kind,const char *s){
    ++logs;
    if(kind==TSLogTypeParse && !strncmp(s,"reuse_node ",11))++reuse;
}
static TSPoint pt(const char *a,unsigned n){
    TSPoint p={0,0};
    for(unsigned i=0;i<n;i++){
        if(a[i]=='\n'){++p.row;p.column=0;}else ++p.column;
    }
    return p;
}
/* projection */
static void parse(TSParser *p,TSTree *old,const char *s,unsigned n,TSTree **keep){
    visits=logs=reuse=0;
    assert(++calls<=5000);
    TSTree *t=ts_parser_parse_string(p,old,s,n);
    assert(t);
    printf("%u %u %u\t",visits,logs,reuse);
    projection(t);
    if(keep)*keep=t;else ts_tree_delete(t);
}
int main(void){
    unsigned n,r,m,k;
    char s[1025],a[1025];
    while(scanf("%u %u",&n,&r)==2){
        assert(n<=1024 && getchar()=='\n' && fread(a,1,n,stdin)==n);
        TSParser *p=ts_parser_new();assert(ts_parser_set_language(p,tree_sitter_go()));
        ts_parser_set_logger(p,(TSLogger){NULL,capture});
        TSTree *t=NULL;
        parse(p,NULL,a,n,&t);
        while(r--){
            assert(scanf("%u %u",&m,&k)==2 && k && k<=32 && m<=1024 && getchar()=='\n');
            assert(fread(s,1,m,stdin)==m);
            TSTree *old=ts_tree_copy(t);
            unsigned right=n;
            while(k--){
                unsigned l,u,v,x;
                assert(scanf("%u %u %u %u",&l,&u,&v,&x)==4 && getchar()=='\n' && l<=u && u<=right && l<=v && v<=1024 && x+v-l<=m);
                TSPoint b=pt(a,l),end=b;
                for(unsigned i=0;i<v-l;i++){
                    if(s[x+i]=='\n'){++end.row;end.column=0;}else ++end.column;
                }
                TSInputEdit e={l,u,v,b,pt(a,u),end};
                ts_tree_edit(old,&e);
                right=l;
            }
            parse(p,old,s,m,NULL);
            ts_tree_delete(old);
        }
        ts_tree_delete(t);ts_parser_delete(p);
    }
    assert(feof(stdin));
}
