#include <assert.h>
#include <stdio.h>
#include "subtree.h"
#include <string.h>
#include <tree_sitter/api.h>
const TSLanguage *tree_sitter_go(void);
static unsigned steps,reuse,msgs,total;
void observe_step(const void *unused,int state,int ch){
    assert(++total<1000000);
    ++steps;
}
static void logwork(void *u,TSLogType kind,const char *s){
    ++msgs;
    if(kind==TSLogTypeParse && !strncmp(s,"reuse_node ",11))++reuse;
}
static TSPoint point(const char *s,int n){
    TSPoint p={0,0};
    for(int i=0;i<n;i++){
        if(s[i]=='\n'){++p.row;p.column=0;}else ++p.column;
    }
    return p;
}
static int change(TSTree *old,const char *a,const char *b,int n){
    int left=0,right=n;
    while(left<right && a[left]==b[left])left++;
    while(left<right && a[right-1]==b[right-1])right--;
    assert(left<right);
    TSInputEdit e={left,right,right,point(a,left),point(a,right),point(b,right)};
    ts_tree_edit(old,&e);
    return right-left;
}

/* projection */
int main(void){
    int count,n,mode,paid=0;
    char a[2048],s[2048];
    printf("sizes %zu %zu %zu %zu\n",sizeof(TSPoint),sizeof(Length),sizeof(SubtreeHeapData),sizeof(TSNode));
    while(scanf("%d %d %d",&mode,&count,&n)==3){
        assert(n>0 && n<2048 && getchar()=='\n');
        TSParser *p=ts_parser_new();assert(ts_parser_set_language(p,tree_sitter_go()));
        ts_parser_set_logger(p,(TSLogger){NULL,logwork});
        TSTree *anchor=NULL;
        for(int j=0;j<count;j++){
            assert(++paid<=1500 && fread(s,1,n,stdin)==(size_t)n);
            int span=0;
            TSTree *old=NULL;
            if(mode && j){
                old=ts_tree_copy(anchor);
                span=change(old,a,s,n);
            }
            msgs=steps=reuse=0;
            TSTree *t=ts_parser_parse_string(p,old,s,n);assert(t);
            if(old)ts_tree_delete(old);
            printf("%u %u %u %d\t",steps,msgs,reuse,span);
            projection(t);
            if((mode && !j)||mode==2){
                if(anchor)ts_tree_delete(anchor);
                anchor=t;
                memcpy(a,s,n);
            }else ts_tree_delete(t);
        }
        if(anchor)ts_tree_delete(anchor);
        ts_parser_delete(p);
    }
    assert(feof(stdin));
}
