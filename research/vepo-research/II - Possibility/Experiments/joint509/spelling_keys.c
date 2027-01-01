/* Report only locally accepted top-level Rust function names. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <tree_sitter/api.h>

extern const TSLanguage *tree_sitter_rust(void);

int main(int argc, char **argv) {
    TSParser *p = ts_parser_new();
    assert(p && argc <= 321 && ts_parser_set_language(p, tree_sitter_rust()));
    for (int i = 1; i < argc; ++i) {
        FILE *f = fopen(argv[i], "rb");
        assert(f && !fseek(f, 0, SEEK_END));
        long size = ftell(f);
        assert(size >= 0 && size < 2097152);
        rewind(f);
        char *buf = malloc((size_t)size + 1);
        assert(buf && fread(buf, 1, size, f) == (size_t)size);
        fclose(f);
        TSTree *tree = ts_parser_parse_string(p, NULL, buf, (uint32_t)size);
        assert(tree);
        TSNode root = ts_tree_root_node(tree);
        for (uint32_t j = 0; j < ts_node_named_child_count(root); ++j) {
            TSNode node = ts_node_named_child(root, j);
            if (!strcmp(ts_node_type(node), "function_item") && !ts_node_has_error(node)) {
                TSNode name = ts_node_child_by_field_name(node, "name", 4);
                assert(!ts_node_is_null(name));
                printf("%d %u %u\n", i - 1, ts_node_start_byte(name), ts_node_end_byte(name));
            }
        }
        ts_tree_delete(tree);
        free(buf);
    }
    ts_parser_delete(p);
    return 0;
}
