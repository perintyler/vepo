from pure861 import prepare,Budget,Path,json,EffectSpectrum,pins,data
from repair_rules import valid
from graphlib import TopologicalSorter,CycleError
E=Path(__file__).parent

def certify(rows,h,cost,w):
    if any(abs(v)>1 for v in cost.values()):return
    graph=TopologicalSorter()
    for i in sorted(h):
        graph.add(i);graph.add(-i)
    for c in sorted(map(sorted,rows)):
        w.charge('lit',len(c),2000000)
        terms=[i for i in c if abs(i) in h]
        if len(terms)>2:return
        if len(terms)==2:
            a,b=terms
            graph.add(a,-b);graph.add(b,-a)
    try:return tuple(reversed(list(graph.static_order())))
    except CycleError:return

def trial(A,C,H,K,counts,r,old):
    w=r['proof']=Budget()
    rows,V,h,cost=prepare(A,H,K,w)
    order=certify(rows,h,cost,w)
    r.update(hidden=sorted(h),order=order,guarded=[sorted(c) for c in rows if sum(abs(i) in h for i in c)>=2])
    if order is None:return
    d=sum(A[i]!=C[i] for i in A)
    left=EffectSpectrum(A,pins(A),H,{},K)
    right=EffectSpectrum(C,pins(C),H,{},K)
    assert d==max(counts)
    total=sum(left.counts.values())
    assert total==sum(right.counts.values())==old['total']
    prefix=[0];suffix=[0]
    for i in range(d+1):
        prefix.append(prefix[-1]+left.counts.get(i,0))
        suffix.append(suffix[-1]+right.counts.get(i,0))
    def query(l,u):return prefix[u+1]+suffix[d-l+1]-total
    assert all(query(i,i)==old['full'][str(i)] for i in range(d+1))
    assert query(d//2,d-d//2)==old['mid']
    r.update(left=left.work,right=right.work,first=left.counts,last=right.counts,mid=old['mid'],original=old['work'])
if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'origins860/main.log').read_text().splitlines())}
    for k,t,A,C,H,K,counts,w in data():
        r=dict(key=k,tag=t,discovery=w)
        try:trial(A,C,H,K,counts,r,prior[k,t])
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True))
