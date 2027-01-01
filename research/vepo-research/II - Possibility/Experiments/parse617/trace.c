#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <tree_sitter/api.h>
extern const TSLanguage *tree_sitter_rust(void);

static void trace(TSNode n, int depth) {
    assert(depth<256);
    if (!ts_node_has_error(n)) return;
    if (ts_node_is_error(n) || ts_node_is_missing(n))
        printf("%s %u %u %u\n",ts_node_type(n),ts_node_start_byte(n),ts_node_end_byte(n),ts_node_is_missing(n));
    for (uint32_t i=0; i<ts_node_child_count(n); ++i) trace(ts_node_child(n,i),depth+1);
}
int main(void){
    TSParser *p=ts_parser_new();
    assert(p && ts_parser_set_language(p,tree_sitter_rust()));
    size_t total=0;
    for(;;) {
        uint32_t len=0;
        assert(fread(&len,4,1,stdin)==1);
        if (!len) break;
        total+=len;
        assert(len < 2097152 && total <= 40000000);
        char *s=malloc(len);
        assert(s && fread(s,1,len,stdin)==len);
        TSTree *tree=ts_parser_parse_string(p,NULL,s,len);
        assert(tree);
        TSNode root=ts_tree_root_node(tree);
        printf("file %u\n",ts_node_has_error(root));
        trace(root,0);
        ts_tree_delete(tree);
        free(s);
    }
    ts_parser_delete(p);
    return 0;
}
