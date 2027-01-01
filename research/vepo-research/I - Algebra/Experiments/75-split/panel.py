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
stats={i:Counter() for i in (1,3)}
from split import optimize_linked
aux={m:Counter() for m in ("edges","complement","zero")}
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
        for k in (1,3):
            j=0
            p=[]
            for g in groups:
                if len(g)==1:p.append(g)
                else:
                    p.append((j%k,*g))
                    j+=1
            raw=pack(p)
            D=stats[k]
            once=compile_once(raw,41,token_cost=lambda x:4+len(x))
            def trial(strategy,counter,cap=40000):
                slots=min(500000-counter['reached'],cap)
                cells=min(500000,8000000-counter['cells'])
                if slots<=0 or cells<=0:
                    counter['skipped']+=1
                    return None
                w=Counter()
                try:
                    q=optimize_linked(raw,41,token_cost=lambda x:4+len(x),strategy=strategy,
                                      max_cells=cells,max_states=slots,work=w)
                except OverflowError as ex:
                    if 'cell' in str(ex):w['cells']=cells
                    counter.update(w)
                    counter['overflow']+=1
                    return None
                assert cost(q)==w['cost']<=cost(raw)
                for bits in product((0,1),repeat=min(j,k)):
                    x={i for i,b in enumerate(bits) if b}
                    assert _emit(raw,x)==_emit(q,x)
                w.update(cases=1,tight=w['initial_bound_twice']==2*w['cost'])
                counter.update(w)
                return q
            q=trial('both',D)
            if q is None:
                print('abstain',k,C['cases'],flush=True)
                continue
            bound=min(cost(raw),cost(once.plan)) if once.plan is not None else cost(raw)
            assert cost(q)<=bound
            D.update(initial=cost(raw),fallback=bound,reads_before=j,reads_after=nbits(q),better=cost(q)<bound,
                     fewer=nbits(q)<j,improved_on_reject=once.plan is None and cost(q)<bound,
                     reduced_on_reject=once.plan is None and nbits(q)<j)
            if k==3:
                for strategy,counter in aux.items():
                    r=trial(strategy,counter,5000 if strategy=='zero' else 40000)
                    if r is not None:assert cost(r)==cost(q)
        C['cases']+=1
print(C)
for k,c in stats.items():print(k,c)
for k,c in aux.items():print(k,c)
