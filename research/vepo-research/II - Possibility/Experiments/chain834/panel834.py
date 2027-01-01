from hull834 import *
from panel824 import cases,read,json,gc
from factored_spectrum import FactoredProof

def run(key,args,r,s,u,ctrl):
    assert json.loads(json.dumps(key))==r['key']==s['key']==u['key']
    z=FactoredProof(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    for name,b in [('bytes',[b for p,t,b in args[-1]]),('unit',[1]*z.size),('signed',[i%13-6 for i in range(z.size)])]:
        w=Budget()
        out=dict(key=key,price=name,w=w)
        try:
            row=full(z,w,b)
            if name=='unit':assert json.loads(json.dumps(row))==u['by']
            ref=next(ctrl)
            assert ref['key']==r['key'] and name==ref['price']
            assert ref['row']==json.loads(json.dumps(row))
            assert w['base']==ref['w'].get('pairs',0)
            gap,h=defect(row,w)
            if name=='bytes':
                assert row[r['d']]==(r['all']['value'],r['all']['ties'])
                assert gap[r['d']][1]==s['bottom']
            assert set(row)==set(map(int,u['by']))
            out.update(size=len(row))
        except OverflowError as err:out['unknown']=str(err)
        print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':
    ctrl=iter(read("defect833"))
    for (key,args),r,s,u in zip(cases(),read("width825"),read("spread828"),read("face815"),strict=True):
        gc.collect()
        run(key,args,r,s,u,ctrl)
