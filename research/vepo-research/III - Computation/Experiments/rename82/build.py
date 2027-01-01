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
after('  StackSliceArray pop = ts_stack_pop_count(self->stack, version, count);','if(pop.size!=1 || initial_version_count!=1)violations|=2;')
s=s.replace('    for (uint32_t i = 0; i < table_entry.action_count; i++) {','''    ++decisions;
    if(table_entry.action_count!=1 || ts_stack_version_count(self->stack)!=1 || did_reuse)violations|=4;
    for (uint32_t i = 0; i < table_entry.action_count; i++) {''')
after('        case TSParseActionTypeRecover: {','violations|=8;')
after('        case TSParseActionTypeAccept: {','++accepted;')
after('    LOG("detect_error lookahead:%s", TREE_NAME(lookahead));','violations|=16;')
p.write_text('extern unsigned violations,decisions,accepted; extern void token_done(const void *);\n'+s)
subprocess.run(['cc','-O0','-std=gnu11','-I',out/'go','-I',out/'include','-I',out/'src',out/'src/lib.c',out/'go/parser.c',here/'monitor.c','-o',out/'probe'],check=True)

