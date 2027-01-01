from domains656 import *
from formula636 import formulas
from repair_rules import holds,labels

def problems():
    old={p:set(F) for p,V,F,add,D,examples in formulas()}
    for p,V,B,T,G,D,K,plan in coredata():
        if p[2]!=1:continue
        must=old[p[:2]]|B
        assert must<=B|T
        optional=T-must
        assert (-2,1) in G
        assert all(scope(r).isdisjoint({1,2}) for r in [*(B|T),*D.values()])
        assert any(ix.guards==[(-2,1)] and ix.table[((-2,1),)][0][0]=={2} for ix in plan)
        yield p,V,must,optional,G,D,K,plan

def visible(base,rows,clauses,x,lose,w,positive=False):
    signals={tuple(r):i+1+TRUE for i,r in enumerate(sorted(set(map(tuple,rows))))}
    laws={c:TRUE*2+i+1 for i,c in enumerate(sorted(clauses))}
    theory=sorted(base)
    for r,i in signals.items():
        theory.extend([(-i,t) for t in r])
        if not positive:theory.append((i,*(-t for t in r)))
    theory.extend([(-i,*c) for c,i in laws.items()])
    results=set()
    order=sorted(laws)
    for j in range(0,len(order),128):
        group=order[j:j+128]
        assumptions=[]
        for c in group:
            z=toggle(x,lose[c][0])
            units=[laws[c]]
            for r,i in signals.items():
                if all(holds(z,t) for t in r):units.append(i)
                elif not positive:units.append(-i)
            w.charge('cells',len(units),2000000)
            assumptions.append(units)
        bits=refuted(theory,assumptions,w)
        results.update(c for c,proved in zip(group,bits) if proved)
    return results

def analyze(p,V,B,T,G,D,K,plan):
    w=Work()
    base=B|set(G)
    x,lose=candidates(V,base|{(-1,),(-2,)},T,w)
    single={r for r in lose if not lose[r][1]}
    chosen=greedy(lose,w)
    print("counts",p,len(base),len(T),len(lose),len(single),len(chosen),dict(w))
    for kind,rows,pos in [('positive',D.values(),True),('caller',D.values(),False),('chunks',[r for p,r,n in K],False)]:
        h=Work()
        good=visible(base,rows,lose,x,lose,h,pos)
        trial=greedy({r:lose[r] for r in good},h)
        exclude=set().union(*(lose[r][1] for r in trial))
        assert trial.isdisjoint(exclude)
        remaining=T-exclude
        assert valid(x,base|T)
        for r in trial:
            z=toggle(x,lose[r][0])
            before=toggle(z,{2})
            h.charge('verify',2*len(base|remaining)+len(D))
            assert valid(z,base|remaining-{r}) and not valid(z,[r])
            assert valid(before,B|remaining-{r}) and not valid(before,G)
            assert labels(z,D)==labels(before,D) and not z[1] and not z[2]
        print('project',p,kind,len(good),len(single&good),len(trial),len(exclude),dict(h))
        print("proof",json.dumps([p,kind,hex(sum(1<<i for i in V if x[i])),sorted(exclude),[[r,sorted(lose[r][0])] for r in sorted(trial)]]))
if __name__=='__main__':
    for args in problems():analyze(*args)
