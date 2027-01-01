from pathlib import Path
import sys,hashlib
here=Path(__file__).resolve().parent
prior=here.parent/'shadow57'
for entry in (prior/'evidence.sha').read_text().splitlines():
    digest,name=entry.split()
    assert hashlib.sha256((prior/name).read_bytes()).hexdigest()==digest
exec((prior/'build.py').read_text().split('subprocess.run(')[0].replace("here.parent/'serial54/build.log'","prior.parent/'serial54/build.log'"))
shutil.copy(here/'cost.h',tmp/'src')
h='src/subtree.h'
sub(h,'#include "./error_costs.h"','#include "./error_costs.h"\n#include "cost.h"')
sub(h,'uint32_t error_cost;','Score error_cost;')
sub(h,'uint32_t ts_subtree_error_cost','Score ts_subtree_error_cost')
sub(h,'return ERROR_COST_PER_MISSING_TREE + ERROR_COST_PER_RECOVERY;','return flat(ERROR_COST_PER_MISSING_TREE + ERROR_COST_PER_RECOVERY);')
sub(h,'self.data.is_inline ? 0 : self.ptr->error_cost','self.data.is_inline ? flat(0) : self.ptr->error_cost')
c='src/subtree.c'
sub(c,'error_cost = 0','error_cost = flat(0)',3)
for x in ('ts_subtree_error_cost(child)','ERROR_COST_PER_SKIPPED_TREE','ERROR_COST_PER_SKIPPED_TREE * child.ptr->visible_child_count'):
    v=x if x.startswith('ts_') else 'flat('+x+')'
    sub(c,'self.ptr->error_cost += '+x+';','self.ptr->error_cost = plus_score(self.ptr->error_cost,'+v+');')
sub(c,'''self.ptr->error_cost +=
      ERROR_COST_PER_RECOVERY +
      ERROR_COST_PER_SKIPPED_CHAR * self.ptr->size.bytes +
      ERROR_COST_PER_SKIPPED_LINE * cost_row(self.ptr->size.extent,32);''','''self.ptr->error_cost = plus_score(self.ptr->error_cost,plus_score(
      flat(ERROR_COST_PER_RECOVERY + ERROR_COST_PER_SKIPPED_CHAR * self.ptr->size.bytes),
      line_score(self.ptr->size.extent,POINT_ZERO)));''')
sub(c,'ts_subtree_error_cost(*self),','ts_subtree_error_cost(*self).v,')
for file in ('src/stack.h','src/stack.c'):sub(file,'unsigned ts_stack_error_cost','Score ts_stack_error_cost')
c='src/stack.c'
sub(c,'unsigned error_cost;','Score error_cost;')
sub(c,'node->error_cost = 0;','node->error_cost = flat(0);')
sub(c,'node->error_cost += ts_subtree_error_cost(subtree);','node->error_cost = plus_score(node->error_cost,ts_subtree_error_cost(subtree));')
sub(c,'unsigned result = head->node->error_cost','Score result = head->node->error_cost')
sub(c,'result += ERROR_COST_PER_RECOVERY;','result = plus_score(result,flat(ERROR_COST_PER_RECOVERY));')
for a,b in [('existing_link->node->error_cost','link.node->error_cost'),('head1->node->error_cost','head2->node->error_cost'),('node->error_cost','0'),('ts_subtree_error_cost(subtree)','0')]:
    sub(c,a+' == '+b,'cmp_score('+a+','+('flat(0)' if b=='0' else b)+',0)')
for v in ['left','right']:
    sub(c,f'ts_subtree_error_cost({v}) > 0',f'cmp_score(flat(0),ts_subtree_error_cost({v}),-1)')
sub(c,'ts_stack_error_cost(self, i)\n','ts_stack_error_cost(self, i).v\n')
sub(c,'        node->error_cost,','        node->error_cost.v,')
sub(c,'ts_subtree_error_cost(link.subtree),','ts_subtree_error_cost(link.subtree).v,')
sub('src/node.c','ts_subtree_error_cost(ts_node__subtree(self)) > 0','cmp_score(flat(0),ts_subtree_error_cost(ts_node__subtree(self)),-1)')
for tree in ('old_tree','new_tree'):
    v='ts_subtree_error_cost('+tree+')'
    sub('src/get_changed_ranges.c',v,v+'.v')
c='src/parser.c'
for old in ('unsigned cost;', 'unsigned cost =','unsigned cost\n','unsigned current_error_cost =','unsigned ts_parser__condense_stack'):
    sub(c,old,old.replace('unsigned','Score'))
sub(c,'unsigned min_error_cost = UINT_MAX;','Score min_error_cost = flat(UINT_MAX);')
sub(c,'unsigned min_error_cost = ts_parser__condense_stack','Score min_error_cost = ts_parser__condense_stack')
sub(c,'cost += ERROR_COST_PER_SKIPPED_TREE;','cost = plus_score(cost,flat(ERROR_COST_PER_SKIPPED_TREE));')
for a,b in [('a','b'),('b','a')]:
    sub(c,f'{a}.cost < {b}.cost',f'cmp_score({a}.cost,{b}.cost,-1)',2)
    sub(c,f'({a}.cost - {b}.cost) * (1 + {b}.node_count) > MAX_COST_DIFFERENCE',f'higher({a}.cost,{b}.cost,{b}.node_count,MAX_COST_DIFFERENCE)')
for a,b in [('left','right'),('right','left')]:
    sub(c,f'ts_subtree_error_cost({a}) < ts_subtree_error_cost({b})',f'cmp_score(ts_subtree_error_cost({a}),ts_subtree_error_cost({b}),-1)')
sub(c,'ts_subtree_error_cost(left) > 0','cmp_score(flat(0),ts_subtree_error_cost(left),-1)')
sub(c,'ts_subtree_error_cost(self->finished_tree) <= cost','cmp_score(ts_subtree_error_cost(self->finished_tree),cost,1)')
sub(c,'ts_subtree_error_cost(self->finished_tree) < min_error_cost','cmp_score(ts_subtree_error_cost(self->finished_tree),min_error_cost,-1)')
sub(c,'status_i.cost < min_error_cost','cmp_score(status_i.cost,min_error_cost,-1)')
sub(c,'''unsigned new_cost =
        current_error_cost +
        entry.depth * ERROR_COST_PER_SKIPPED_TREE +
        (position.bytes - entry.position.bytes) * ERROR_COST_PER_SKIPPED_CHAR +
        (cost_row((TSPoint){position.extent.row,0,position.extent.active^entry.position.extent.active},128) - entry.position.extent.row) * ERROR_COST_PER_SKIPPED_LINE;''','''if (position.bytes < entry.position.bytes) rejects|=2048;
      Score new_cost=plus_score(current_error_cost,plus_score(
        plus_score(checked_constant((uint64_t)entry.depth * ERROR_COST_PER_SKIPPED_TREE),
        flat((position.bytes-entry.position.bytes)*ERROR_COST_PER_SKIPPED_CHAR)),
        line_score(position.extent,entry.position.extent)));''')
sub(c,'''unsigned new_cost =
    current_error_cost + ERROR_COST_PER_SKIPPED_TREE +
    ts_subtree_total_bytes(lookahead) * ERROR_COST_PER_SKIPPED_CHAR +
    cost_row(ts_subtree_total_size(lookahead).extent,64) * ERROR_COST_PER_SKIPPED_LINE;''','''Score new_cost=plus_score(current_error_cost,plus_score(
    checked_constant(ERROR_COST_PER_SKIPPED_TREE + (uint64_t)ts_subtree_total_bytes(lookahead)*ERROR_COST_PER_SKIPPED_CHAR),
    line_score(ts_subtree_total_size(lookahead).extent,POINT_ZERO)));''')
sub('src/subtree.c','flat(ERROR_COST_PER_SKIPPED_TREE * child.ptr->visible_child_count)','checked_constant((uint64_t)ERROR_COST_PER_SKIPPED_TREE * child.ptr->visible_child_count)')
sub('src/subtree.c','flat(ERROR_COST_PER_RECOVERY + ERROR_COST_PER_SKIPPED_CHAR * self.ptr->size.bytes)','checked_constant(ERROR_COST_PER_RECOVERY + (uint64_t)ERROR_COST_PER_SKIPPED_CHAR * self.ptr->size.bytes)')
s=(prior/'probe.c').read_text()
assert 'ops_total' not in s
s=s.replace('uint64_t original;', 'uint64_t original;\nunsigned ops,ops_total,comparisons,variable,depends;')
s=s.replace('seen=original=0;', 'seen=original=0; ops=comparisons=variable=depends=0;')
s=s.replace('ts_tree_delete(tree);','fprintf(stderr,"%u %u %u %u\\n",ops,comparisons,variable,depends);ts_tree_delete(tree);')
(tmp/'experiment.c').write_text(s)
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)

