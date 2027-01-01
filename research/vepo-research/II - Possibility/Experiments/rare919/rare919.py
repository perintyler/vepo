from events916 import setup,E as other,gc,sys,Path,json,Budget
from route_address import realize
from route_winners import Table,choose
from route_packets import compact
E=Path(__file__).parent
def prior(name):return next(z for z in map(json.loads,(E.parent/name).read_text().splitlines()) if z.get('key')==16)

def main():
    r=json.load(open(E.parent/'cdf918/main.log'))
    idx,route,K,s=setup(prior('buffer881/data.log'))
    d=idx.distance
    for mask in [2,32,63]:
        gc.collect()
        need=set().union(*(ids for i,ids in enumerate(r['events']) if mask>>i&1))
        w=Budget()
        w.charge('live',128)
        t=Table(idx,K,[int(j in need) for j in range(len(K))],need,w)
        assert t.result[:2]==(0,r['intersections'][mask])
        sol=dict(mask=mask,need=sorted(need),count=t.result[1],work=w)
        active=choose(idx,t,t.result[1]//2,sol)
        assert need<=active
        del t
        if mask==63:
            z=sol['path']=Budget()
            mid=realize(route.start,route.end,route.rows,K,d//2,(d+1)//2,idx.order,idx.rep,active,sol['lo'],sol['hi'],sol)
            steps,split=route.expand(mid,z)
            steps,split,sol['packing']=compact(route,mid,steps,split,z)
            sol.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]),build=s)
            assert sum(map(len,steps))==d and max(map(len,steps))==route.cap
        print(json.dumps(sol,sort_keys=True),flush=True)
if __name__=='__main__':main()
