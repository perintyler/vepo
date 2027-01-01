#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <tree_sitter/api.h>
#include "lexer.h"
#include "subtree.h"
const TSLanguage *tree_sitter_go(void);
uint64_t original;
unsigned rejects,sums,differences,charges;
static unsigned steps,all,marked,total,dirty,ready;
static uint64_t ids[2049],seen;
void observe_step(const void *p,int state,int ch){
    const Lexer *l=p;
    unsigned off=l->current_position.bytes;
    assert(++all<=2000000 && off<=total);
    ++steps;
    ready=0;
    if(ids[off] || dirty){
        if((state!=9 && state!=10)||(ch!=' ' && ch!='\n'))rejects|=1;
        ready=off+1;
    }
}
void shadow_move(void *p,bool skip){
    Lexer *l=p;
    unsigned off=l->current_position.bytes;
    assert(off<=total);
    uint64_t bit=ids[off];
    if(bit || dirty){
        if(ready!=off+1 || skip || l->lookahead_size!=1)rejects|=1;
        if(l->current_position.extent.active & bit)rejects|=4;
        l->current_position.extent.active|=bit;
        seen|=bit;
        dirty=bit!=0;
        if(!bit && l->data.lookahead!='\n')rejects|=1;
    }
    ready=0;
}
void shadow_abs(const void *);
void shadow_start(const void *p){
    shadow_abs(&((const Lexer*)p)->current_position);
    if(dirty)rejects|=1;
    ready=0;
}
void shadow_raw(const void *p){
    const Lexer *l=p;
    if(ids[l->current_position.bytes])rejects|=1;
}
static uint64_t projection(TSTree *tree,char *s) {
    TSNode n=ts_tree_root_node(tree);
    if(!ts_node_has_error(n)){strcpy(s,"clean");return 0;}
    while(!ts_node_is_error(n)&&!ts_node_is_missing(n)){
        bool next=false;
        for(unsigned i=0;i<ts_node_child_count(n);i++){
            TSNode x=ts_node_child(n,i);
            if(ts_node_has_error(x)||ts_node_is_missing(x)){n=x;next=true;break;}
        }
        if(!next)break;
    }
    TSPoint p=ts_node_start_point(n);
    snprintf(s,256,"%u:%u:%s%s",p.row+1,p.column+1,ts_node_is_missing(n)?"missing ":"unexpected syntax",ts_node_is_missing(n)?ts_node_type(n):"");
    shadow_abs(&(Length){ts_node_start_byte(n),p});
    return p.active;
}
static TSPoint prefix[2049];
unsigned abs_checks;
void shadow_abs(const void *p) {
    const Length *l=p;
    ++abs_checks;
    if(l->bytes>total){rejects|=1024;return;}
    TSPoint a=prefix[l->bytes],b=l->extent;
    if(a.row!=b.row || a.column!=b.column || a.active!=b.active)rejects|=1024;
}
_Static_assert(sizeof(Subtree)%_Alignof(SubtreeHeapData)==0,"child alignment");
int main(void){
    unsigned calls=0;
    char s[2048],label[256],edits[2048];
    printf("sizes %zu %zu %zu %zu\n",sizeof(TSPoint),sizeof(Length),sizeof(SubtreeHeapData),sizeof(TSNode));
    while(scanf("%u",&total)==1){
        assert(++calls<=850 && total<=sizeof(s) && getchar()=='\n');
        assert(fread(s,1,total,stdin)==total);
        assert(fread(edits,1,total,stdin)==total);
        memset(ids,0,sizeof(ids));
        seen=original=0;
        marked=steps=sums=differences=charges=dirty=ready=rejects=abs_checks=0;
        for(unsigned i=0;i<total;i++){
            assert(s[i]>0 && (unsigned char)s[i]<128);
            if(edits[i]=='1'){
                assert(marked<64 && (s[i]==' ' || s[i]=='\n'));
                ids[i]=UINT64_C(1)<<marked++;
                if(s[i]=='\n')original|=ids[i];
                if(i+1==total || (edits[i+1]!='1' && s[i+1]!='\n'))rejects|=256;
            }else assert(edits[i]=='0');
            prefix[i+1]=(TSPoint){prefix[i].row+(s[i]=='\n'),s[i]=='\n'?0:prefix[i].column+1,prefix[i].active|ids[i]};
        }
        TSParser *p=ts_parser_new();
        assert(ts_parser_set_language(p,tree_sitter_go()));
        TSTree *tree=ts_parser_parse_string(p,NULL,s,total);
        assert(tree);
        uint64_t result=projection(tree,label);
        if(dirty || __builtin_popcountll(seen)!=marked)rejects|=512;
        printf("%u %u %u %u %u %u %llu %llu\t%s\n",rejects,steps,sums,differences,charges,abs_checks,(unsigned long long)original,(unsigned long long)result,label);
        ts_tree_delete(tree);
        ts_parser_delete(p);
    }
    assert(feof(stdin));
}
