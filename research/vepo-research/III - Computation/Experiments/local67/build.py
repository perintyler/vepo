from pathlib import Path
import sys,subprocess,hashlib,shutil
seed,tmp=map(Path,sys.argv[1:])
here=Path(__file__).parent
for row in (here/'seed.sha').read_text().splitlines():
    sha,f=row.split(maxsplit=1)
    assert hashlib.sha256((seed/f).read_bytes()).hexdigest()==sha
for key in ('src','include'):shutil.copytree(seed/key,tmp/key)
shutil.copyfile(seed/'go.c',tmp/'go.c')
cost=tmp/'src/cost.h'
names='virtual_k,sites,impure,local_runs,local_declines,extensions,head_checks'
s=cost.read_text().replace('extern int active_run;', 'extern unsigned '+names+';')
a=s.index('static inline bool constrain')
b=s.index('static inline bool cmp_score',a)
s=s[:a]+s[a:b].replace('ref_k','virtual_k').replace('bool r=answer(at,kind);','at+=delta*((int64_t)virtual_k-ref_k);\n    bool r=answer(at,kind);')+s[b:]
cost.write_text(s)
p=tmp/'src/parser.c'
s=p.read_text().replace('static bool ts_parser__better_version_exists(', 'static bool raw_better(')
a=s.index('static bool ts_parser__call_main_lex_fn')
p.write_text(s[:a]+(here/'wrap.h').read_text()+s[a:])
p=tmp/'src/stack.c'
p.write_text(p.read_text()+(here/'heads.h').read_text())
s=(seed/'experiment.c').read_text().replace('int main(void){','unsigned '+names+';\nint main(void){')
s=s.replace('        TSParser *p=','''        assert(!detail && !forced);
        virtual_k=ref_k;sites=impure=local_runs=local_declines=extensions=head_checks=0;
        TSParser *p=''')
s=s.replace('        ts_tree_delete(tree);',r'''        fprintf(stderr,"%u %u %u %u %u %u\n",sites,impure,local_runs,local_declines,extensions,head_checks);
        ts_tree_delete(tree);''')
(tmp/'experiment.c').write_text(s)
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4')
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
