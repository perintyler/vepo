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
s=cost.read_text()
cost.write_text('#include <stdio.h>\n'+s[:s.index('static inline bool cmp_score')]+(here/'decision.h').read_text())
s=(seed/'experiment.c').read_text()
s=s[:s.index('static void evaluate_scores')]+'unsigned width_k,ref_k,L,H,forced,detail,intervened,checks;\nint main(void){\n'+s[s.index('    unsigned calls=0;'):]
s=s.replace('scanf("%u",&total)==1','scanf("%u %u %u",&total,&detail,&forced)==3')
s=s.replace('        TSParser *p=ts_parser_new();','''        width_k=H=marked;ref_k=lf[marked];L=checks=intervened=0;
        assert(marked>0);unsigned runs=0;
        for(unsigned i=0;i<total;i++)if(ids[i] && (!i || !ids[i-1]))runs++;
        assert(runs==1);
        TSParser *p=ts_parser_new();''')
s=s[:s.index('        fprintf(stderr,"live')]+s[s.index('        uint64_t result=projection'):]
s=s[:s.index('        fprintf(stderr,"spans')]+r'''        if(result && result!=span_of(0,marked))rejects|=131072;
        assert(L<=ref_k && H>=ref_k);
        printf("%u %u %u %u %u %u %u %u %u %u %u\t%s\n",rejects,ref_k,L,H,result!=0,steps,ops,checks,comparisons,variable,intervened,label);
        ts_tree_delete(tree);ts_parser_delete(p);
    }
    assert(feof(stdin));
}
'''
(tmp/'experiment.c').write_text(s)
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4')
subprocess.run(['cc','-O0','-std=gnu11','-I',tmp/'include','-I',tmp/'src','-I',go/'src',tmp/'src/lib.c',tmp/'go.c',tmp/'experiment.c','-o',tmp/'probe'],check=True)
