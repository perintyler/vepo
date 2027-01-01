"""Positive implications only. Synchronized distributions under distinct relaxations."""
from collections import defaultdict
from contract import Contract
from bucket import *

def canonical(vertices,edges):
    reach={i:set() for i in vertices}
    for i,j in edges: reach[i].add(j)
    for i in sorted(vertices):
        for x in vertices:
            if i in reach[x]: reach[x]|=reach[i]
    arcs=set()
    for x in vertices:
        tied={y for y in reach[x] if x!=y and x in reach[y]}
        if tied: arcs.update((x,y) for y in tied)
        succ=reach[x]-tied-{x}
        for y in succ:
            if not any(z!=y and y in reach[z] and z not in reach[y] for z in succ):
                arcs.add((x,y))
    return frozenset(arcs)

class Paired(Contract):
    def compute(self,r,e):
        r,e,sizes=simplify(r,e,support(r+e))
        prior={}
        for v,m in sizes.items():
            vals={(2*k-m)*(2*self.n+1)-m:comb(m,k) for k in range(m+1)}
            _,prior[v]=self.intern({(x,x):z for x,z in vals.items()})
        old=canonical(prior,{(-i,j) for i,j in r})
        new=canonical(prior,{(-i,j) for i,j in r+e})
        out=self.reduce(prior,old,new)
        ans=Counter({s:z<<(self.n-sum(sizes.values())) for s,z in out.items()})
        assert sum(ans.values())==1<<self.n and min(ans)>=0
        return ans

    def reduce(self,d,old,new):
        self.charge()
        pred=[{v:set() for v in d} for _ in range(2)]
        succ=[{v:set() for v in d} for _ in range(2)]
        for j,edges in enumerate((old,new)):
            for x,y in edges:
                succ[j][x].add(y)
                pred[j][y].add(x)
        relevant={x for edge in old^new for x in edge}
        for v,idx in d.items():
            if any(a!=b for (a,b),z in self.prior[idx]): relevant.add(v)
        todo=list(relevant)
        while todo:
            x=todo.pop()
            for y in (pred[0][x]|pred[1][x]|succ[0][x]|succ[1][x])-relevant:
                relevant.add(y)
                todo.append(y)
        if len(relevant)<len(d):
            scale=1
            for v in set(d)-relevant:
                scale*=sum(z for _,z in self.prior[d[v]])
            sub={v:d[v] for v in relevant}
            self.work['dropped']+=len(d)-len(sub)
            ans=self.reduce(sub,frozenset(e for e in old if e[0] in relevant),
                               frozenset(e for e in new if e[0] in relevant)) if sub else {0:1}
            return {k:scale*z for k,z in ans.items()}
        if not d: return {0:1}
        # Each profile class gives one fixed successor/predecessor choice per graph.
        def choose(j,x,w):
            p,q=pred[j][x],succ[j][x]
            if w==0: return 0
            if p&q: return min(p&q)
            neighbors=q if w>0 else p
            if len(neighbors)>1: return -1
            return next(iter(neighbors),0)
        options=[]
        for x,idx in d.items():
            table=self.prior[idx]
            groups=defaultdict(dict)
            for pair,z in table:
                targets=tuple(choose(i,x,pair[i]) for i in range(2))
                groups[targets][pair]=z
            if all(-1 in k for k in groups): continue
            # Joint transfer may be done without conditioning if both contributions
            # are determined by one common variable and the offset is fixed.
            simple=True
            recipient=set()
            offsets=set()
            for t,group in groups.items():
                recipient.update(set(t)-{0})
                for a,b in group:
                    offsets.add((a if not t[0] and a>0 else 0)-(b if not t[1] and b>0 else 0))
            simple=len(recipient)<=1 and -1 not in recipient and len(offsets)==1
            size=len(pred[0][x])+len(succ[0][x])+len(pred[1][x])+len(succ[1][x])
            score=(0 if simple else 1 if all(-1 not in k for k in groups) else 2,
                   -size,len(table),x)
            options.append((score,groups,simple))
        if not options:
            self.work['terminal']+=1
            self.work['width']=max(self.work['width'],len(d))
            if len(d)>12: print(sorted(old),sorted(new),{x:self.prior[i] for x,i in d.items()}); raise Stop('width')
            vs=sorted(d)
            allowed=[]
            for graph in (old,new):
                rows=[]
                for i in range(1<<len(vs)):
                    self.charge()
                    yes={x for j,x in enumerate(vs) if i>>j&1}
                    if all(a not in yes or b in yes for a,b in graph):
                        rows.append([j for j,x in enumerate(vs) if x in yes])
                allowed.append(rows)
            result=Counter()
            for entries in product(*(self.prior[d[v]] for v in vs)):
                self.charge(sum(map(len,allowed)))
                delta=sum((1-2*j)*max(sum(entries[h][0][j] for h in row) for row in allowed[j]) for j in (0,1))
                z=1
                for _,cnt in entries: z*=cnt
                result[delta]+=z
            return result

        (_,_,_,x),groups,simple=min(options)
        key=None
        if not simple:
            key=(tuple(sorted(d.items())),old,new)
            if key in self.memo:
                self.work['hit']+=1
                return self.memo[key]
            if self.work['cases']>=99900: raise Stop('profiles')
            self.store(len(d)+len(old)+len(new))
            self.work['cases']+=1
        else: self.work['direct']+=1
        sub=d.copy()
        del sub[x]
        def project(g,j):
            taken={e for e in g if x not in e}
            more={(a,b) for a in pred[j][x] for b in succ[j][x] if a!=b}
            return canonical(sub,taken|more) if more-taken else frozenset(taken)
        left=project(old,0)
        right=project(new,1)
        result=Counter()
        def send(target,transfer):
            # transfer defined by (constant difference, old weight, new weight)
            shadow=sub.copy()
            combined=Counter()
            scale=1
            byoffset=defaultdict(Counter)
            for (delta,a,b),z in transfer.items():
                byoffset[delta][a,b]+=z
            for delta,table in byoffset.items():
                if target:
                    combined=Counter()
                    for (p,q),h in self.prior[sub[target]]:
                        for (a,b),z in table.items():
                            self.charge()
                            combined[p+a,q+b]+=h*z
                    scale,shadow[target]=self.intern(combined)
                else:
                    scale=sum(table.values())
                for k,v in self.reduce(shadow,left,right).items():
                    result[k+delta]+=scale*v

        same=defaultdict(Counter)
        for (u,v),table in groups.items():
            if -1 in (u,v):
                # Leave x in place in this sign branch. Every remaining weight
                # disables this choice, so a different variable must be next.
                scale,idx=self.intern(table)
                for k,h in self.reduce({**d,x:idx},old,new).items():
                    result[k]+=scale*h
                continue
            if u and v and u!=v:
                for (a,b),z in table.items():
                    shadow=sub.copy()
                    for i,add in ((u,(a,0)),(v,(0,b))):
                        factor,shadow[i]=self.intern({(p+add[0],q+add[1]):h for (p,q),h in self.prior[sub[i]]})
                        assert factor==1
                    for k,h in self.reduce(shadow,left,right).items():
                        result[k]+=z*h
                continue
            for (a,b),z in table.items():
                delta=(max(0,a) if not u else 0)-(max(0,b) if not v else 0)
                same[u or v][delta,a if u else 0,b if v else 0]+=z
        if simple and 0 in same and len(same)==2:
            same[next(k for k in same if k)].update(same.pop(0))
        for t,transfer in same.items(): send(t,transfer)
        if key:
            self.store(2*len(result))
            self.memo[key]=result
        return result

if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    c=Paired(n)
    try: summary(c.compute(r,e),n)
    except Stop as error: print('capped',error)
    print(dict(c.work))
