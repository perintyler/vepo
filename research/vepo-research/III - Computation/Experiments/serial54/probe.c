#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <tree_sitter/api.h>
const TSLanguage *tree_sitter_go(void);
static unsigned count;
static void capture(void *unused, TSLogType kind,const char *line) {
    ++count;
    if(kind!=TSLogTypeParse)return;
    assert(strncmp(line,"lex_external",12));
    if(!strncmp(line,"lex_internal",12)){
        unsigned state,row,col;
        assert(sscanf(line,"lex_internal state:%u, row:%u, column:%u",&state,&row,&col)==3);
        printf("%u,%u,%u ",state,row,col);
    }
}
static void projection(TSTree *tree) {
    TSNode n=ts_tree_root_node(tree);
    if(!ts_node_has_error(n)){puts("clean");return;}
    while(!ts_node_is_error(n)&&!ts_node_is_missing(n)){
        bool next=false;
        for(unsigned i=0;i<ts_node_child_count(n);i++){
            TSNode x=ts_node_child(n,i);
            if(ts_node_has_error(x)||ts_node_is_missing(x)){n=x;next=true;break;}
        }
        if(!next)break;
    }
    TSPoint p=ts_node_start_point(n);
    printf("%u:%u:%s%s\n",p.row+1,p.column+1,ts_node_is_missing(n)?"missing ":"unexpected syntax",ts_node_is_missing(n)?ts_node_type(n):"");
}
int main(void) {
    char src[1024]; unsigned len,calls=0;
    while(scanf("%u",&len)==1){
        assert(++calls<=240 && len<=sizeof(src) && getchar()=='\n');
        assert(fread(src,1,len,stdin)==len);
        TSParser *parser=ts_parser_new();
        assert(ts_parser_set_language(parser,tree_sitter_go()));
        count=0;
        ts_parser_set_logger(parser,(TSLogger){NULL,capture});
        TSTree *tree=ts_parser_parse_string(parser,NULL,src,len);
        assert(tree);
        printf("\t%u\t",count);
        projection(tree);
        ts_tree_delete(tree);ts_parser_delete(parser);
    }
    assert(feof(stdin));
}
