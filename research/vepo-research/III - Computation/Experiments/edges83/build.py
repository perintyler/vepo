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
base=here.parent/'serial54/probe.c'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='8c79df3094e05028ed13a3f081c1598e120ae45b8d932efa4e2652331aaad23f'
direct=base.read_text()
projection=direct[direct.index('static void projection'):direct.index('int main(void)')]
(out/'edge.c').write_text((here/'edge.c').read_text().replace('/* projection */',projection))
subprocess.run(['cc','-O0','-std=gnu11','-I',out/'go','-I',out/'include','-I',out/'src',out/'src/lib.c',out/'go/parser.c',out/'edge.c','-o',out/'probe'],check=True)

