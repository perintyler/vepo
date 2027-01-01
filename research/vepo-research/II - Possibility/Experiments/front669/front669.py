from prepare668 import *
from itertools import combinations,permutations
def add(a,b):return tuple(i+j for i,j in zip(a,b,strict=True))
def dot(a,b):return sum(i*j for i,j in zip(a,b,strict=True))
zero=(0,0,0)
basis=((1,0,0),(0,1,0),(0,0,1))

def support(cost,points,w):
    vectors=[tuple(i-j for i,j in zip(other,cost)) for other in points if other!=cost]+list(basis)
    result=zero
    for a,b in combinations(vectors,2):
        w.charge("geometry",len(vectors))
        n=tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
        if sum(n)==0:continue
        if sum(n)<0:n=tuple(-i for i in n)
        if all(dot(n,c)>=0 for c in vectors):result=add(result,n)
        if min(result)>0:
            assert all(dot(cost,result)<=dot(q,result) for q in points)
            return result

def front(start,weights,w):
    memo={}
    def make(c,fixed,ch,alt):
        w.charge('terms',1,150000)
        w.charge('arcs',len(ch),400000)
        w.charge('cells',len(fixed)+3,2000000)
        count=sum(z[1] for z in ch) if alt else prod(z[1] for z in ch)
        return c,count,fixed,ch,alt
    unit=make(zero,frozenset(),[],False)
    def pareto(nodes):
        by=defaultdict(list)
        for node in nodes:
            w.charge('combos',1,200000)
            by[node[0]].append(node)
        out={}
        for cost,group in by.items():
            w.charge('pareto',len(by))
            if any(other!=cost and all(i<=j for i,j in zip(other,cost)) for other in by):continue
            out[cost]=group[0] if len(group)==1 else make(cost,frozenset(),group,True)
        return out
    def visit(rows,depth):
        if depth>450:raise OverflowError("depth")
        if rows in memo:return memo[rows]
        w.charge('calls',1,150000)
        w.charge('cells',sum(map(len,rows)),2000000)
        memo[rows]=branch(rows,depth)
        return memo[rows]
    def assign(rows,pins,d):
        state=propagate(rows,pins,w)
        if not state:return {}
        z,res=state
        _,rest=reach(res,w)
        tail=visit(rest,d+1)
        if not z:return tail
        vec=tuple(sum(weights[t][k] for t in z) for k in range(3))
        return {add(vec,c):make(add(vec,c),z,[node],False) for c,node in tail.items()}
    def branch(rows,d):
        wrong=[e for e in rows if min(e)>0]
        if not wrong:return {zero:unit}
        parts=list(split(rows,w))
        if len(parts)>1:
            out={zero:unit}
            for y,part in parts:
                child=visit(part,d+1)
                out=pareto(make(add(a,b),frozenset(),[u,v],False) for a,u in out.items() for b,v in child.items())
            return out
        clause=min(wrong,key=lambda e:(len(e),sorted(e)))
        freq=Counter(t for r in wrong for t in r)
        bit=min(clause,key=lambda i:(-freq[i],i))
        return pareto(node for t in [bit,-bit] for node in assign(rows,{t},d).values())
    _,start=reach(start,w)
    return assign(start,{i for e in start if len(e)==1 for i in e},0)
def solve3(V,F,K,x,w):
    G,P,L=extension(V,F,K,x)
    costs={i:basis[2] for i in V}|{i:basis[0] for i in P.values()}|{i:(0,n,0) for i,n in L.items()}
    return front(G,costs,w)

def study(p,j,V,B,T,D,x,r,K):
    w=Work()
    ans=solve3(V,flips(B,T,D,x),K,x,w)
    lex={min(ans,key=lambda c:tuple(c[i] for i in perm)) for perm in permutations(range(3))}
    for c,node in sorted(ans.items()):
        found=set()
        for k in range(node[1]) if node[1]<=500 else [0,node[1]//2,node[1]-1]:
            z=select(node,k)&V
            assert z not in found
            found.add(z)
            y=toggle(x,z)
            assert valid(y,B|T) and labels(x,D)==labels(y,D)
            assert price(V,K,x,z)==c
        print('point',json.dumps([p,j,c,node[1],c in lex,support(c,ans,w),sorted(select(node,0)&V)]))
    print('summary',p,j,len(ans),len(lex),sum(v[1] for v in ans.values()),dict(w))
if __name__=='__main__':
    K=dict(records())
    for a in samples():study(*a,K[a[0]])
