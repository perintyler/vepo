from pathlib import Path
src=Path('research/possibility/trace_reader.c').read_text()
impl=r'''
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
'''
src=src.replace(r'static void walk(',impl+'static void walk(')
src=src.replace(r'printf("F %d %u %u %u %d\n",owner,ts_node_end_byte(n),',r'''
            TSNode body=field(n,"body");
            int recv=0, arity=count_args(field(n,"parameters"),&recv);
            printf("F %d %u %u %d %d %u %u %d\n",owner,ts_node_end_byte(n),
                   ts_node_is_null(body)?ts_node_end_byte(n):ts_node_start_byte(body),arity,recv,''')
src=src.replace(r'if(owner>=0)printf("C %d %u %u %d\n",owner,ts_node_start_byte(callee),ts_node_end_byte(callee),kind);',r'''
            int ignore=0;
            if(owner>=0)printf("C %d %u %u %d %u %u %d\n",owner,ts_node_start_byte(n),ts_node_end_byte(n),
                      count_args(field(n,"arguments"),&ignore),ts_node_start_byte(callee),ts_node_end_byte(callee),kind);''')
assert src.count('count_args(')==3
print(src,end='')
