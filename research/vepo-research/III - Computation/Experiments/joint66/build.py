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
s=cost.read_text().replace('extern int active_run;', 'extern unsigned chosen[64];').replace('if(forced==comparisons)','if(intervened<forced && chosen[intervened]==comparisons)')
cost.write_text(s)
s=(seed/'experiment.c').read_text().replace('int main(void){','unsigned chosen[64];\nint main(void){').replace('        assert(++calls','''        assert(forced<=64);
        for(unsigned j=0;j<forced;j++){
            assert(scanf("%u",&chosen[j])==1 && chosen[j]>0 && (!j || chosen[j]>chosen[j-1]));
        }
        assert(++calls''')
(tmp/'experiment.c').write_text(s)
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4')
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
