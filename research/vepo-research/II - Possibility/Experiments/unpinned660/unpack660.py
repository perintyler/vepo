from unp660 import *

def docs():
    forms={pair:(set(F),set(add)) for pair,V,F,add,D,examples in formulas()}
    for p,V,B,T,D,records in instances():
        F,extra=forms[p[:2]]
        G=next(set(g) for i,v,f,g,d,k in data() if i==p)
        assert T<=extra and F|extra|G|{(-1,),(-2,)}==B|T
        yield p,V,F,extra,D,G,extra-T

def makecuts(p,V,F,T,D,G,prior):
    B=F|G
    base=fixed(p)
    groups=blocks(p)
    used=set().union(base,*groups)
    full=Projection(V,sorted(B|T),D)
    w=Work()
    s=Work()
    for step in range(8):
        proj=Projection(V,sorted(B|used),D)
        for k,v in proj.work.items():w.charge(k,v)
        new=list(missed(proj,full,w))
        print('open',p,step,len(used),len(new),new[:4])
        if not new:break
        count=0
        for q in sorted(new,key=lambda t:(len(t),t)):
            pins={t for j in q for t in D[j]}-{TRUE}
            rows=B|T
            while True:
                alt=explain(sorted(rows),pins,w)
                if alt is None:break
                part=(alt&T)-used
                if not part:break
                rows=rows-part
            if alt is not None:continue
            x=model(V,sorted(rows),tuple(-t for t in pins),[],s)
            if x is None:continue
            assert set(q)<=labels(x,D) and valid(x,B)
            cut={r for r in T if not valid(x,[r])}
            assert cut and not cut&used
            assert refuted(sorted(B|T),[tuple(pins)],w)[0]
            print('extra',p,q,sorted(cut),len(cut&prior))
            print("witness",json.dumps([p,q,sorted(cut),hex(sum(1<<i for i in V if x[i]))]))
            count+=1
            used.update(cut)
            groups.append(sorted(cut))
        if not count:break
    print("domain",p,len(base)+len(groups),prod(map(len,groups)),dict(w),dict(s))
if __name__=='__main__':
    for args in docs():makecuts(*args)
