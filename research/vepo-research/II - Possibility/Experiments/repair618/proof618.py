from pair617 import *
from price_pruning import refuted
from attached_rules import TRUE
from discover_callers import LearnedSelector
from caller_diagrams import inverter

def load():
    inv,R=instance()
    data=(here/'parse.json').read_bytes()
    assert sha256(data).hexdigest()=='f995a80f6473797c1198239be92ed9ed6ea1bb9fb0c942742447dcd3961a58af'
    K,active,rows,files=json.loads(data)
    assert K==inv.problem.chunks and active[:2]==R
    rows=[[(t,tuple(p),n) for t,p,n in rr] for rr in rows]
    rules=supported(K,rows,active,{tuple(k):p for k,p in files},True)
    clauses={c for r,prov in rules.items() for c in implications(K,r[0],prov)}
    return inv,K,rules,sorted(clauses-set(inv.clauses))

def check(inv,K,rules,extra):
    a,b=1601,1597
    n=inv.problem.a.total
    v=1879
    assert K[b][2:4]==[-2209,v] and K[a][2:4]==[-2209,1883]
    old=inv.newer|inv.older
    new={j for j,*_ in rules}
    print('domains',len(old),len(new),sorted(new-old),old-new,a in old,b in new,b in old)
    assert [j for j,row in enumerate(K) if v in map(abs,row[2:4])]==[b]
    price=K[b][4]*(n-2*K[b][5])
    assert price>0
    print('price',price/n)
    w=Work()
    bad=refuted(inv.clauses,[tuple(-t for t in c) for c in extra],w)
    print('extra',list(zip(extra,bad)))
    touched=[c for c in inv.clauses if v in map(abs,c)]
    checks=[tuple(K[a][2:4])+tuple(-t for t in c if abs(t)!=v) for c in touched]
    ok=refuted(inv.clauses,checks,w)
    print('toggle',list(zip(touched,ok)),dict(w))
    assert all(ok)
    for donor in ['new','old']:
        s=LearnedSelector(inv,donor)
        d=s.dag
        neg=inverter(d)
        roots=s.roots.copy()
        roots[TRUE]=1
        def val(t):return roots[t] if t>0 else neg(roots[-t])
        def label(j):return d.apply(*map(val,K[j][2:4]))
        def violated(c):
            u=1
            for t in c:u=d.apply(u,val(-t))
            return u
        u=label(a)
        r=d.literal(1+s.inputs.index(a)) if a in s.inputs else 0
        print('selector',donor,len(s.inputs),len(d.nodes),u,r,u==r,'support',[x for i,x in enumerate(s.inputs) if d.supports[u]>>i&1])
        assert not d.apply(u,label(b))
        print('before',[c for c in extra if violated(c)])
        roots[v]=d.apply(roots[v],u,True)
        failures=[c for c in inv.clauses+extra if violated(c)]
        print('after',len(failures),failures[:10],len(d.nodes),len(d.ops))

if __name__=='__main__':check(*load())
