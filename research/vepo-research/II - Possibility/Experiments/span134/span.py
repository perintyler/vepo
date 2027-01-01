from conditional import *
from principal import partition
from math import lcm
from itertools import permutations
from types import SimpleNamespace

def compress(f,domain,perm,policy):
    scale=lcm(2,*range(1,1+domain.bit_count()))
    t=SimpleNamespace(old=Counter(),new=Counter(),U=domain,n=domain.bit_count())
    extra=0
    pos={b:i for i,b in enumerate(perm)}
    for rev,(bag,out) in enumerate([(f.old,t.old),(f.new,t.new)]):
        for m,weight in bag.items():
            if rev and m&~domain:continue
            a=m&domain
            if not a:continue
            k=a.bit_count()
            p=[pos[b] for b in bits(a)]
            contiguous=max(p)-min(p)+1==k
            if not policy(k,contiguous):
                out[a]+=scale*weight
            else:
                for j in bits(a):out[j]+=scale//k*weight
                extra+=weight*(k-1)*(scale//2)
    t.total=t.old.total()
    t.cost=lambda x:Family.cost(t,x)
    assert t.cost(0)==0 and t.cost(domain)==scale*f.cost(domain)
    return t,extra,scale
def series():
    for tag,path in inputs():
        if tag not in tags:continue
        f,_,L=get(tag)
        b,(lo,avoid,*_),c=next(boundary(f,plan(tag),L,Counter()))
        perm=[x^y for x,y in zip(path,path[1:]) if (x^y)&lo]
        yield tag,f,lo,perm
def policies():
    return {'all':lambda k,c:True,'tight':lambda k,c:c,'large':lambda k,c:c and k>=10}
def chain(t,w):
    return [0]+partition(t,0,t.U,w)+[t.U]
def measure():
    for tag,f,lo,perm in series():
        for name,p in policies().items():
            t,e,d=compress(f,lo,perm,p)
            w=Counter()
            try:
                parts=chain(t,w)
                sizes=[(x^y).bit_count() for x,y in zip(parts,parts[1:])]
                before=sum(map(f.cost,accumulate(perm,or_)))
                rounded=(e+sum(map(t.cost,accumulate(perm,or_))))/d
                print(tag,name,before,round(rounded,2),max(sizes),Counter(sizes),w,flush=True)
            except OverflowError as ex:print(tag,name,'cap',ex,w)
if __name__=='__main__':measure()
