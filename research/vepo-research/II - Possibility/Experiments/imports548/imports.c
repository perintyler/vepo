/* Direct children with a name field. Unknown syntax remains visible as a flag. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <tree_sitter/api.h>

extern const TSLanguage *tree_sitter_rust(void);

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
        for (uint32_t j = 0; j < ts_node_named_child_count(root); ++j) {
            TSNode item = ts_node_named_child(root, j);
            if (strcmp(ts_node_type(item), "use_declaration") == 0) {
                printf("use %u %u %u\n", ts_node_start_byte(item), ts_node_end_byte(item),
                       (unsigned)ts_node_has_error(item));
            }
            TSNode name = ts_node_child_by_field_name(item, "name", 4);
            if (!ts_node_is_null(name)) {
                printf("name %s %u %u %u %u %u\n", ts_node_type(item),
                    ts_node_start_byte(name), ts_node_end_byte(name),
                    ts_node_start_byte(item), ts_node_end_byte(item),
                    (unsigned)ts_node_has_error(item));
            }
        }
        ts_tree_delete(tree);
        free(data);
    }
    ts_parser_delete(parser);
    return 0;
}


