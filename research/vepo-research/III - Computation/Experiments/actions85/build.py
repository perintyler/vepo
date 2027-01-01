from pathlib import Path
import subprocess,shutil,sys,hashlib
here=Path(__file__).parent
out=Path(sys.argv[1])
registry=Path.home()/'.cargo/registry/src'
core,=registry.glob('*/tree-sitter-0.25.10')
go,=registry.glob('*/tree-sitter-go-0.23.4')
def verify(root,dirs,digest):
    names=sorted(str(f.relative_to(root)) for d in dirs for f in (root/d).rglob('*') if f.is_file())
    output=''.join(hashlib.sha256((root/f).read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in names)
    assert hashlib.sha256(output.encode()).hexdigest()==digest
verify(core,['src','include'],'2aaf6169f722a4a51dd0ba417551d8ef876075f504e191b5f36c652a0bd836f7')
verify(go,['src'],'17fe0cbd320bec17bc47ab9896019a0ca7a5fdb9ef88383d919733ec2e50314f')
for d in ('src','include'):shutil.copytree(core/d,out/d)
shutil.copytree(go/'src',out/'go')
h=out/'go/tree_sitter/parser.h'
s=h.read_text()
sig='lookahead = lexer->lookahead;'
assert s.count(sig)==1
h.write_text(s.replace(sig,sig+' visit(lexer, state+shift);'))
h=out/'go/parser.c'
s=h.read_text()
assert s.count('START_LEXER();')==2
s=s.replace('START_LEXER();','unsigned shift=165; START_LEXER();').replace('unsigned shift=165;', 'unsigned shift=0;',1)
h.write_text('extern void visit(const void *,unsigned);\n'+s)
p=out/'src/parser.c'
s=p.read_text()
def after(more,check):
    global s
    assert s.count(more)==1
    s=s.replace(more,more+'\n    '+check)
after('    if (found_token) break;', 'violations|=1;')
after('    found_token = ts_parser__call_main_lex_fn(self, lex_mode);','if(found_token)token_done(&self->lexer);')
after('  StackSliceArray pop = ts_stack_pop_count(self->stack, version, count);','if(pop.size!=1 || initial_version_count!=1)branch(2);')
s=s.replace('    for (uint32_t i = 0; i < table_entry.action_count; i++) {','''    ++decisions;
    if(table_entry.action_count==0)branch(4);
    if(table_entry.action_count>1)branch(8);
    unsigned actual_actions=0;
    for (unsigned index=0; index<table_entry.action_count; ++index) {
        TSParseAction act=table_entry.actions[index];
        ++slots;
        if(act.type==TSParseActionTypeShift && act.shift.repetition)++reps;
        else ++actual_actions;
    }
    if(actual_actions!=1)branch(64);
    if(ts_stack_version_count(self->stack)!=1)branch(16);
    if(did_reuse)branch(32);
    for (uint32_t i = 0; i < table_entry.action_count; i++) {''')
after('        case TSParseActionTypeRecover: {','violations|=8;')
after('        case TSParseActionTypeAccept: {','++accepted;')
after('    LOG("detect_error lookahead:%s", TREE_NAME(lookahead));','violations|=16;')
after('static bool ts_parser__call_main_lex_fn(TSParser *self, TSLexerMode lex_mode) {','active_stack=self->stack;')
after('static bool ts_parser__call_keyword_lex_fn(TSParser *self) {','active_stack=self->stack;')
p.write_text('extern unsigned slots,reps; extern void *active_stack; extern void branch(unsigned); extern unsigned violations,decisions,accepted; extern void token_done(const void *);\n'+s)
with (out/'src/stack.c').open('a') as f:
    f.write("""
int spine_depth(void *ptr){
    Stack *s=ptr;
    if(s->heads.size!=1)return -1;
    StackHead *h=array_get(&s->heads,0);
    if(h->status!=StackStatusActive || h->summary || h->lookahead_when_paused.ptr)return -2;
    StackNode *q=h->node;
    int d=0;
    while(q!=s->base_node){
        if(!q || q->link_count!=1 || ++d>4096 || q->error_cost)return -3;
        q=q->links[0].node;
    }
    return d;
}
""")
base=here.parent/'serial54/probe.c'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='8c79df3094e05028ed13a3f081c1598e120ae45b8d932efa4e2652331aaad23f'
direct=base.read_text()
projection=direct[direct.index('static void projection'):direct.index('int main(void)')]
(out/'monitor.c').write_text((here/'monitor.c').read_text().replace('/* projection */',projection))
subprocess.run(['cc','-O0','-std=gnu11','-I',out/'go','-I',out/'include','-I',out/'src',out/'src/lib.c',out/'go/parser.c',out/'monitor.c','-o',out/'probe'],check=True)

