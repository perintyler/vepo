from basis492 import *
from pathlib import Path
import ast

def maximal(P,L):
    out={}
    for j,r in enumerate(P):
        keep=set()
        for k in sorted(r,key=lambda k:-k.bit_count()):
            if not k or not r[k]:continue
            L.charge('partial',len(keep))
            if not any(k&m==k for m in keep):
                keep.add(k)
                out[j,k]=abs(r[k])
    return out

def floors(out):
    supports={m for j,m in out}
    return dict(product=len(supports)-1,fan=len(out),updates=sum(m.bit_count() for m in supports),
                owner=max(i for i,k in out),change=2*max(out.values()))

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    F=floors(maximal(P,L))
    print(F,dict(L))
    E=Path(__file__).parent.parent
    z=(E/'zeta496'/'main.log').read_text().split('optimum ')[-1].splitlines()[0]
    r,b=z.rsplit(' ',1)
    val,n,inc,att=ast.literal_eval(r)
    assert measure(convert(P,int(b),L),L)==(val,n,inc,att)
    tables=[ast.literal_eval(line[7:]) for line in (E/'orient497'/'main.log').read_text().splitlines() if line.startswith('arrays ')]
    def constant(t):
        total=sum(k*w for v,(k,w) in t.items() if v not in {'fan','product','degree','owner','change'})
        return total+t['fan'][1]
    assert len(set(map(constant,tables)))==1
    t=tables[-1]
    assert [t[k][0] for k in ('degree','fan','product','owner','change')]==[n,n+1,inc,att,att]
    assert all(t[k][1]==2 for k in F) and t['degree'][1]==1
    print('bytes',constant(t),val,constant(t)+val,all(v>=256 for v in F.values()),dict(L))

if __name__=='__main__':main()
