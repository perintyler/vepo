from mixed659 import *
root=Path(__file__).parent.parent/'minimum659'
def audit(p,V,B,T,D,records):
    work=Work()
    certified=set()
    for name,kind in [('unique','private'),('pack','block')]:
        log=(root/(name+'.log')).read_text()
        for row in log.splitlines():
            if not row.startswith(kind+' '):continue
            key,r,q,*extra=json.loads(row[len(kind)+1:])
            if tuple(key)!=p:continue
            x={i:bool((int(extra[-1],16)>>i)&1) for i in V}
            cut={s for s in T if not valid(x,[s])}
            expected={tuple(r)} if kind=='private' else set(map(tuple,extra[0]))
            assert cut and cut==expected and not certified&cut
            assert valid(x,B) and set(q)<=labels(x,D)
            if not refuted(sorted(B|T),[tuple(t for j in q for t in D[j])],work)[0]:print('inconclusive',p,r,q);return
            certified.update(cut)
    groups=blocks(p)
    base=fixed(p)
    assert set().union(*groups)|base==certified
    full=Projection(V,sorted(B|T),D)
    tests=conditions(full,*joint(V,B|base,D,sorted(certified-base),work),work)
    allowed=[]
    for g in groups:
        U=certified-set(g)
        allowed.append([r for r in g if all(any(z<=U|{r} for z in terms) for terms in tests)])
    solutions=[]
    for z in product(*allowed):
        if all(any(t<=set(z) for t in clause) for clause in tests):solutions.append(z)
    prev=next(json.loads(l[7:]) for l in (root/'audit.log').read_text().splitlines() if l.startswith('family ') and tuple(json.loads(l[7:])[0])==p)
    earlier=set(product(*[[tuple(r) for r in g] for g in prev[2]]))
    print('opt',p,len(T),len(base)+len(groups),len(solutions),len(earlier),len(set(solutions)&earlier),dict(work))
    if solutions:
        for sol in [solutions[0],solutions[-1]]:
            test=Projection(V,sorted(B|base|set(sol)),D)
            assert not list(missed(test,full,work)) and not list(missed(full,test,work))
        print('product',p,[len(g) for g in allowed],prod(map(len,allowed))==len(solutions))
    else:print('failure',p,len(tests),[len(g) for g in allowed])
if __name__=='__main__':
    formulas0={pair:(set(F),set(add)) for pair,V,F,add,D,examples in formulas()}
    for p,V,B,T,D,records in instances():
        F,extra=formulas0[p[:2]]
        G=next(set(g) for i,v,f,g,d,k in data() if i==p)
        assert T<=extra and F|extra|G|{(-1,),(-2,)}==B|T
        for syntax in (True,False):
            print('syntax',p,syntax,len(F),len(extra))
            audit(p,V,F|G if syntax else F,extra,D,records)
