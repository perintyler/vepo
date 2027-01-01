from source import scan,lines,fetch
from collections import Counter,defaultdict
from itertools import permutations,product,combinations
from pathlib import Path
from order_blocks import Work
import sys,json

class Pair:
    def __init__(self,files,w):
        self.w=w
        self.paths=P=sorted(set().union(*files))
        self.V=V={i for i,p in enumerate(P)if files[0].get(p,b'')!=files[1].get(p,b'')}
        D=defaultdict(lambda:[[],[]])
        U=defaultdict(set)
        self.locations=defaultdict(list)
        for t,d in enumerate(files):
            for i,p in enumerate(P):
                buf=d.get(p,b'')
                w.charge("scan",len(buf))
                for z,line in enumerate(lines(buf),1):
                    for n,head in scan(line):
                        w.charge("tokens",1)
                        if head:D[n][t].append((i,line))
                        else:
                            U[n,i,line].add(t)
                            self.locations[n,i,line].append((t,z))
        self.defs={n:row for n,row in D.items()if all(len(a)<=1 for a in row)}
        self.uses={k:s for k,s in U.items()if k[0]in self.defs and all(self.defs[k[0]][t]for t in s)}
        self.tags=defaultdict(set)
        for n,row in self.defs.items():
            scope={i for b in row for i,line in b}&V
            self.derive(scope,None,lambda x:len(self.providers(n,x))<=1)
        for k in self.uses:
            n,i,line=k
            scope=({p for b in self.defs[n]for p,r in b}|{i})&V
            self.derive(scope,k,lambda x:self.valid(k,x))

    def providers(self,n,x):
        return [(i,r)for t,b in enumerate(self.defs[n])for i,r in b if x.get(i,0)==t]

    def valid(self,k,x):
        n,i,line=k
        return x.get(i,0)not in self.uses[k]or any(
            h in self.defs[n][t]for h in self.providers(n,x)for t in self.uses[k])

    def derive(self,scope,key,predicate):
        assert len(scope)<=3
        rows=[dict(zip(scope,bits))for bits in product(range(2),repeat=len(scope))]
        good=[x for x in rows if predicate(x)]
        self.w.charge("rows",len(rows))
        if len(rows)==len(good):return
        arcs=[(i,j)for i,j in permutations(scope,2)if all(x[i]<=x[j]for x in good)]
        assert all((x in good)==all(x[i]<=x[j]for i,j in arcs)for x in rows)
        for arc in arcs:self.tags[arc].add(key)

    def check(self,new):
        self.w.charge('checks',len(self.defs)+len(self.uses))
        x=dict.fromkeys(new,1)
        assert all(len(self.providers(n,x))<=1 for n in self.defs)
        return {k for k in self.uses if not self.valid(k,x)}

    def schedule(self,omit):
        reach={i:1<<i for i in self.V}
        for (i,j),keys in self.tags.items():
            if keys-omit:reach[i]|=1<<j
        for j in self.V:
            self.w.charge('closure',len(self.V))
            for i in self.V:
                if reach[i]>>j&1:reach[i]|=reach[j]
        groups=defaultdict(list)
        for i in sorted(self.V):groups[reach[i]].append(i)
        return [groups[m]for m in sorted(groups,key=lambda m:(m.bit_count(),m))]
def real(folder):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    ids=['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','d6036f206787580a4b0f6d8548b43e1579589ecf']
    return Pair([fetch(ix,folder,r)for r in ids],Work())
def witness(p):
    targets=[(3,174),(134,131),(139,143),(141,133),(148,169),(179,165)]
    keys=[]
    for edge in targets:
        k,=p.tags[edge]
        assert k is not None
        keys.append(k)
    assert len(set(keys))==6
    return targets,keys
if __name__=='__main__':
    p=real(sys.argv[1])
    print('shape',len(p.paths),len(p.V),len(p.uses),len(p.tags))
    for i,s in enumerate(p.paths):print('file',i,s)
    targets,keys=witness(p)
    for edge,k in zip(targets,keys):
        n,i,line=k
        print('remove',edge,p.paths[i],p.locations[k],n,line)
        print('providers',[(t,p.paths[j],r)for t,row in enumerate(p.defs[n])for j,r in row])
    minima=[75,73,70,68,66,61,36]
    for size in range(7):
        costs=Counter(max(map(len,p.schedule(set(G))))for G in combinations(keys,size))
        print("subsets",size,costs)
        assert min(costs)>=minima[size]
    assert max(map(len,p.schedule(set())))==75
    steps=p.schedule(set(keys))
    assert max(map(len,steps))==36
    X=set()
    assert not p.check(X)
    used=set()
    for j,row in enumerate(steps):
        assert not X.intersection(row)
        X.update(row)
        broken=p.check(X)
        assert broken<=set(keys)
        used.update(broken)
        print('step',j,row,sorted(keys.index(k)for k in broken))
    assert X==p.V and not broken and used==set(keys)
    print("work",p.w)
