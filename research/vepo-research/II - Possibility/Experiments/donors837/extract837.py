from earlier836 import *
from pathlib import Path
import sys
if __name__=='__main__':
    prior=list(map(json.loads,(E/'main.log').read_text().splitlines()))
    with reader() as binary:
        for (i,refs,sources),r in zip(cases(Path(sys.argv[1]),binary),prior,strict=True):
            assert refs==r['refs']
            p=SourceSpace(*sources,binary)
            inv=Grounded(p,binary)
            code,V,B,F,D,K,extra=instance(p,inv)
            assert all(code==t['mapping'] and len(K)==t['labels'] for t in r['results'])
            print(json.dumps(dict(code=code,refs=refs,V=sorted(V),B=B,F=F,D=D,K=K,inputs=[t['active'] for t in r['results']],key=r['key']),sort_keys=True),flush=True)
            del p,inv
            gc.collect()
