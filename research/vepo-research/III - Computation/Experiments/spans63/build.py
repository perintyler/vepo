import sys,hashlib,shutil,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
seed,tmp=map(Path,sys.argv[1:])
for line in (here/'seed.sha').read_text().splitlines():
    sha,name=line.split()
    assert hashlib.sha256((seed/name).read_bytes()).hexdigest()==sha
for d in ['include','src']:shutil.copytree(seed/d,tmp/d)
shutil.copy(seed/'go.c',tmp/'go.c')
shutil.copy(here/'spans.h',tmp/'src')
c=(tmp/'src/cost.h').read_text()
c=c[:c.index('static inline int mass')]+(here/'inner.h').read_text()+c[c.index('static inline bool cmp_score'):]
(tmp/'src/cost.h').write_text('#include "spans.h"\n'+c)
p=(tmp/'src/point.h').read_text()
p=p.replace('extern uint64_t original;','#include "spans.h"\nextern uint64_t original;')
p=p.replace('(unsigned)__builtin_popcountll(p.active & original)','weight(p.active)')
p=p[:p.index('  extern int may_defer')]+p[p.index('  exact(a);'):]
p=p.replace('a.active|b.active','concat(a.active,b.active)').replace('(b.active & ~a.active)||','').replace('a.active & ~b.active','erase_edge(a.active,b.active)')
(tmp/'src/point.h').write_text(p)
s=(seed/'experiment.c').read_text()
s=s[:s.index('static void evaluate_scores')]+(here/'kernel.c').read_text()+s[s.index('int main(void)'):]
s=s.replace('static uint64_t ids[2049],seen;','static uint64_t ids[2049]; static unsigned seen;static bool visited[2049];unsigned lf[2049],joined,segments;')
s=s.replace('if(l->current_position.extent.active & bit)rejects|=4;','')
s=s.replace('l->current_position.extent.active|=bit;','l->current_position.extent.active=concat(l->current_position.extent.active,bit);')
s=s.replace('seen|=bit;','if(bit && !visited[off]){++seen;visited[off]=true;}')
s=s.replace('seen=original=0;', 'memset(visited,0,sizeof(visited));joined=segments=0;seen=original=0;')
s=s.replace('marked<64','marked<2048').replace('ids[i]=UINT64_C(1)<<marked++;','ids[i]=span_of(marked,marked+1);++marked;')
s=s.replace("if(s[i]=='\\n')original|=ids[i];","lf[marked]=lf[marked-1]+(s[i]=='\\n'); if(marked<=64 && s[i]=='\\n')original|=UINT64_C(1)<<(marked-1);")
s=s.replace('prefix[i].active|ids[i]','span_of(0,marked)').replace('__builtin_popcountll(seen)!=marked','seen!=marked')
s=s.replace('        printf("%u %u %u %u %u %u %llu',r'''        fprintf(stderr,"spans %u %u %u %u %u %u ",marked,lf[marked],joined,segments,start_of(result),end_of(result));
        if(marked<=64){
            uint64_t mask=0;
            for(unsigned i=start_of(result);i<end_of(result);i++){assert(i<64);mask|=UINT64_C(1)<<i;}
            result=mask;
        }else original=lf[marked];
        printf("%u %u %u %u %u %u %llu''')
(tmp/'experiment.c').write_text(s)
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4')
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
