#include <tree_sitter/api.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
extern const TSLanguage *tree_sitter_rust(void);
static int total, missed, outside;
static TSNode field(TSNode n,const char *f){
    return ts_node_child_by_field_name(n,f,strlen(f));
}

static int count_args(TSNode list,int *receiver){
    if(ts_node_is_null(list))return -1;
    int count=0;
    for(uint32_t i=0;i<ts_node_named_child_count(list);i++){
        TSNode c=ts_node_named_child(list,i);
        const char *t=ts_node_type(c);
        if(!strcmp(t,"line_comment") || !strcmp(t,"block_comment") || !strcmp(t,"attribute_item"))continue;
        if(!strcmp(t,"self_parameter"))*receiver=1;
        count++;
    }
    return count;
}
static void walk(TSNode n,int owner,int impl,int depth){
    assert(++total<=6000000 && depth<512);
    const char *ty=ts_node_type(n);
    if(!strcmp(ty,"impl_item")) impl=1;
    if(!strcmp(ty,"function_item")){
        TSNode name=field(n,"name");
        owner=-1;
        if(!ts_node_is_null(name) && !ts_node_is_missing(name)){
            owner=(int)ts_node_start_byte(n);
            
            TSNode body=field(n,"body");
            int recv=0, arity=count_args(field(n,"parameters"),&recv);
            printf("F %d %u %u %d %d %u %u %d\n",owner,ts_node_end_byte(n),
                   ts_node_is_null(body)?ts_node_end_byte(n):ts_node_start_byte(body),arity,recv,
                   ts_node_start_byte(name),ts_node_end_byte(name),impl);
        } else missed++;
    }
    if(!strcmp(ty,"call_expression")){
        TSNode callee=field(n,"function");
        int kind=0;
        if(owner<0) outside++;
        for(int i=0;i<15 && !ts_node_is_null(callee);i++){
            const char *s=ts_node_type(callee);
            if(!strcmp(s,"generic_function")) callee=field(callee,"function");
            else if(!strcmp(s,"scoped_identifier")) {kind=1;callee=field(callee,"name");}
            else if(!strcmp(s,"field_expression")) {kind=2;callee=field(callee,"field");}
            else break;
        }
        if(!ts_node_is_null(callee) && !ts_node_is_missing(callee) &&
           (!strcmp(ts_node_type(callee),"identifier") || !strcmp(ts_node_type(callee),"field_identifier"))){
            
            int ignore=0;
            if(owner>=0)printf("C %d %u %u %d %u %u %d\n",owner,ts_node_start_byte(n),ts_node_end_byte(n),
                      count_args(field(n,"arguments"),&ignore),ts_node_start_byte(callee),ts_node_end_byte(callee),kind);
        }else missed++;
    }
    for(uint32_t i=0;i<ts_node_named_child_count(n);i++)
        walk(ts_node_named_child(n,i),owner,impl,depth+1);
}
int main(int argc,char**argv){
    TSParser *p=ts_parser_new();
    assert(ts_parser_set_language(p,tree_sitter_rust()) && argc<=321);
    for(int i=1;i<argc;i++){
        FILE *f=fopen(argv[i],"rb");assert(f);
        fseek(f,0,SEEK_END);
        long n=ftell(f);assert(n>=0 && n<2097152);
        rewind(f);
        char *buf=malloc(n+1);assert(buf);
        assert(fread(buf,1,n,f)==(size_t)n);
        fclose(f);
        TSTree *t=ts_parser_parse_string(p,NULL,buf,n);assert(t);
        TSNode root=ts_tree_root_node(t);
        printf("P %d %d\n",i-1,ts_node_has_error(root));
        walk(root,-1,0,0);
        ts_tree_delete(t); free(buf);
    }
    ts_parser_delete(p);
    fprintf(stderr,"nodes %d missed %d outside %d\n",total,missed,outside);
}
