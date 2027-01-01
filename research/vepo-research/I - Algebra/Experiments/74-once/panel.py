from git_line_order import lines,matches,load
from anchors import optimum,gaps,decode
from collections import Counter
from itertools import islice

def earliest(a,b):
    # independent table for maximum length and lex-first anchor word.
    row=[()]*(len(b)+1)
    for x in reversed(a):
        new=[()]*(len(b)+1)
        for j in reversed(range(len(b))):
            new[j]=(x,)+row[j+1] if x==b[j] else min([new[j+1],row[j]],key=lambda w:(-len(w),w))
        row=new
    i=j=0
    chain=[]
    for token in row[0]:
        i=a.index(token,i)
        j=b.index(token,j)
        chain.append((i,j))
        i+=1
        j+=1
    return chain

from frame import frame_binary
from branch_map import branch_map
from itertools import product
def spell(plan,bits):
    it=iter(bits)
    return sum((g[next(it)] if len(g)>1 else g[0] for g in plan),())
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
stats={i:Counter() for i in (1,3,999)}
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        groups=[tuple(dict.fromkeys(w+marker for w in pair)) for pair,marker in gaps(a,b,earliest(a,b))]
        from once import compile_once,_emit
        def pack(P):
            out=[]
            for g in P:
                if out and len(out[-1])==len(g)==1:
                    out[-1]=(out[-1][0]+g[0],)
                else: out.append(g)
            return out
        def cost(P):
            return sum(41+sum(4+len(x) for w in (g if len(g)==1 else g[1:]) for x in w) for g in P)
        def nbits(P):
            return sum(len(g)==3 for g in P)
        for k in (1,3,999):
            j=0
            p=[]
            for g in groups:
                if len(g)==1:p.append(g)
                else:
                    p.append((j%k,*g))
                    j+=1
            raw=pack(p)
            got=compile_once(raw,41,token_cost=lambda x:4+len(x),work=C)
            D=stats[k]
            D.update(cases=1,initial=cost(raw),initial_tests=j)
            D[got.reason]+=1
            if got.plan is not None:
                plan=got.plan
                assert len({g[0] for g in plan if len(g)==3})==nbits(plan)
                if k<999:
                    for bits in product((0,1),repeat=min(j,k)):
                        x={i for i,b in enumerate(bits) if b}
                        assert _emit(raw,x)==_emit(plan,x)
                else:
                    assert nbits(plan)==j
                    r=branch_map(groups)
                    q=branch_map(g if len(g)==1 else g[1:] for g in plan)
                    m=sorted((g[0],i) for i,g in enumerate([h for h in plan if len(h)==3]))
                    assert r.accepts(q,[(i,0) for name,i in m])
                D.update(before=cost(raw),after=cost(plan),old_tests=j,new_tests=nbits(plan),
                         cheaper=cost(plan)<cost(raw),larger=cost(plan)>cost(raw),fewer=nbits(plan)<j,
                         tradeoff=cost(plan)>cost(raw) and nbits(plan)<j)
                D['retained_cost']+=min(cost(raw),cost(plan))
            else:
                assert k==3
                D['retained_cost']+=cost(raw)
        C['cases']+=1
        assert C['terms']<10000000
print(C)
for k,c in stats.items():print(k,c)
