from events916 import Budget,Path,json,sys,gc,endpoints,labels,valid,SaturatedRoute,minimum_total_bound,Dual
from order929 import Front
from route_components import Route
class HubRoute(Route):
    @staticmethod
    def exclusions(bits,local,weights,cap,work):
        yield from Front(bits,local,weights,cap,work,'DI').exclusions()

    def leg(self,block,local,target,work):
        if local is None or not block&target:return super().leg(block,local,target,work)
        return Front(sorted(block),local,self.weights,self.cap,work,'DI').trace(target)
from route_winners import Table,choose
from route_address import realize
from route_packets import compact
from repair_rules import toggle
from nearest_reduce import Infeasible
E=Path(__file__).parent

def panel(z,fix,known,prior,r):
    w=r['work']=Budget()
    w.charge('live',128)
    chunks=[(p,tuple(q),n) for p,q,n in z['K']]
    obs={i:q for i,(_,q,_) in enumerate(chunks)}
    patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    hard=set(map(tuple,z['F']+fix['new']))
    r['stage']='endpoints'
    a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
    d=sum(a[i]!=c[i] for i in a)
    r.update(lower=cap,distance=d,start=sorted(i for i in a if a[i]),end=sorted(i for i in c if c[i]))
    assert d>=known['distance']
    r['stage']='bound'
    cap=r['bound']=minimum_total_bound(a,c,hard,cap,w)
    r['stage']='route'
    assert cap==8
    route=HubRoute(a,c,hard,cap,w)
    r.update(peak=cap,cuts=sorted(route.cuts),stage='dual')
    if d==known['distance']:assert cap>=known['peak']
    lo,hi=d//2,(d+1)//2
    index=Dual(a,c,route.rows,chunks,lo,hi,r)
    same=d==known['distance'] and cap==known['peak']
    for tag in ['zero','size','old']:
        gc.collect()
        r['stage']=tag
        price=[0 if tag=='zero' else n for p,q,n in chunks]
        origin=set() if tag!='old' else patterns[0]
        s=r[tag]={}
        pay=s['pay']=Budget()
        pay.charge('live',128)
        t=Table(index,chunks,price,origin,pay)
        if not t.result:
            assert tag=='zero'
            r.update(volume=0,stage='empty')
            return
        value,count=t.result[:2]
        s.update(value=value,count=count)
        if tag=='zero':
            r['volume']=count
            if same:assert count<=known['volume']
            del t
            continue
        if same:assert value>=prior[tag]['answer'][0]
        active=choose(index,t,count//2,s)
        assert sum(price[j] for j in active^origin)==value
        del t
        mid=realize(a,c,route.rows,chunks,lo,hi,index.order,index.rep,active,s['lo'],s['hi'],s)
        v=s['verify']=Budget()
        steps,split=route.expand(mid,v)
        steps,split,s['packing']=compact(route,mid,steps,split,v)
        assert sum(map(len,steps))==d and max(map(len,steps))==cap
        x=a
        for j in range(len(steps)+1):
            v.charge('hard',sum(map(len,hard)))
            assert valid(x,hard)
            if j==split:assert mid==x and labels(x,obs)==active
            if j<len(steps):x=toggle(x,steps[j])
        assert x==c
        s.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]))
    r.update(stage='done')

def main():
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    fixes=saved('cooccur915/main.log')
    unix=saved('unix922/main.log')
    combined=False
    for k,f in fixes.items():f['new']=(f['new'] if combined else [])+unix[k]['allnew']
    priors=saved('choose898/main.log')
    known=saved('native894/sweep.log')
    for key,z in saved('buffer881/data.log').items():
        if key!=16:continue
        gc.collect()
        r={'key':key,'prior':[known[key]['distance'],known[key]['peak'],known[key]['volume'],priors[key]['size']['answer'][0],priors[key]['old']['answer'][0]]}
        try:panel(z,fixes[key],known[key],priors[key],r)
        except (Infeasible,OverflowError) as exc:r['error']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main()
