from align import *
from line_edits import compile_family
from collections import Counter
from pathlib import Path
import sys,json
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'obligations11'))
from source import fetch,pins,lines,direct

def triples():
    refs=(base/'search14'/'pins.txt').read_text().splitlines()
    for name,frame,indices,folder,directory in [('021',pins,[0,2,1],'obligations11',sys.argv[1]),('604',refs,[6,0,4],'search14',sys.argv[2]),('513',refs,[5,1,3],'search14',sys.argv[2])]:
        index=json.loads((base/folder/'sources.json').read_bytes())
        a,b,t=(fetch(index,directory,frame[i]) for i in indices)
        assert max(sum(map(len,d.values())) for d in [a,b,t])<=16*1024**2
        yield name,a,b,t

def bad(f,k):
    return [c for c in f.clauses if not any(bool(k&(1<<(abs(v)-1)))==(v>0) for v in c)]

def trial(a,b,t):
    f=compile_family(a,b)
    paths=group(f)
    counts=Counter(hunks=len(f.gains),clauses=len(f.clauses),blocks=len(f.blocks))
    choose=0
    def charge(r,n,label):
        counts[label]+=r
        counts['words']+=r*((n+63)//64)
        counts['cells']+=r*n
        assert counts['words']<=200000000 and counts['pair']+counts['rescore']<=400000 and counts['emitted']<=350000,counts
    keys=sorted(paths.keys()|t.keys())
    for p in keys:
        items=paths.get(p,[])
        x,y,z=[lines(d.get(p,b'')) for d in (a,b,t)]
        assert max(map(len,(x,y,z)))<=15000
        n=len(z)
        m=matches(z)
        def score(w):
            if w==z: return 0
            charge(len(w),n,'pair')
            return pair(w,m,n)
        dx=score(x)
        dy=score(y) if x!=y else dx
        counts.update(dict(old=dx,new=dy,file=min(dx,dy),paths=1))
        if dx==0 or x==y:
            d,k=dx,0
        elif dy==0:
            d,k=dy,sum(bit for bit,_ in items)
        else:
            r=sum(len(w) for _,words in items for w in words)
            joins=sum(bool(bit) for bit,_ in items)
            counts['joins']+=joins*(n+1)
            counts['joint_paths']+=1
            counts['peak_bits_bytes']=max(counts['peak_bits_bytes'],(r+joins+len(m))*((n+8)//8))
            assert counts['joins']<=20000000 and counts['peak_bits_bytes']<=96*1024**2
            charge(r,n,'emitted')
            counts['dag_cells']+=r*n
            d,k=nearest(items,m,n)
        assert d<=min(dx,dy)
        counts.update(dict(opt=d,improved=int(d<min(dx,dy))))
        choose|=k
    witness=f.materialize(choose)
    score=0
    for p in keys:
        w,z=[lines(d.get(p,b'')) for d in (witness,t)]
        if w!=z:
            charge(len(w),len(z),'rescore')
            score+=pair(w,matches(z),len(z))
    assert score==counts['opt']
    violations=bad(f,choose)
    assert direct(a,b)(witness)==(not violations)
    counts.update(dict(selected=choose.bit_count(),violations=len(violations)))
    print(dict(counts),hex(choose),violations,flush=True)
if __name__=='__main__':
    for name,a,b,t in triples():
        print(name,flush=True)
        trial(a,b,t)
