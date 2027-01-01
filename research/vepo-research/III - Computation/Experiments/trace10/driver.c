#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "lexer.h"
#include "tree_sitter/api.h"

const TSLanguage *tree_sitter_go(void);
typedef struct { uint64_t allow[2]; } Mask;
enum { LIMIT=8192, N=64 };
static Mask table[294][128], cert[LIMIT];
static const char *src;
static size_t len;
static int recording;
typedef struct { long calls,main,kw,shift,reduce,reuses; } Work;
static Work work;

void record_go(const void *ptr, int state, int ch, int eof) {
    const Lexer *l=ptr;
    unsigned off=l->current_position.bytes;
    assert(state>=0 && state<294);
    if(state<165) work.main++; else work.kw++;
    if(eof){assert(off==len);return;}
    assert(off<len && ch==src[off] && ch>0 && ch<128);
    if(recording){
        const Mask *rule=&table[state][ch];
        for(int j=0;j<2;j++) cert[off].allow[j]&=rule->allow[j];
    }
}
static void logger(void *p,TSLogType type,const char *line){
    if(type!=TSLogTypeParse)return;
    if(!strncmp(line,"shift",5))work.shift++;
    if(!strncmp(line,"reduce ",7))work.reduce++;
    if(!strncmp(line,"reuse_node ",11))work.reuses++;
}
static void add(Work *a,Work b){
    a->calls+=b.calls;a->main+=b.main;a->kw+=b.kw;
    a->shift+=b.shift;a->reduce+=b.reduce;a->reuses+=b.reuses;
}
static TSTree *parse(TSParser *p,const char *source,TSTree *old,int save,Work *sum){
    work=(Work){.calls=1};src=source;recording=save;len=strlen(src);assert(len<LIMIT);
    if(save)memset(cert,-1,len*sizeof(Mask));
    TSTree *t=ts_parser_parse_string(p,old,src,len);assert(t);
    add(sum,work);return t;
}
static void issue(TSTree *t,char *out){
    TSNode n=ts_tree_root_node(t);
    if(!ts_node_has_error(n)){strcpy(out,"clean");return;}
    while(!ts_node_is_error(n)&&!ts_node_is_missing(n)){
        bool next=false;
        for(unsigned i=0;i<ts_node_child_count(n);i++){
            TSNode x=ts_node_child(n,i);
            if(ts_node_has_error(x)||ts_node_is_missing(x)){n=x;next=true;break;}
        }
        if(!next)break;
    }
    TSPoint pt=ts_node_start_point(n);
    snprintf(out,128,"%u:%u:%s%s",pt.row+1,pt.column+1,ts_node_is_missing(n)?"missing ":"unexpected syntax",ts_node_is_missing(n)?ts_node_type(n):"");
}
static int admits(const char *s,int left,int right,long *count){
    for(int i=left;i<right;i++){
        unsigned c=s[i];assert(c>0&&c<128);++*count;
        if(!(cert[i].allow[c/64]&(UINT64_C(1)<<(c%64))))return 0;
    }
    return 1;
}
static TSPoint at(const char *s,int n){
    TSPoint p={0};
    for(int i=0;i<n;i++)if(s[i]=='\n'){p.row++;p.column=0;}else p.column++;
    return p;
}
static void printwork(const char *name,Work w){
    printf(" %s=%ld/%ld/%ld/%ld/%ld/%ld",name,w.calls,w.main,w.kw,w.shift,w.reduce,w.reuses);
}
static void run(TSParser *p,const char *name){
    char sources[N][LIMIT],labels[N][128],out[128];int global[N];
    Work full={0},incremental={0},fixed={0},dynamic={0};
    long probes=0,edits=0,keybytes=0,edit_span=0,discovery=0;
    int bad=0,inc_bad=0;
    TSTree *anchor=NULL;
    for(int i=0;i<N;i++){
        unsigned size;
        assert(scanf("%u%d",&size,&global[i])==2 && size<LIMIT);
        assert(getchar()=='\n');
        char *s=sources[i];
        assert(fread(s,1,size,stdin)==size);s[size]=0;
        assert(strlen(s)==size && size==strlen(sources[0]));
        keybytes+=size;
        TSTree *t=parse(p,s,NULL,i==0,&full);
        issue(t,labels[i]);bad+=strcmp(labels[i],"clean")!=0;
        Work anchorwork=work;
        if(global[i]==i) {
            TSTree *f=parse(p,s,NULL,0,&fixed);
            issue(f,out);assert(!strcmp(out,labels[i]));
            ts_tree_delete(f);
        }
        assert(global[i]<=i && global[i]>=0 && !strcmp(labels[global[i]],labels[i]));
        if(!i){
            anchor=t;add(&incremental,anchorwork);add(&dynamic,anchorwork);
            discovery=anchorwork.main+anchorwork.kw;
            assert(admits(s,0,size,&probes));probes=0;
            continue;
        }
        ts_tree_delete(t);
        int left=0,right=size;
        while(left<right && sources[0][left]==s[left])left++;
        while(left<right && sources[0][right-1]==s[right-1])right--;
        assert(right>left);edit_span+=right-left;
        int hit=admits(s,0,size,&probes);
        assert(hit==admits(s,left,right,&edits));
        if(hit)assert(!strcmp(labels[i],labels[0]));
        else{
            t=parse(p,s,NULL,0,&dynamic);
            issue(t,out);assert(!strcmp(labels[i],out));ts_tree_delete(t);
        }
        TSPoint first=at(s,left),last=at(s,right),oldend=at(sources[0],right);
        TSInputEdit edit={.start_byte=left,.old_end_byte=right,.new_end_byte=right,
            .start_point=first,.old_end_point=oldend,.new_end_point=last};
        TSTree *old=ts_tree_copy(anchor);ts_tree_edit(old,&edit);
        t=parse(p,s,old,0,&incremental);issue(t,out);
        if(strcmp(labels[i],out)){inc_bad++;fprintf(stderr,"incremental divergence %s %d %s %s\n",name,i,out,labels[i]);}
        ts_tree_delete(old);ts_tree_delete(t);
    }
    ts_tree_delete(anchor);
    printf("%s bytes=%ld issues=%d incremental_differences=%d discovery_steps=%ld fresh=%ld trusted_span=%ld trusted_probes=%ld",name,keybytes,bad,inc_bad,discovery,probes,edit_span,edits);
    printwork("full",full);printwork("incremental",incremental);printwork("fixed",fixed);printwork("dynamic",dynamic);puts("");
    assert(full.main+full.kw<1000000);
}
int main(void){
    assert(fread(table,1,sizeof(table),stdin)==sizeof(table));
    TSParser *p=ts_parser_new();assert(ts_parser_set_language(p,tree_sitter_go()));
    ts_parser_set_logger(p,(TSLogger){.log=logger});
    char tag[32];while(scanf("%31s",tag)==1)run(p,tag);
    ts_parser_delete(p);
}
