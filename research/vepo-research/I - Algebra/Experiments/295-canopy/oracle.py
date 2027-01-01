from canopy import size,profile,single,_options,_blocks
from pooled import project,join,profiles
from pilot import trees,forests
from thicket import numeric
from itertools import product
from functools import cache
def strip(t):
    return tuple(sorted(strip(x) for x in t[1]))
def paths(t,p=(0,)):
    yield p
    for j,c in enumerate(t):yield from paths(c,(*p,j))
def under(p,q):return q[:len(p)]==p
def literal(t):
    keys=tuple(paths(t))
    top=[p for p in keys if any(p!=q and under(p,q) for q in keys)]
    table=[]
    # -1 file at node, or 0,1,2 fresh offshoots there.
    for a in product((0,1,2,-1),repeat=len(keys)):
        if any(k==-1 and any(y and q!=p and under(p,q) for q,y in zip(keys,a))
               for p,k in zip(keys,a)):continue
        ok=all(k==0 or (k>0 and p in top) for p,k in zip(keys,a))
        table.append((ok,*(sum(abs(k) for p,k in zip(keys,a) if under(q,p)) for q in keys),
                      *(k==-1 for p,k in zip(keys,a) if p in top)))
    return table
# Enumerate raw first batches and all residual restrictions without using tree structure.
states=0
def direct(table,r):
    q=len(table[0])-1
    @cache
    def solve(indices,k):
        global states
        assert states<1000000
        states+=1
        if len({table[i][0] for i in indices})==1:return ((0,)*(k+1),)
        if not k:return ()
        from pooled import pareto
        out=[]
        active=[j for j in range(1,q+1) if len({table[i][j] for i in indices})>1]
        for mask in range(1<<len(active)):
            ask=[j for i,j in enumerate(active) if mask>>i&1]
            blocks={}
            for i in indices:blocks.setdefault(tuple(table[i][j] for j in ask),[]).append(i)
            results=[solve(tuple(row),k-1) for row in blocks.values()]
            if not all(results):continue
            cost=max(min(map(max,res)) for res in results)
            for v in results[0]:out.append((len(ask)+cost,*(len(ask)+a for a in v)))
        return pareto(out)
    result=solve(tuple(range(len(table))),r)
    solve.cache_clear()
    return result
compared=0
for n in range(1,9):
    for t in trees(n):
        x=strip(t)
        assert min(max(p) for p in profile(x,n))==numeric((t,))
        if n<=4:
            data=literal(x)
            for r in range(1,5):
                a=direct(data,r)
                assert a==profile(x,r),(n,x,r,a,profile(x,r))
                compared+=1
    print(n,states,compared,_options.cache_info().currsize,_blocks.cache_info().currsize,flush=True)
examples={}
for n in range(1,9):
    for row in forests(n):
        p=((0,0,0,0),)
        for t in row:p=join(p,profile(strip(t),3))
        examples.setdefault(p,n)
print('examples',len(examples))
cases=gaps=0
least=999
for a,x in examples.items():
    for b,y in examples.items():
        if x+y>=10 or a>=b or project(a)!=project(b):continue
        for c,z in examples.items():
            if x+y+z>10:break
            cases+=1
            if project(join(a,c))!=project(join(b,c)):
                gaps+=1
                least=min(least,x+y+z)
print('comparisons gaps least',cases,gaps,least)
assert least==10
