from panel859 import data,Path,json
from fibers859 import pins,formula,Counter,Budget,EffectSpectrum
from closure855 import closure,Infeasible
from math import comb
E=Path(__file__).parent

def prepare(A,H,K,w):
    rows,pay,flags=formula(A,pins(A),H,{},K,w)
    assert pay==set(A)
    rows,allvars,fixed,rep=closure(rows,pay|set(flags),w)
    vis={abs(rep[i]) for i in flags if i in rep}
    hidden=allvars-vis
    count=Counter(rep[i] for i in pay if i in rep)
    cost={i:count[i]-count[-i] for i in hidden}
    return rows,vis,hidden,cost
def peel(rows,h,w):
    left=set(h)
    steps=[]
    while left:
        w.charge('peel',sum(map(len,rows))+len(left))
        terms={i for c in rows for i in c}
        todo={i if -i not in terms else -i for i in left if i not in terms or -i not in terms}
        if not todo:break
        steps.extend(sorted(todo))
        left-=set(map(abs,todo))
        rows=[c for c in rows if todo.isdisjoint(c)]
    return steps,left
def trial(A,C,H,K,counts,hist,r):
    w=r['work']=Budget()
    rows,V,h,cost=prepare(A,H,K,w)
    steps,left=peel(rows,h,w)
    size=Counter(sum(abs(i) in h for i in c) for c in rows)
    ok=not left and all(abs(i)<=1 for i in cost.values())
    cube=max(size,default=0)<=1 and all(abs(i)==1 for i in cost.values())
    r.update(visible=len(V),hidden=len(h),size=size,degree=Counter(map(abs,cost.values())),rest=sorted(left),certificate=ok,cube=cube)
    volume=Counter()
    for m,n in hist.items():
        a=(m&-m).bit_length()-1
        b=m.bit_length()-1
        w.charge('predict',b-a+1,2000000)
        for i in range(b-a+1):
            volume[a+i]+=n*comb(b-a,i)
            assert volume[a+i].bit_length()<=8192
    r.update(volume=sum(volume.values())/sum(counts.values()),bincount=volume==counts)
    if cube:assert r['bincount']
    L=EffectSpectrum(A,pins(A),H,{},K)
    R=EffectSpectrum(C,pins(C),H,{},K)
    d=max(counts)
    pop=sum(L.counts.values())
    assert pop==sum(R.counts.values())
    r.update(first=L.work,last=R.work)
    s=0
    for i in range(d+1):
        s+=L.counts.get(i,0)-R.counts.get(d-i+1,0)
        w.charge('profile',len(hist))
        assert s==sum(n for m,n in hist.items() if m>>i&1)

if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'origins860/main.log').read_text().splitlines())}
    for k,t,A,C,H,K,counts,w in data():
        r=dict(key=k,tag=t,discovery=w)
        hist={int(m):n for m,n in prior[k,t]['hist'].items()}
        try:trial(A,C,H,K,counts,hist,r)
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
