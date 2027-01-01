from width825 import read,cases,json,gc
from dual827 import Direct,solve,Budget
from trim826 import unsupported
def run(key,args,d):
    z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    w=Budget()
    out=dict(key=key,d=d,work=w,compile=z.work,circuit=z.arithmetic)
    try:
        a=solve(z,d,[b for p,t,b in args[-1]],w)
        out.update(front=[list(r[:3]) for r in a],miss=unsupported(a),ids=[sorted(r[-1]) for r in a])
    except OverflowError as err:out['unknown']=str(err)
    return out
if __name__=='__main__':
    ctrl=[r for r in read('trim826') if r['clip']]
    for key,args in cases():
        for r in ctrl:
            if json.loads(json.dumps(key))==r['key']:
                gc.collect()
                out=run(key,args,r['d'])
                print(json.dumps(out,sort_keys=True),flush=True)
                if 'front' in out:assert out['front']==r['front'] and out['miss']==r['miss']
