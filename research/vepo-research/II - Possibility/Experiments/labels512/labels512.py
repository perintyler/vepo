from collections import Counter
from spelling_cost import bits,Work
from spelling_files import pinned
from spelling_roots import polynomial
from spelling_cover import difference
from random import Random

def costs(m,menu,w):
    return {j:polynomial([(a,{x^a:y for x,y in z.items()}) for a,z in m.roots[j]],w) for j in menu}

def filterrows(P,w):
    k=min(P,key=lambda i:(P[i].get(0,0),i))
    R={k:{}}
    for j,a in P.items():
        if j==k:continue
        w.charge('reduce',len(a)+len(P[k]))
        row=difference(a,P[k])
        lower=row.get(0,0)+sum(c for b,c in row.items() if b and c<0)
        if lower<0 or lower==0 and j<k:R[j]=row
    return R

def votes(P,w):
    rank=Counter()
    for a in P.values():
        for m,c in a.items():
            w.charge('votes',m.bit_count())
            for b in bits(m):rank[b]+=abs(c)
    return rank
def split(P,b,w):
    w.charge('cofactor',sum(map(len,P.values())))
    lo={i:{m:c for m,c in a.items() if not m&b} for i,a in P.items()}
    hi={}
    for i,a in P.items():
        h=lo[i].copy()
        for m,c in a.items():
            if m&b:
                h[m^b]=h.get(m^b,0)+c
                if h[m^b]==0:del h[m^b]
        hi[i]=h
    return lo,hi
class Labels:
    def __init__(self,w):
        self.index={}
        self.nodes=[None]
        self.w=w
    def node(self,b,off,on):
        if off==on:return off
        key=b,off,on
        if key not in self.index:
            self.index[key]=len(self.nodes)
            self.nodes.append(key)
        return self.index[key]
    def run(self,root,x):
        while root>0:
            b,a,c=self.nodes[root]
            root=c if x&b else a
        return -root
    def build(self,P,mode):
        w=self.w
        init=votes(filterrows(P,w),w)
        rank=sorted(init,key=lambda b:((-1 if mode!='weak' else 1)*init[b],b))
        def rec(P,depth):
            w.charge('states',1,400000)
            w['depth']=max(w['depth'],depth)
            R=filterrows(P,w)
            if len(R)==1:return -next(iter(R))
            if mode=='local':
                order=votes(R,w)
                b=max(order,key=lambda i:(order[i],-i))
            else:
                mask=0
                for row in R.values():
                    for s in row:mask|=s
                b=next(i for i in rank if mask&i)
            lo,hi=split(R,b,w)
            return self.node(b,rec(hi,depth+1),rec(lo,depth+1))
        return rec(P,0)
def direct(P,x):
    return min(P,key=lambda j:(sum(c for a,c in P[j].items() if not a&x),j))

def main():
    build=Work()
    paths,pairs,stable,T,M,menus=pinned(build)
    print('model',dict(build))
    for mode in ('fixed','local','weak'):
        rng=Random(512)
        w=Work()
        dag=Labels(w)
        count=0
        try:
            for n,m in M.items():
                P=costs(m,menus[n],w)
                start=len(dag.nodes)
                root=dag.build(P,mode)
                nnew=len(dag.nodes)-start
                if nnew>50:print(mode,n,nnew,w['states'])
                for x in [0,m.optional]+[rng.getrandbits(len(paths)) for _ in range(20)]:
                    expected=min(menus[n],key=lambda j:sum(z[a&x] for a,z in m.roots[j]))
                    assert dag.run(root,x)==direct(P,x)==expected
                    count+=1
        except OverflowError as e:print('limit',mode,n,e)
        print(mode,'total',len(dag.nodes)-1,count,dict(w))
if __name__=='__main__':main()
