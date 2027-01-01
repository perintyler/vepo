/* Direct children with a name field. Unknown syntax remains visible as a flag. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <tree_sitter/api.h>

extern const TSLanguage *tree_sitter_rust(void);


static void report(char kind, TSNode name, TSNode params) {
    if (ts_node_is_null(name) || ts_node_is_null(params)) return;
    if (ts_node_has_error(name) || ts_node_has_error(params)) return;
    int n = 0;
    for (uint32_t i=0;i<ts_node_named_child_count(params);i++) {
        TSNode z = ts_node_named_child(params,i);
        const char *q = ts_node_type(z);
        if (!strcmp(q,"line_comment") || !strcmp(q,"block_comment")) continue;
        if (!strcmp(q,"attribute_item") || !strcmp(q,"variadic_parameter")) return;
        if (kind=='D' && strcmp(q,"parameter")) return;
        n++;
    }
    printf("%c %u %u %d\n",kind,ts_node_start_byte(name),ts_node_end_byte(name),n);
}
static void scan(TSNode node,int depth) {
    assert(depth<256);
    const char *q=ts_node_type(node);
    if (!strcmp(q,"call_expression") && !ts_node_has_error(node)) {
        TSNode name=ts_node_child_by_field_name(node,"function",8);
        TSNode args=ts_node_child_by_field_name(node,"arguments",9);
        if (!ts_node_is_null(name) && (!strcmp(ts_node_type(name),"identifier") ||
          !strcmp(ts_node_type(name),"scoped_identifier"))) report('C',name,args);
    }
    if (depth==1 && !strcmp(q,"function_item") && !ts_node_has_error(node)) {
        report('D',ts_node_child_by_field_name(node,"name",4),
                   ts_node_child_by_field_name(node,"parameters",10));
    }
    for (uint32_t j=0;j<ts_node_named_child_count(node);j++)
        scan(ts_node_named_child(node,j),depth+1);
}
int main(int argc, char **argv) {
    TSParser *parser = ts_parser_new();
    assert(parser && argc <= 321);
    assert(ts_parser_set_language(parser, tree_sitter_rust()));
    for (int i = 1; i < argc; ++i) {
        FILE *file = fopen(argv[i], "rb");
        assert(file && !fseek(file, 0, SEEK_END));
        long length = ftell(file);
        assert(length > 0 && length < 2097152);
        rewind(file);
        char *data = malloc((size_t)length);
        assert(data && fread(data, 1, (size_t)length, file) == (size_t)length);
        fclose(file);
        TSTree *tree = ts_parser_parse_string(parser, NULL, data, (uint32_t)length);
        assert(tree);
        TSNode root = ts_tree_root_node(tree);
        printf("file %d %u\n", i - 1, (unsigned)ts_node_has_error(root));
        scan(root,0);
        ts_tree_delete(tree);
        free(data);
    }
    ts_parser_delete(parser);
    return 0;
}
