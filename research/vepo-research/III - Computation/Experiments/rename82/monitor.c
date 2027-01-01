#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <tree_sitter/api.h>
#include "lexer.h"
#include <stddef.h>
_Static_assert(offsetof(Lexer,data)==0,"hook");
const TSLanguage *tree_sitter_go(void);
unsigned violations,decisions,accepted;
static unsigned n,runs,seen,pending,steps,all,tail,main_calls;
static unsigned start[2049],end[2049];
static bool bound[2049];
void visit(const void *p,unsigned state){
    const Lexer *l=p;
    unsigned i=l->current_position.bytes;
    assert(i<=n && ++all<=3000000);
    ++steps;
    if(start[i] && i+1!=start[i]){
        ++tail;
        unsigned k=start[i];
        if(state!=134 || l->token_start_position.bytes!=k-1 || (pending && pending!=k))violations|=32;
        pending=k;
    }
}
void token_done(const void *p){
    ++main_calls;
    const Lexer *l=p;
    if(pending){
        unsigned e=end[pending-1];
        if(l->token_start_position.bytes!=pending-1 || l->token_end_position.bytes!=e ||
            l->current_position.bytes!=e)violations|=64;
        else if(!bound[pending-1]){
            bound[pending-1]=true;
            ++seen;
        }
        pending=0;
    }
}
static bool alpha(int c){return ('a'<=c && c<='z') || ('A'<=c && c<='Z');}
static bool ident(int c){return alpha(c)||('0'<=c && c<='9')||c=='_';}
int main(void){
    unsigned calls=0;
    char s[2048],m[2048];
    while(scanf("%u",&n)==1){
        assert(n && n<sizeof(s) && ++calls<=500 && getchar()=='\n');
        assert(fread(s,1,n,stdin)==n && fread(m,1,n,stdin)==n);
        memset(start,0,sizeof(start));memset(bound,0,sizeof(bound));
        violations=decisions=accepted=seen=pending=steps=tail=runs=main_calls=0;
        for(unsigned i=0;i<n;i++){
            assert(s[i]>0 && (unsigned char)s[i]<128 && (m[i]=='0'||m[i]=='1'));
            if(m[i]=='0')continue;
            unsigned j=i;
            while(j<n && m[j]=='1'){
                if(!ident(s[j]))violations|=128;
                start[j++]=i+1;
            }
            if(!alpha(s[i])||j-i<2||j-i>63||(i && ident(s[i-1]))||j==n||ident(s[j]))violations|=128;
            end[i]=j;
            ++runs;i=j-1;
        }
        TSParser *p=ts_parser_new();
        assert(ts_parser_set_language(p,tree_sitter_go()));
        TSTree *t=ts_parser_parse_string(p,NULL,s,n);assert(t);
        if(ts_node_has_error(ts_tree_root_node(t)))violations|=256;
        if(!runs||runs!=seen||pending||accepted!=1||!decisions)violations|=512;
        printf("%u %u %u %u %u %u %u %u\n",violations,runs,seen,steps,tail,main_calls,decisions,accepted);
        ts_tree_delete(t);ts_parser_delete(p);
    }
    assert(feof(stdin));
}
