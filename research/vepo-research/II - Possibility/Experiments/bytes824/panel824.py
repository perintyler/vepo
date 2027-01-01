from bytes824 import *
from effect_prices import witness
from factored_query import Slice
from pathlib import Path
E=Path(__file__).parent

def run(key,args,r,a):
    assert json.loads(json.dumps(key))==r['key']==a['key']
    z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    q=Slice(z,r['d'])
    graph=compile_graph(z,Budget())
    wts=[b for p,t,b in args[-1]]
    scale=sum(wts)+1
    out=dict(key=key,d=r['d'],k=r['mode'][0],n=r['mode'][1])
    for tag,mul in [('minimum',1),('maximum',-1)]:
        w=Budget()
        native=Budget()
        record=out[tag]=dict(work=w,base=native)
        try:
            zcost=[scale+mul*b for b in wts]
            ctrl=q.minimize(zcost,native)
            best=byprice(z,graph,a['free'],q.distance,[mul*b for b in wts],w)
            assert best is not None and best.count==ctrl.count
            bill=mul*best.cost
            assert len(best.changes)==len(ctrl.changes)==out['k']
            assert ctrl.cost==best.cost+scale*out['k']
            record.update(bill=bill,ties=best.count,chosen=sorted(best.changes))
            if key in ['double','greedy']:
                fee,old,new,work=witness(*args,best.changes,q.distance)
                assert fee[1]==bill and sum(old[i]!=new[i] for i in old)==q.distance
                record.update(fee=fee,direct=work)
        except OverflowError as ex:record['unknown']=str(ex)
    print(json.dumps(out,sort_keys=True))
def read(folder):
    return [json.loads(l) for l in (E.parent/folder/'main.log').read_text().splitlines()]
if __name__=='__main__':
    for (key,args),r,a in zip(cases(),read('face815'),read('mismatch820'),strict=True):
        gc.collect()
        run(key,args,r,a)
