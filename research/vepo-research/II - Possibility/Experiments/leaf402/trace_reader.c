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
        for(uint32_t j=0;j<ts_node_named_child_count(root);j++){
            TSNode x=ts_node_named_child(root,j);
            if(strcmp(ts_node_type(x),"function_item")) continue;
            if(ts_node_has_error(x)){missed++;continue;}
            TSNode name=field(x,"name"),body=field(x,"body");
            assert(!ts_node_is_null(name) && !ts_node_is_null(body));
            printf("F %u %u %u %u %u\n",ts_node_start_byte(x),ts_node_end_byte(x),ts_node_start_byte(name),ts_node_end_byte(name),ts_node_start_byte(body));total++;
        }
        ts_tree_delete(t); free(buf);
    }
    ts_parser_delete(p);
    fprintf(stderr,"nodes %d missed %d outside %d\n",total,missed,outside);
}
