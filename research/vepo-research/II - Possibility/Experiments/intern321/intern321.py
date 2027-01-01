from mass320 import *
from visit_proof import reachable
from array import array
def reduce321(V,C,w):
    G={v:set()for v in V}
    for c in C:
        if len(c)==2:G[-c[0]].add(c[1])
    R=reachable(G,w)
    out=set()
    for i,Y in G.items():
        for j in Y:
            assert i not in R[j]
            if not any(j in R[k]for k in Y if k!=j):out.add((-i,j))
    for c in C:
        if len(c)==2:continue
        w.charge("clean",len(c)**2)
        minus={-x for x in c if x<0}
        plus={x for x in c if x>0}
        if any(R[i]&plus for i in minus):continue
        row=[-i for i in minus if not any(i in R[j]for j in minus if j!=i)]
        row.extend(i for i in plus if not R[i]&plus-{i})
        assert min(row)<0<max(row)
        out.add(tuple(sorted(row)))
    return tuple(sorted(out))
def intern(V,C,w,short=False):
    ids={}
    cache={}
    def number(c):
        if c not in ids:
            w.charge('stored',len(c),1000000)
            ids[c]=len(ids)
        return ids[c]
    def solve(C,depth):
        if depth>110:raise OverflowError('depth')
        w['depth']=max(depth,w['depth'])
        w.charge('keys',len(C))
        key=array('I',map(number,C)).tobytes()
        if key in cache:
            w['hits']+=1;return cache[key]
        w.charge('keybytes',len(key),64*1024**2)
        w.charge('branch',1,150000)
        if short:
            weight=Counter()
            for c in C:
                z=1<<max(0,6-len(c))
                for i in c:weight[i]+=z
            vars={abs(i)for i in weight}
            v=max(vars,key=lambda i:((1+weight[i])*(1+weight[-i]),-i))
            size=len(vars)
        else:
            scores=Counter(abs(i)for c in C for i in c)
            v=max(scores,key=scores.get);size=len(scores)
        total=0
        for x in [v,-v]:
            R,n=restrict(C,[x],w)
            if R is None:continue
            k=size-n-len(support(R))
            assert k>=0
            total+=(1<<k)*prod(solve(part,depth+1)for part in split(R,w))
        cache[key]=total
        return total
    R,n=restrict(C,[],w)
    if R is None:return 0
    return (1<<(len(V)-n-len(support(R))))*prod(solve(part,0)for part in split(R,w))
if __name__=='__main__':
    V,C=inputs()
    for j in range(3):
        w=Work()
        U,R=quotient(V,C,w)
        if j:R=reduce321(U,R,w)
        print("input",j,len(U),len(R),sum(map(len,R)),w,flush=True)
        try:
            z=intern(U,R,w,j==2)
            print("answer",j,z,z.bit_length(),w,flush=True)
        except OverflowError as e:print("cap",j,e,w,flush=True)
