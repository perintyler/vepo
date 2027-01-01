from collections import Counter,defaultdict
from itertools import combinations,product
from math import prod
from source import lines,scan
from trial174 import triples174
from order_blocks import Work
from products import bits
from atomic_groups import union
import sys,json

def inputs(args):
    cases=list(triples174(args))[::-1]
    return [(r[i],f[i])for t,r,f in cases for i in (0,1)],[(t,r[2],f[2])for t,r,f in cases]

def generate(data,w):
    paths=sorted(set.union(*(set(d)for d in data)))
    D=[[d.get(p,b'')for d in data]for p in paths]
    F=(1<<len(data))-1
    records=[]
    declarations=defaultdict(list)
    uses=defaultdict(int)
    for i,row in enumerate(D):
        variants=defaultdict(int)
        for j,v in enumerate(row):variants[v]|=1<<j
        for v,m in variants.items():
            w.charge('scanbytes',len(v))
            for line in lines(v):
                w.charge('records',1)
                for name,head in scan(line):
                    if head:declarations[name].append((i,line,m))
                    else:uses[name,i,line]|=m
    unique={}
    boxes=set()
    def add(pairs):
        w.charge('candidate',1)
        z={}
        for i,m in pairs:z[i]=z.get(i,F)&m
        if all(z.values()):
            B=tuple(sorted((i,m)for i,m in z.items()if m!=F))
            assert B
            boxes.add(B)
    for name,sites in declarations.items():
        if union(m for i,r,m in sites).bit_count()!=sum(m.bit_count()for i,r,m in sites):continue
        single=defaultdict(int)
        for i,r,m in sites:single[i,r]|=m
        unique[name]=single
        for ((i,r,p),(j,s,q))in combinations(sites,2):
            if i!=j:add([(i,p),(j,q)])
    for (name,i,line),m in uses.items():
        if name not in unique:continue
        u=unique[name]
        if m&~union(u.values()):
            w['exempt']+=1
            continue
        bad={i:m}
        for (j,r),p in u.items():
            if p&m:bad[j]=bad.get(j,F)&~p
        add(bad.items())
    w['names']=len(declarations)
    w['unique']=len(unique)
    w['uses']=len(uses)
    assert len(boxes)<200000
    return paths,D,sorted(boxes),unique,uses

def valid(X,unique,uses):
    sig={}
    for name,options in unique.items():
        chosen=[m for (i,line),m in options.items()if m>>X[i]&1]
        if len(chosen)>1:return False
        sig[name]=chosen[0]if chosen else 0
    for (name,i,line),m in uses.items():
        if name in unique and m>>X[i]&1 and not m&~union(unique[name].values()):
            if not m&sig[name]:return False
    return True

def violation(X,B):
    return next((b for b in B if all(m>>X[i]&1 for i,m in b)),None)

def no_lattice(D,B):
    # Look for a violation under meet with a constant donor, using a legally changed file.
    size=len(D)
    for j in range(len(D[0])):
        for i in range(size):
            for k in range(len(D[0])):
                x=[j]*size
                x[i]=k
                if violation(x,B):continue
                for z in range(len(D[0])):
                    for op in (min,max):
                        y=[op(t,z)for t in x]
                        bad=violation(y,B)
                        if bad:return j,i,k,z,op.__name__,bad
if __name__=='__main__':
    donors,targets=inputs(sys.argv[1:])
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    print([r for r,d in donors])
    print([(t,r)for t,r,d in targets])
    print(paths)
    print('shape',len(paths),prod(len(set(row))for row in D),len(B),Counter(map(len,B)),w)
    for j in range(len(donors)):
        X=[j]*len(D)
        assert not violation(X,B) and valid(X,u,uses)
    print('witness',no_lattice(D,B))
    print('graph',json.dumps(B))
